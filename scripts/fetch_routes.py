#!/usr/bin/env python3
"""Precompute real driving routes from Charkhambha, Shahjahanpur to all 197 schools
using the free public OSRM API (OpenStreetMap routing — no API key required).

Outputs:
  - data/routes_charkhambha_cache.json : raw OSRM summaries, distinct refs/names, & simplified Leaflet [lat, lon] polylines
  - updates data/schools_enriched.json with:
      dist_charkhambha_km, bearing_from_charkhambha,
      road_dist_km, road_duration_min, osrm_duration_min,
      main_road_corridor, route_steps_short, route_source

Uses Python 3 stdlib only. Supports --force to re-fetch cached routes.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENRICHED_JSON = ROOT / "data" / "schools_enriched.json"
CACHE_JSON = ROOT / "data" / "routes_charkhambha_cache.json"

# Verified midpoint of ArcGIS POIs Masjid Char Khamba (27.85795, 79.90989)
# & Char Khambe Wali Masjid (27.85916, 79.91037) on Chowk-Keruganj Rd, Shahjahanpur (242001).
HOME_LAT = 27.8586
HOME_LON = 79.9101
HOME_LABEL = "Charkhambha, Shahjahanpur"

OSRM_BASE = "https://router.project-osrm.org/route/v1/driving"
USER_AGENT = "mom_schools_transfer_helper/1.0 (personal educational use)"

# Friendly Shahjahanpur road/highway labels (expanded after inspecting actual OSM refs/names)
ROAD_REF_LABELS = {
    "SH29": "Kanth / Bareilly More Rd (SH-29)",
    "SH-29": "Kanth / Bareilly More Rd (SH-29)",
    "NH30": "Bareilly Highway (NH-30)",
    "NH-30": "Bareilly Highway (NH-30)",
    "NH24": "Bareilly Highway (NH-30 / old NH-24)",
    "NH731": "Shahjahanpur Bypass / Hardoi Rd (NH-731)",
    "NH-731": "Shahjahanpur Bypass / Hardoi Rd (NH-731)",
    "NH731K": "Shahjahanpur–Bisalpur Rd (NH-731K)",
    "NH-731K": "Shahjahanpur–Bisalpur Rd (NH-731K)",
    "NH730C": "Tilhar–Farrukhabad Rd (NH-730C)",
    "NH-730C": "Tilhar–Farrukhabad Rd (NH-730C)",
    "SH25": "Pawayan / Pilibhit Rd (SH-25)",
    "SH-25": "Pawayan / Pilibhit Rd (SH-25)",
    "NH730": "NH-730 Highway",
    "NH-730": "NH-730 Highway",
    "SH43": "Farrukhabad / Jalalabad Rd (SH-43)",
    "SH-43": "Farrukhabad / Jalalabad Rd (SH-43)",
    "SH93": "Tilhar–Nigohi Rd (SH-93)",
    "SH-93": "Tilhar–Nigohi Rd (SH-93)",
    "ODR21": "District Link Rd (ODR-21)",
    "ODR23": "District Link Rd (ODR-23)",
    "NEX": "Ganga Expressway",
    "MDR": "District Road",
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def bearing_label(lat1: float, lon1: float, lat2: float, lon2: float) -> str:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    deg = (math.degrees(math.atan2(y, x)) + 360.0) % 360.0
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return dirs[int((deg + 22.5) // 45) % 8]


def fetch_osrm(lat: float, lon: float) -> dict | None:
    url = f"{OSRM_BASE}/{HOME_LON},{HOME_LAT};{lon},{lat}?overview=simplified&steps=true&geometries=geojson"
    headers = {"User-Agent": USER_AGENT}
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            if data.get("code") == "Ok" and data.get("routes"):
                return data["routes"][0]
            return None
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                wait = 1.5 * (2 ** attempt)
                time.sleep(wait)
                continue
            print(f"    HTTP error {e.code} for ({lat}, {lon})")
            return None
        except Exception as e:
            if attempt < 3:
                time.sleep(1.5 * (2 ** attempt))
                continue
            print(f"    Request failed for ({lat}, {lon}): {e}")
            return None
    return None


def downsample_coords(coords_lonlat: list[list[float]], max_pts: int = 35) -> list[list[float]]:
    """Flip GeoJSON [lon, lat] -> Leaflet [lat, lon], round to 4 decimals, keep <= max_pts."""
    if not coords_lonlat:
        return []
    pts = [[round(c[1], 4), round(c[0], 4)] for c in coords_lonlat]
    # Remove consecutive exact duplicates
    dedup = [pts[0]]
    for p in pts[1:]:
        if p != dedup[-1]:
            dedup.append(p)
    if len(dedup) <= max_pts:
        return dedup
    # Uniform sampling preserving first and last point
    result = [dedup[0]]
    step = (len(dedup) - 1) / (max_pts - 1)
    for i in range(1, max_pts - 1):
        result.append(dedup[int(round(i * step))])
    result.append(dedup[-1])
    return result


def normalize_ref(ref: str) -> str:
    return re.sub(r"\s+", "", (ref or "").upper()).split(";")[0]


def friendly_road_name(name: str, ref: str) -> str:
    rkey = normalize_ref(ref)
    if rkey:
        if rkey in ROAD_REF_LABELS:
            return ROAD_REF_LABELS[rkey]
        # Format like SH29 -> SH-29, NH30 -> NH-30
        m = re.match(r"^(NH|SH|MDR)(\d+[A-Z]?)$", rkey)
        if m:
            nice_ref = f"{m.group(1)}-{m.group(2)}"
            if name and name.lower() not in (rkey.lower(), nice_ref.lower()):
                return f"{name} ({nice_ref})"
            return f"Highway {nice_ref}"
        if name:
            return f"{name} ({ref.strip()})"
        return ref.strip()
    clean = (name or "").strip()
    if clean:
        return clean
    return ""


def summarize_route_steps(steps: list[dict], road_dist_km: float, school: dict) -> tuple[str, list[str]]:
    """Build concise Mom-friendly main_road_corridor and route_steps_short from OSRM steps."""
    # Group consecutive segments by friendly road label (empty = unnamed/local road)
    grouped: list[dict] = []
    for st in steps:
        dist_m = float(st.get("distance") or 0.0)
        if dist_m <= 1.0:
            continue
        label = friendly_road_name(st.get("name", ""), st.get("ref", ""))
        if grouped and grouped[-1]["label"] == label:
            grouped[-1]["dist_m"] += dist_m
        else:
            grouped.append({"label": label, "dist_m": dist_m})

    # Extract meaningful named/highway corridors (>= 0.3 km) and track trailing/total unnamed village road
    major_segments: list[dict] = []
    unnamed_after_major_m = 0.0
    total_unnamed_m = 0.0
    seen_major = False

    for g in grouped:
        if g["label"]:
            if g["dist_m"] >= 300:
                if major_segments and major_segments[-1]["label"] == g["label"]:
                    major_segments[-1]["dist_m"] += g["dist_m"]
                else:
                    major_segments.append({"label": g["label"], "dist_m": g["dist_m"]})
                seen_major = True
                unnamed_after_major_m = 0.0
            else:
                if seen_major:
                    unnamed_after_major_m += g["dist_m"]
                total_unnamed_m += g["dist_m"]
        else:
            if seen_major:
                unnamed_after_major_m += g["dist_m"]
            total_unnamed_m += g["dist_m"]

    target_place = (school.get("cluster") or school.get("village") or "").strip()

    if not major_segments:
        corridor = f"Via local road towards {target_place} ({road_dist_km:.1f} km)"
        steps_short = [f"Direct local road to {school.get('village') or target_place} — {road_dist_km:.1f} km"]
        return corridor, steps_short

    # Keep up to 3 most significant ordered highway/named segments for readability
    if len(major_segments) > 3:
        major_segments = sorted(
            sorted(enumerate(major_segments), key=lambda x: x[1]["dist_m"], reverse=True)[:3],
            key=lambda x: x[0],
        )
        major_segments = [x[1] for x in major_segments]

    corridor_parts = []
    steps_short = []
    for seg in major_segments:
        km = seg["dist_m"] / 1000.0
        lbl = seg["label"]
        corridor_parts.append(f"{lbl} ({km:.1f} km)")
        steps_short.append(f"{lbl} — {km:.1f} km")

    final_link_km = unnamed_after_major_m / 1000.0
    if final_link_km >= 0.5:
        corridor_parts.append(f"{final_link_km:.1f} km village road")
        steps_short.append(f"Village approach road to {school.get('village') or target_place} — {final_link_km:.1f} km")

    # Cap steps_short to 4 items
    steps_short = steps_short[:4]
    corridor = "Via " + " → ".join(corridor_parts)
    return corridor, steps_short


def realistic_drive_min(road_dist_km: float, osrm_min: float) -> int:
    return max(5, max(round(osrm_min * 1.45) + 4, round((road_dist_km / 28.0) * 60.0) + 3))


def save_cache(cache: dict) -> None:
    CACHE_JSON.write_text(json.dumps(cache, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Re-fetch all routes from OSRM")
    args = parser.parse_args()

    schools = json.loads(ENRICHED_JSON.read_text(encoding="utf-8"))
    if len(schools) != 197:
        print(f"WARNING: expected 197 schools, found {len(schools)}")

    cache: dict = {
        "home": {"lat": HOME_LAT, "lon": HOME_LON, "label": HOME_LABEL},
        "routes": {},
    }
    if CACHE_JSON.exists() and not args.force:
        try:
            loaded = json.loads(CACHE_JSON.read_text(encoding="utf-8"))
            if isinstance(loaded, dict) and isinstance(loaded.get("routes"), dict):
                cache["routes"] = loaded["routes"]
        except Exception:
            pass

    routes_map: dict = cache["routes"]
    distinct_refs: set[str] = set()
    distinct_names: set[str] = set()
    fetched_new = 0
    failed = 0

    print(f"Precomputing driving routes from {HOME_LABEL} ({HOME_LAT}, {HOME_LON}) for {len(schools)} schools...")

    for i, s in enumerate(schools, 1):
        u = s["udise_code"]
        lat, lon = float(s["lat"]), float(s["lon"])
        straight_km = haversine_km(HOME_LAT, HOME_LON, lat, lon)
        bearing = bearing_label(HOME_LAT, HOME_LON, lat, lon)

        entry = routes_map.get(u)
        if not entry or args.force or "raw_steps" not in entry:
            rt = fetch_osrm(lat, lon)
            time.sleep(0.15)
            fetched_new += 1
            if rt:
                dist_m = float(rt["distance"])
                dur_s = float(rt["duration"])
                raw_steps = [
                    {
                        "name": (st.get("name") or "").strip(),
                        "ref": (st.get("ref") or "").strip(),
                        "distance": round(float(st.get("distance") or 0.0), 1),
                    }
                    for st in rt["legs"][0]["steps"]
                    if float(st.get("distance") or 0.0) > 1.0
                ]
                coords = downsample_coords(rt["geometry"]["coordinates"], max_pts=35)
                entry = {
                    "source": "osrm_driving",
                    "distance_m": round(dist_m, 1),
                    "duration_s": round(dur_s, 1),
                    "raw_steps": raw_steps,
                    "route_coords": coords,
                }
            else:
                failed += 1
                est_km = round(straight_km * 1.28, 1)
                entry = {
                    "source": "fallback_est",
                    "distance_m": round(est_km * 1000.0, 1),
                    "duration_s": round((est_km / 30.0) * 3600.0, 1),
                    "raw_steps": [],
                    "route_coords": [[round(HOME_LAT, 4), round(HOME_LON, 4)], [round(lat, 4), round(lon, 4)]],
                }
            routes_map[u] = entry
            if fetched_new % 20 == 0:
                save_cache(cache)
                print(f"  Progress: {i}/{len(schools)} (fetched={fetched_new}, fallback={failed})")

        # Track distinct refs/names for inspection
        for st in entry.get("raw_steps", []):
            if st.get("ref"):
                distinct_refs.add(st["ref"])
            if st.get("name"):
                distinct_names.add(st["name"])

        road_dist_km = round(entry["distance_m"] / 1000.0, 1)
        osrm_min = round(entry["duration_s"] / 60.0)
        drive_min = realistic_drive_min(road_dist_km, osrm_min)

        if entry["source"] == "osrm_driving":
            corridor, steps_short = summarize_route_steps(entry.get("raw_steps", []), road_dist_km, s)
        else:
            target = (s.get("cluster") or s.get("village") or "").strip()
            corridor = f"Via local road towards {target} (~{road_dist_km:.1f} km est.)"
            steps_short = [f"Estimated route to {s.get('village') or target} — ~{road_dist_km:.1f} km"]

        entry["road_dist_km"] = road_dist_km
        entry["osrm_duration_min"] = osrm_min
        entry["road_duration_min"] = drive_min
        entry["main_road_corridor"] = corridor
        entry["route_steps_short"] = steps_short

        # Update school record
        s["dist_charkhambha_km"] = round(straight_km, 2)
        s["bearing_from_charkhambha"] = bearing
        s["road_dist_km"] = road_dist_km
        s["osrm_duration_min"] = osrm_min
        s["road_duration_min"] = drive_min
        s["main_road_corridor"] = corridor
        s["route_steps_short"] = steps_short
        s["route_source"] = entry["source"]

    save_cache(cache)
    ENRICHED_JSON.write_text(json.dumps(schools, indent=2, ensure_ascii=False), encoding="utf-8")

    osrm_ok = sum(1 for s in schools if s.get("route_source") == "osrm_driving")
    print(f"\nDone! OSRM driving routes: {osrm_ok}/{len(schools)} | Fallback: {len(schools) - osrm_ok}")
    print(f"Distinct OSM refs ({len(distinct_refs)}): {sorted(distinct_refs)}")
    print(f"Distinct OSM names ({len(distinct_names)}): {sorted(distinct_names)[:40]}")

    # Sanity checks
    anomalies = []
    for s in schools:
        rkm = s["road_dist_km"]
        skm = s["dist_charkhambha_km"]
        if rkm < skm * 0.9 or rkm > 85.0:
            anomalies.append(f"{s['block_name'][:3]}#{s['sl_no']} {s['school_name']}: straight={skm}km road={rkm}km")
    if anomalies:
        print(f"ANOMALIES ({len(anomalies)}):")
        for a in anomalies:
            print("  -", a)
    else:
        print("All 197 route distances passed sanity check (road >= 0.9*straight and <= 85 km)!")

    # Spot-check 10 schools across 3 blocks
    print("\nSpot-check routes:")
    sample_keys = [
        ("DADRAUL", 14), ("DADRAUL", 29), ("DADRAUL", 42), ("DADRAUL", 1),
        ("KANTH", 2), ("KANTH", 31), ("KANTH", 58),
        ("TILHAR", 9), ("TILHAR", 16), ("TILHAR", 38),
    ]
    for blk, sl in sample_keys:
        s = next((x for x in schools if x["block_name"] == blk and x["sl_no"] == sl), None)
        if s:
            print(f"  {blk[:3]} #{sl:02d} {s['school_name']}: {s['road_dist_km']} km | ~{s['road_duration_min']} min | {s['main_road_corridor']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
