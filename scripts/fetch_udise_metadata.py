#!/usr/bin/env python3
"""Fetch and cache UDISE+ metadata for all Shahjahanpur schools (Dadraul, Kanth, Tilhar) from stackschools.com.

Uses Python 3 stdlib only. Caches parsed metadata in data/udise_metadata_cache.json
and cross-checks official school names against the sheet transcription.
"""

from __future__ import annotations

import concurrent.futures
import html as html_lib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTRACTED_JSON = ROOT / "data" / "schools_extracted.json"
CACHE_JSON = ROOT / "data" / "udise_metadata_cache.json"

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


def clean_text(s: str) -> str:
    s = html_lib.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", s).strip()


def to_int(val: str | None) -> int | None:
    if val is None:
        return None
    m = re.search(r"-?\d+", val)
    return int(m.group(0)) if m else None


def to_bool(val: str | None) -> bool | None:
    if val is None:
        return None
    v = val.strip().lower()
    if v in ("true", "yes", "1", "1-yes"):
        return True
    if v in ("false", "no", "0", "2-no"):
        return False
    return None


def parse_stackschools_html(page_html: str, udise_code: str) -> dict:
    url = f"https://stackschools.com/schools/{udise_code}"
    body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page_html, flags=re.S | re.I)

    # Official name
    official_name = ""
    m_h2 = re.search(r"<h2[^>]*>(.*?)</h2>", body, re.S | re.I)
    if m_h2:
        official_name = clean_text(m_h2.group(1))
    if not official_name:
        m_title = re.search(r"<meta\s+name=\"title\"\s+content=\"([^\"]+)\"", page_html, re.I)
        if m_title:
            official_name = clean_text(m_title.group(1)).replace(" SHAHJAHANPUR", "").strip()

    # Address lines
    village = ""
    pincode = ""
    cluster = ""
    block = ""
    district = ""
    state = ""
    raw_address_lines: list[str] = []
    m_addr = re.search(r"<address[^>]*>(.*?)</address>", body, re.S | re.I)
    if m_addr:
        parts = re.split(r"<br\s*/?>", m_addr.group(1), flags=re.I)
        raw_address_lines = [clean_text(p).rstrip(".") for p in parts if clean_text(p)]
        # Typical format: [official_name, "Village (pincode: 242226)", Cluster, Block, District, State]
        for i, line in enumerate(raw_address_lines):
            mp = re.search(r"^(.*?)\s*\(\s*pincode\s*:\s*(\d{6})\s*\)", line, re.I)
            if mp:
                village = mp.group(1).strip()
                pincode = mp.group(2).strip()
                if i + 1 < len(raw_address_lines):
                    cluster = raw_address_lines[i + 1]
                if i + 2 < len(raw_address_lines):
                    block = raw_address_lines[i + 2]
                if i + 3 < len(raw_address_lines):
                    district = raw_address_lines[i + 3]
                if i + 4 < len(raw_address_lines):
                    state = raw_address_lines[i + 4]
                break
        if not village and len(raw_address_lines) >= 2:
            # Fallback if no pincode line
            village = raw_address_lines[1]
            if len(raw_address_lines) >= 3:
                cluster = raw_address_lines[2]
            if len(raw_address_lines) >= 4:
                block = raw_address_lines[3]
            if len(raw_address_lines) >= 5:
                district = raw_address_lines[4]
            if len(raw_address_lines) >= 6:
                state = raw_address_lines[5]

    # Collect all table rows (key -> value) and enrolment table
    kv_rows: dict[str, str] = {}
    class_enrolment: dict[str, int] = {}
    enrol_classes = {"Pre-Primary", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "Total"}
    for m_tr in re.finditer(r"<tr[^>]*>(.*?)</tr>", body, re.S | re.I):
        tr = m_tr.group(1)
        cells = re.findall(r"<(th|td)[^>]*>(.*?)</\1>", tr, re.S | re.I)
        if len(cells) == 2:
            k = clean_text(cells[0][1]).rstrip(":").strip()
            v = clean_text(cells[1][1])
            if k in enrol_classes and re.fullmatch(r"\d+", v):
                class_enrolment[k] = int(v)
            elif k and k.lower() not in ("class", "school profile", "school facilities"):
                # Keep first non-empty occurrence for duplicate labels like "National Management"
                if k.lower() not in kv_rows or (not kv_rows[k.lower()] and v):
                    kv_rows[k.lower()] = v

    # Fallback key/value spans (like "Total Teachers: 7", "Year Of Establishment: 1918")
    plain_lines = [clean_text(l) for l in re.split(r"<[^>]+>", body)]
    plain_lines = [l for l in plain_lines if l]
    for i, line in enumerate(plain_lines[:-1]):
        ll = line.lower().rstrip(":")
        if ll in ("year of establishment", "total teachers", "total students", "udise code", "class rooms", "other rooms"):
            if ll not in kv_rows:
                kv_rows[ll] = plain_lines[i + 1]

    # Classes range (e.g. "Class 1 to 8")
    classes_from = None
    classes_to = None
    m_cls = re.search(r"Class\s+(\d+)\s+to\s+(\d+)", " ".join(plain_lines), re.I)
    if m_cls:
        classes_from = int(m_cls.group(1))
        classes_to = int(m_cls.group(2))

    # Extract metrics cleanly
    total_students = to_int(kv_rows.get("total students"))
    if total_students is None and "Total" in class_enrolment:
        total_students = class_enrolment["Total"]
    total_teachers = to_int(kv_rows.get("total teachers"))
    ptr = round(total_students / total_teachers, 1) if (total_students is not None and total_teachers and total_teachers > 0) else None

    # Keep only I..VIII in class_enrolment dict
    filtered_enrol = {c: class_enrolment.get(c, 0) for c in ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]}

    ict_devices = {
        "laptop": to_int(kv_rows.get("functional laptop")) or 0,
        "desktop": to_int(kv_rows.get("functional desktop")) or 0,
        "tablet": to_int(kv_rows.get("functional tablet")) or 0,
        "digiboard": to_int(kv_rows.get("functional digiboard")) or 0,
        "led": to_int(kv_rows.get("functional led")) or 0,
        "printer": to_int(kv_rows.get("functional printer")) or 0,
        "scanner": to_int(kv_rows.get("functional scanner")) or 0,
        "dth": to_int(kv_rows.get("dth")) or 0,
        "generator": to_int(kv_rows.get("functional generator")) or 0,
    }

    return {
        "udise_code": udise_code,
        "stackschools_url": url,
        "official_name": official_name,
        "year_of_establishment": to_int(kv_rows.get("year of establishment")),
        "village": village,
        "pincode": pincode,
        "cluster": cluster,
        "block": block,
        "district": district or "Shahjahanpur",
        "state": state or "Uttar Pradesh",
        "raw_address_lines": raw_address_lines,
        "total_students": total_students,
        "class_enrolment": filtered_enrol,
        "total_teachers": total_teachers,
        "student_teacher_ratio": ptr,
        "school_category_udise": kv_rows.get("school category", ""),
        "school_type": kv_rows.get("school type", ""),
        "classes_from": classes_from,
        "classes_to": classes_to,
        "management": kv_rows.get("state management") or kv_rows.get("national management") or "",
        "status": kv_rows.get("status", ""),
        "location_type": kv_rows.get("location", ""),
        "building_status": kv_rows.get("building status", ""),
        "boundary_wall": kv_rows.get("boundary wall", ""),
        "classrooms": to_int(kv_rows.get("class rooms")),
        "other_rooms": to_int(kv_rows.get("other rooms")),
        "boys_toilets": to_int(kv_rows.get("no of boys toilets")),
        "girls_toilets": to_int(kv_rows.get("no of girls toilets")),
        "cwsn_toilets": to_int(kv_rows.get("no of cwsn toilets")),
        "drinking_water": to_bool(kv_rows.get("drinking water availability")),
        "hand_wash": to_bool(kv_rows.get("hand wash facility")),
        "library": to_bool(kv_rows.get("library")),
        "reading_corner": to_bool(kv_rows.get("reading corner")),
        "book_bank": to_bool(kv_rows.get("book bank")),
        "internet": to_bool(kv_rows.get("internet")),
        "ict_devices": ict_devices,
        "fetch_ok": bool(official_name),
    }


def norm_school_token(name: str) -> str:
    s = name.upper()
    s = re.sub(r"\b(COMPOSITE|COMPOSIT|COMP|U\.P\.S\.?|UPS|J\.H\.S\.?|JHS|P\.S\.?|PS|SCHOOL|VIDYALAYA|SHAHJAHANPUR|DADRAUL|KANTH|TILHAR)\b", " ", s)
    s = re.sub(r"[^A-Z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def fetch_one(udise_code: str, retries: int = 3) -> dict:
    url = f"https://stackschools.com/schools/{udise_code}"
    last_err = ""
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                status = resp.status
                raw = resp.read().decode("utf-8", "ignore")
            if status != 200:
                last_err = f"HTTP {status}"
                time.sleep(1.5 * attempt)
                continue
            parsed = parse_stackschools_html(raw, udise_code)
            if not parsed["official_name"]:
                last_err = "Empty official_name"
            return parsed
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code}"
            if e.code == 404:
                break
            time.sleep(1.5 * attempt)
        except Exception as e:
            last_err = str(e)
            time.sleep(1.5 * attempt)
    return {
        "udise_code": udise_code,
        "stackschools_url": url,
        "official_name": "",
        "fetch_ok": False,
        "error": last_err,
    }


def main() -> int:
    force = "--force" in sys.argv
    schools = json.loads(EXTRACTED_JSON.read_text(encoding="utf-8"))
    cache: dict[str, dict] = {}
    if CACHE_JSON.exists() and not force:
        cache = json.loads(CACHE_JSON.read_text(encoding="utf-8"))

    to_fetch = [s["udise_code"] for s in schools if force or not cache.get(s["udise_code"], {}).get("fetch_ok")]
    print(f"Total schools: {len(schools)} | Cached OK: {len(schools) - len(to_fetch)} | To fetch: {len(to_fetch)}")

    if to_fetch:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            future_map = {ex.submit(fetch_one, code): code for code in to_fetch}
            done = 0
            for fut in concurrent.futures.as_completed(future_map):
                code = future_map[fut]
                res = fut.result()
                cache[code] = res
                done += 1
                status = "OK" if res.get("fetch_ok") else f"FAIL ({res.get('error', '')})"
                print(f"[{done:02d}/{len(to_fetch):02d}] {code} -> {status} | {res.get('official_name', '')} | {res.get('village', '')} ({res.get('cluster', '')})")
        CACHE_JSON.write_text(json.dumps(cache, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Cross-check names
    mismatches = []
    missing = []
    for s in schools:
        meta = cache.get(s["udise_code"], {})
        if not meta.get("fetch_ok"):
            missing.append((s["block_name"], s["sl_no"], s["school_name"], s["udise_code"], meta.get("error", "")))
            continue
        t_sheet = norm_school_token(s["school_name"])
        t_off = norm_school_token(meta["official_name"])
        sim = SequenceMatcher(None, t_sheet, t_off).ratio()
        if sim < 0.65:
            mismatches.append((s["block_name"], s["sl_no"], s["udise_code"], s["school_name"], meta["official_name"], round(sim, 2)))

    print("\n=== CROSS-CHECK SUMMARY ===")
    print(f"Missing/Failed: {len(missing)}")
    for row in missing:
        print("  MISS:", row)
    print(f"Low-similarity name matches (<0.65): {len(mismatches)}")
    for row in mismatches:
        print("  CHECK:", row)
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
