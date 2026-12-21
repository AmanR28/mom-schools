# Methodology & Data Verification

## 1. Image Transcription & UDISE+ Cross-Verification

1. Three printed photo sets are preserved unmodified in `raw/`:
   - `raw/source_school_list.jpg`: **DADRAUL** (`65` schools, `Sl. No. 1–65`, prefix `092201`)
   - `raw/source_kanth_list.jpg`: **KANTH** (`64` schools, `Sl. No. 1–64`, prefix `092211`)
   - `raw/source_tilhar_list.jpg`: **TILHAR** (`68` schools, `Sl. No. 1–68`, prefix `092208`)
2. All `197` rows were transcribed into `data/schools_extracted.{csv,json,md}`.
3. `scripts/fetch_udise_metadata.py` fetched public profiles from `https://stackschools.com/schools/{udise_code}`:
   - **196/197** fetched cleanly from `stackschools.com` with **0 low-similarity name mismatches (`<0.65`)**.
   - **1/197** (`TILHAR #9 COMP RAJANPUR`, `09220802203`) returned a persistent HTTP 500 on `stackschools.com`; verified public fields (`Rajanpur`, CRC `Rajanpur`, PIN `242307`, `53` students, `2` teachers, `3` classrooms, `1` boys / `2` girls toilets) were recorded from `schools.org.in`, leaving unverified fields (`boundary_wall`, `drinking_water`, `hand_wash`, `library`, `class_enrolment`) honestly blank/`null`.
4. **4 Sheet-vs-UDISE+ category discrepancies** are preserved verbatim on the sheet side and surfaced with warning badges in the UI: `DAD #42 Shabajnagar`, `TIL #16 Trilokpur`, `TIL #62 Khanpura`, `TIL #63 Narsa Nagla`.

## 2. Multi-Block Geocoding & Cluster Disambiguation

Because `kys.udiseplus.gov.in` does not expose a public GPS API, coordinates were resolved at the **village center** level by `scripts/geocode_schools.py`:

1. **Per-Block Geographic Envelopes:**
   - `DADRAUL`: `[27.68, 28.02] × [79.68, 80.06]` (existing Dadraul HTTP cache keys and coordinates preserved unchanged)
   - `KANTH`: `[27.58, 27.98] × [79.55, 79.95]`
   - `TILHAR`: `[27.84, 28.20] × [79.52, 79.95]`
2. **Generic Fallback Rejection:** Rejects matches reducing to `Shahjahanpur`, `Sadar`, `Uttar Pradesh`, `Jalalabad`, or generic block HQs except for schools genuinely located in those towns (`DAD #14 Dadraul`, `KAN #2/#34/#35 Kanth`).
3. **Block-Namespaced CRC Anchors (24 Pairs):** Geocoded all 7 Dadraul + 9 Kanth + 8 Tilhar CRCs before matching villages.
4. **CRC & Village Disambiguation Overrides:**
   - **DADRAUL:** `Chandapur` → `Chandapur Barkatpur`; `Khiriya Heer` → `Khiriaheer` (LGD 134321, ~1.5 km N of Itaura); 14 verified alternate-village overrides including `Sura`→`Seora`, `Mohaddinpur`→`Mohiuddinpur`, `Iknaura`→`Akhtyar Nagar`, `Kutuapur`→`Kutuwapur Elaka Bareng`, `Bankiya`→`Bakia`, `Kapsera`→`Kapsenda`, `Manpur`→`Manpur Mukilapur`, `Siromannagar`→`Siromanpur`, and `Rampur`→`Rampur Naveen` (`cluster_approx`).
   - **KANTH:**
     - `KANTH:Audapur` → `27.8077, 79.7233` (MapsofIndia LGD 134060 — fixes wrong match to southern `Daudapur`!)
     - `KANTH:Kaudha` → `27.7491, 79.7656` (MapsofIndia `Kaurha`)
     - Verified villages: `Barenda`→`Munawarganj Barenda`, `Imaliya`→`Emliya` (LGD 134146), `Devriya Jhala`→`Deora Jhala`, `Pandecha`→`Pandaincha` (LGD 134302), `Mudia Aas`→`Mundiya Aas` (LGD 134092), `Kuiyan E. Kataiya`→`Kuiya / Kataiya`, `Audapur`→LGD 134060, `Kanya Mohanpur`→`Mohanpur (Sadar)`, `Simara Khera`→`Simra (Sadar)`.
     - Honest `cluster_approx`: `Duhia` (Kurriya Kalan CRC) and `Babauri` (Kanth CRC).
   - **TILHAR:**
     - `TILHAR:Chwarkhas` → `27.959279, 79.642664` (ArcGIS `Chavar Khas`)
     - Verified villages: `Talvipur Deoria`→`Talbipur`, `Salempur Pahara`→`Pahara` (Tilhar), `Bhureli`→`Mustafabad Urf Bhureli`, `Jenuari`→`Janyuri` (LGD 133692).
     - Honest `cluster_approx`: `Khanpura` (Rujwari CRC — avoids wrong match to Dadraul's `Khanpur` 11.5 km SE).

## 3. Automated QA (`scripts/verify_data.py`)

Verified invariants:
- **197/197** rows (`88 COMP`, `109 UPS`), **197** unique UDISE codes, contiguous per-block `sl_no`
- Per-block envelopes strictly respected, **0** generic Shahjahanpur city fallback pins
- **163** `verified_village` · **26** `web_verified_village` · **4** `cluster_approx` · **4** `needs_review` · **0** `unresolved`
- Same-village pairs (`Kanth`, `Pithnapur`, `Khwaja Saray`, `Milkipur`, `Mohammadpur Hara`) intentionally share village coordinates and are visually fanned ~55 m apart in Leaflet so every pin is individually clickable.

## 4. Charkhambha Default Home & Precomputed Road Routing

- **Default Home Coordinates:** **Charkhambha, Shahjahanpur (`27.8586° N, 79.9101° E`)**, verified as the midpoint of ArcGIS POIs `Masjid Char Khamba` (`27.85795, 79.90989`, score `97.75`) and `Char Khambe Wali Masjid` (`27.85916, 79.91037`, score `93.68`) on Chowk–Char Khamba–Keruganj Road (`242001`), corroborated by OSM `Keruganj` (`27.85829, 79.90710`).
- **Precomputed Driving Routes (`scripts/fetch_routes.py`):** Queries the free public **OSRM** driving endpoint (`router.project-osrm.org`) to capture actual road distances, driving geometries (downsampled to ≤35 Leaflet points per route in `data/routes_charkhambha_cache.json`), and ordered major highway/road segments (e.g. `SH-29`, `NH-30`, `SH-25`, `NH-730C`).
- **Realistic Travel Time:** Scales raw OSRM open-road duration (`max(round(osrm_min * 1.45) + 4, round(road_dist_km / 28 * 60) + 3)`) to better reflect Shahjahanpur city traffic and rural link roads.
- **Zero-API-Key Live Navigation:** Clicking **Open Live Navigation in Google Maps** opens the free universal Google Maps directions URL for real-time traffic and turn-by-turn voice guidance.

## 5. Known Limitations

- **Village Center vs. School Gate:** Open GIS databases map villages rather than individual government school buildings. Always inspect **Satellite + Roads** or tap **Exact Gate** / **Directions**.
- **Precomputed vs. Live Traffic:** Embedded routes use OpenStreetMap geometry and realistic baseline times rather than live road closures/traffic; always verify on Google Maps before travel.
- **UDISE+ Snapshot Age:** Student/teacher/facility metrics reflect the latest indexed public snapshot and may change after annual transfers or admissions.
