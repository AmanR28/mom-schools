#!/usr/bin/env python3
"""Verify completeness, uniqueness, and geographic accuracy of Dadraul, Kanth & Tilhar school datasets."""

from __future__ import annotations

import csv
import json
import re
import statistics
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTRACTED_CSV = ROOT / "data" / "schools_extracted.csv"
EXTRACTED_JSON = ROOT / "data" / "schools_extracted.json"
ENRICHED_JSON = ROOT / "data" / "schools_enriched.json"
ROUTES_CACHE_JSON = ROOT / "data" / "routes_charkhambha_cache.json"

CITY_FALLBACK = (27.88165, 79.90918)

BLOCK_SPECS = {
    "DADRAUL": {
        "total": 65,
        "comp": 27,
        "ups": 38,
        "udise_re": r"092201\d{5}",
        "bounds": (27.68, 28.02, 79.68, 80.06),
    },
    "KANTH": {
        "total": 64,
        "comp": 30,
        "ups": 34,
        "udise_re": r"092211\d{5}",
        "bounds": (27.58, 27.98, 79.55, 79.95),
    },
    "TILHAR": {
        "total": 68,
        "comp": 31,
        "ups": 37,
        "udise_re": r"092208\d{5}",
        "bounds": (27.84, 28.20, 79.52, 79.95),
    },
}

EXPECTED_TOTAL = sum(spec["total"] for spec in BLOCK_SPECS.values())


def norm_tok(name: str) -> str:
    s = name.upper()
    s = re.sub(r"\b(COMPOSITE|COMPOSIT|COMP|U\.P\.S\.?|UPS|J\.H\.S\.?|JHS|P\.S\.?|PS|SCHOOL|VIDYALAYA)\b", " ", s)
    s = re.sub(r"[^A-Z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    with open(EXTRACTED_CSV, newline="", encoding="utf-8") as f:
        csv_rows = list(csv.DictReader(f))
    ext_rows = json.loads(EXTRACTED_JSON.read_text(encoding="utf-8"))
    enr_rows = json.loads(ENRICHED_JSON.read_text(encoding="utf-8"))

    if len(csv_rows) != EXPECTED_TOTAL:
        errors.append(f"schools_extracted.csv has {len(csv_rows)} rows, expected {EXPECTED_TOTAL}")
    if len(ext_rows) != EXPECTED_TOTAL:
        errors.append(f"schools_extracted.json has {len(ext_rows)} rows, expected {EXPECTED_TOTAL}")
    if len(enr_rows) != EXPECTED_TOTAL:
        errors.append(f"schools_enriched.json has {len(enr_rows)} rows, expected {EXPECTED_TOTAL}")

    # Global unique UDISE check
    udises = [r["udise_code"] for r in enr_rows]
    if len(set(udises)) != len(enr_rows):
        dup_u = [u for u, c in Counter(udises).items() if c > 1]
        errors.append(f"Duplicate UDISE codes found: {dup_u}")

    # Per-block validation
    for blk, spec in BLOCK_SPECS.items():
        brows = [r for r in enr_rows if r.get("block_name") == blk]
        if len(brows) != spec["total"]:
            errors.append(f"{blk}: found {len(brows)} rows, expected {spec['total']}")
        sl_nos = sorted(r["sl_no"] for r in brows)
        if sl_nos != list(range(1, spec["total"] + 1)):
            errors.append(f"{blk}: sl_no sequence incomplete or duplicated")
        cats = Counter(r["category"] for r in brows)
        if cats["COMP"] != spec["comp"] or cats["UPS"] != spec["ups"]:
            errors.append(f"{blk}: category mismatch {dict(cats)} (expected COMP={spec['comp']}, UPS={spec['ups']})")

        lat_min, lat_max, lon_min, lon_max = spec["bounds"]
        for r in brows:
            u = r["udise_code"]
            if not re.fullmatch(spec["udise_re"], u):
                errors.append(f"Invalid UDISE format for {blk} #{r['sl_no']}: {u}")
            if not r.get("official_name"):
                errors.append(f"Missing official_name for {blk} #{r['sl_no']} ({u})")
            else:
                sim = SequenceMatcher(None, norm_tok(r["school_name"]), norm_tok(r["official_name"])).ratio()
                if sim < 0.65:
                    errors.append(f"Name mismatch for {blk} #{r['sl_no']}: '{r['school_name']}' vs '{r['official_name']}' (sim={sim:.2f})")

            lat, lon = r.get("lat"), r.get("lon")
            if lat is None or lon is None:
                errors.append(f"Missing coordinates for {blk} #{r['sl_no']} {r['school_name']}")
                continue
            if not (lat_min <= lat <= lat_max and lon_min <= lon <= lon_max):
                errors.append(f"Coordinates out of {blk} bounds for #{r['sl_no']} {r['school_name']}: ({lat}, {lon})")
            if abs(lat - CITY_FALLBACK[0]) < 0.0005 and abs(lon - CITY_FALLBACK[1]) < 0.0005:
                errors.append(f"Fallback Shahjahanpur city coordinate detected for {blk} #{r['sl_no']} {r['school_name']}")

            dc = r.get("dist_cluster_km")
            if dc is not None and dc > 12.0:
                warnings.append(f"{blk[:3]} #{r['sl_no']:02d} {r['school_name']} is {dc:.1f} km from cluster {r['cluster']} ({r['coord_precision']})")
            if r.get("coord_precision") in ("needs_review", "cluster_approx", "unresolved"):
                warnings.append(f"{blk[:3]} #{r['sl_no']:02d} {r['school_name']} precision={r['coord_precision']} src={r['coord_source']}")

            rkm = r.get("road_dist_km")
            rmin = r.get("road_duration_min")
            corridor = (r.get("main_road_corridor") or "").strip()
            if rkm is None or not (0.5 <= float(rkm) <= 85.0):
                errors.append(f"Invalid road_dist_km for {blk} #{r['sl_no']} {r['school_name']}: {rkm}")
            if rmin is None or int(rmin) < 5:
                errors.append(f"Invalid road_duration_min for {blk} #{r['sl_no']} {r['school_name']}: {rmin}")
            if not corridor:
                errors.append(f"Missing main_road_corridor for {blk} #{r['sl_no']} {r['school_name']}")

    # Route cache validation
    if not ROUTES_CACHE_JSON.exists():
        errors.append(f"Missing {ROUTES_CACHE_JSON}")
    else:
        rcache = json.loads(ROUTES_CACHE_JSON.read_text(encoding="utf-8"))
        rmap = rcache.get("routes", {})
        missing_routes = [r["udise_code"] for r in enr_rows if r["udise_code"] not in rmap]
        if missing_routes:
            errors.append(f"Missing route cache entries for {len(missing_routes)} schools: {missing_routes[:5]}")
        bad_geom = [u for u in udises if u in rmap and len(rmap[u].get("route_coords") or []) < 2]
        if bad_geom:
            errors.append(f"Invalid route_coords (<2 pts) for {len(bad_geom)} schools: {bad_geom[:5]}")
        route_sources = Counter(r.get("route_source", "missing") for r in enr_rows)
    # Summary stats
    lats = [r["lat"] for r in enr_rows if r["lat"] is not None]
    lons = [r["lon"] for r in enr_rows if r["lon"] is not None]
    prec_counts = Counter(r["coord_precision"] for r in enr_rows)
    total_cats = Counter(r["category"] for r in enr_rows)

    print("=== VERIFICATION REPORT ===")
    print(f"Total schools: {len(enr_rows)} | Categories: {dict(total_cats)}")
    for blk in BLOCK_SPECS:
        brows = [r for r in enr_rows if r.get("block_name") == blk]
        bc = Counter(r["category"] for r in brows)
        blats = [r["lat"] for r in brows if r["lat"] is not None]
        blons = [r["lon"] for r in brows if r["lon"] is not None]
        clusters = Counter(r.get("cluster", "Unknown") for r in brows)
        rkms = [float(r["road_dist_km"]) for r in brows if r.get("road_dist_km") is not None]
        rstat = f"road [{min(rkms):.1f}, med {statistics.median(rkms):.1f}, max {max(rkms):.1f}] km" if rkms else "road N/A"
        print(f"  {blk}: {len(brows)} ({bc['COMP']} COMP, {bc['UPS']} UPS) | {rstat} | lat [{min(blats):.5f}, {max(blats):.5f}] | lon [{min(blons):.5f}, {max(blons):.5f}] | {len(clusters)} CRCs")
    if ROUTES_CACHE_JSON.exists():
        print(f"Route sources: {dict(route_sources)}")
    print(f"Overall Lat range: [{min(lats):.5f}, {max(lats):.5f}]")
    print(f"Overall Lon range: [{min(lons):.5f}, {max(lons):.5f}]")
    print(f"Precision counts: {dict(prec_counts)}")

    # Check shared coords (separate same-village vs cross-village)
    cmap: dict[tuple, list[dict]] = {}
    for r in enr_rows:
        if r["lat"] is not None:
            k = (round(r["lat"], 4), round(r["lon"], 4))
            cmap.setdefault(k, []).append(r)
    same_vill = []
    cross_vill = []
    for k, items in cmap.items():
        if len(items) < 2:
            continue
        vset = {(r.get("block_name"), (r.get("village") or "").strip().lower()) for r in items}
        labels = [f"{r['block_name'][:3]}#{r['sl_no']} {r['school_name']} [{r.get('village','')}]" for r in items]
        if len(vset) == 1:
            same_vill.append((k, labels))
        else:
            cross_vill.append((k, labels))

    print(f"Same-village shared coordinates (expected): {len(same_vill)}")
    for k, labels in same_vill:
        print(f"  {k}: {labels}")
    print(f"Cross-village shared coordinates: {len(cross_vill)}")
    for k, labels in cross_vill:
        print(f"  {k}: {labels}")

    if warnings:
        print(f"\nWARNINGS ({len(warnings)}):")
        for w in warnings:
            print("  -", w)
    if errors:
        print(f"\nERRORS ({len(errors)}):")
        for e in errors:
            print("  -", e)
        return 1

    print("\nALL CORE ASSERTIONS PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
