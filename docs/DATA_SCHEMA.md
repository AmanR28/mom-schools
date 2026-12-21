# Data Schema Reference

## 1. `data/schools_extracted.csv` & `data/schools_extracted.json`

Verbatim transcription of all **197 rows** across the 3 printed photo sets in `raw/`:
- `DADRAUL` (`raw/source_school_list.jpg`): `65` rows (`sl_no` `1–65`, `092201`)
- `KANTH` (`raw/source_kanth_list.jpg`): `64` rows (`sl_no` `1–64`, `092211`)
- `TILHAR` (`raw/source_tilhar_list.jpg`): `68` rows (`sl_no` `1–68`, `092208`)

| Field | Type | Description |
| :--- | :--- | :--- |
| `sl_no` | integer | Printed serial number within its block sheet (`1–65`, `1–64`, `1–68`) |
| `block_name` | string | `DADRAUL`, `KANTH`, or `TILHAR` |
| `school_name` | string | Exact school name from the printed sheets |
| `udise_code` | string (11 digits) | Official unique UDISE+ code (`092201xxxxx`, `092211xxxxx`, `092208xxxxx`) |
| `category` | string | Printed category: `COMP` (`88`) or `UPS` (`109`) |
| `amendment` | string | Amendment column from sheet (blank for all 197 rows) |

## 2. `data/schools_enriched.json` (and embedded `<script id="schools-data">` in `index.html`)

Extends each record from `schools_extracted.json` with verified UDISE+ metadata and geocoded location fields:

### Identity & Administrative Fields
- `official_name` (string): School name recorded on StackSchools / UDISE+ (or `schools.org.in` for `09220802203`)
- `village`, `cluster` (CRC), `pincode`, `block`, `district`, `state` (strings)
- `stackschools_url` (string): `https://stackschools.com/schools/{udise_code}`

### Geographic & Distance Fields
- `lat`, `lon` (float): WGS84 coordinates strictly inside each block's verified envelope
  - `DADRAUL`: `[27.68, 28.02] × [79.68, 80.06]`
  - `KANTH`: `[27.58, 27.98] × [79.55, 79.95]`
  - `TILHAR`: `[27.84, 28.20] × [79.52, 79.95]`
- `coord_precision` (enum):
  - `verified_village` (`163` schools) — Automated match confirmed by fuzzy name + CRC proximity
  - `web_verified_village` (`26` schools) — Disambiguated/verified using alternate official spellings, `villageinfo.in`, or `mapsofindia.com`
  - `needs_review` (`4` schools) — Verified village hit slightly over 12 km from CRC or compound name (`KAN #26`, `KAN #42`, `KAN #53`, `TIL #55`)
  - `cluster_approx` (`4` schools) — Placed at CRC vicinity pending exact building check (`DAD #23`, `KAN #21`, `KAN #64`, `TIL #62`)
- `coord_source`, `coord_matched_place`, `coord_note` (strings)
- `dist_charkhambha_km` (float): Straight-line km from default Home **Charkhambha, Shahjahanpur** (`27.8586, 79.9101`)
- `bearing_from_charkhambha` (string): 8-point compass direction from Charkhambha
- `road_dist_km` (float): Actual driving road distance in km from Charkhambha (precomputed via OSRM)
- `osrm_duration_min` (int): Raw OSRM highway/open-road duration in minutes
- `road_duration_min` (int): Realistic Shahjahanpur door-to-door driving time estimate in minutes
- `main_road_corridor` (string): Mom-friendly route summary highlighting main highways/roads & village link road
- `route_steps_short` (list[string]): 1–4 concise step-by-step road segments with distances
- `route_source` (string): `"osrm_driving"` (or `"fallback_est"` if OSRM failed)
- `dist_city_km` (float): Straight-line km from Shahjahanpur City Center (`27.8815, 79.9092`)
- `bearing_from_city` (string): 8-point compass direction (`N`, `NE`, `E`, `SE`, `S`, `SW`, `W`, `NW`)
- `dist_dadraul_hq_km` (float): Straight-line km from Dadraul Block HQ (`27.82638, 79.86772`)
- `dist_block_hq_km` (float): Straight-line km from the school's own Block HQ (`Dadraul`, `Kanth`, or `Tilhar`)
- `dist_cluster_km` (float): Straight-line km from the school's `BLOCK:CRC` anchor

### UDISE+ Profile & Facility Fields
- `year_of_establishment` (int | null)
- `total_students`, `total_teachers` (int | null)
- `student_teacher_ratio` (float | null): `round(total_students / total_teachers, 1)`
- `class_enrolment` (object): Keys `"I"`..`"VIII"` with integer student counts (empty `{}` for fallback record `09220802203`)
- `school_category_udise`, `school_type`, `management`, `status`, `location_type`, `building_status`, `boundary_wall` (strings)
- `classes_from`, `classes_to`, `classrooms`, `other_rooms`, `boys_toilets`, `girls_toilets`, `cwsn_toilets` (int | null)
- `drinking_water`, `hand_wash`, `library`, `reading_corner`, `book_bank`, `internet` (bool | null)
- `ict_devices` (object): `{ laptop, desktop, tablet, digiboard, led, printer, scanner, dth, generator }`

## 3. `data/routes_charkhambha_cache.json`

Caches OSRM driving route responses from Charkhambha (`27.8586, 79.9101`) to all 197 schools, including simplified Leaflet `[lat, lon]` polylines (`route_coords`, ≤35 points per route) embedded in `<script id="routes-data">` inside `index.html`.

## 4. `data/geocode_audit.json`

Contains `{ "clusters": {...}, "schools": [...] }`, with 24 block-namespaced `BLOCK:CRC` anchor entries (`DADRAUL:*`, `KANTH:*`, `TILHAR:*`) and top geocoding candidates for all 197 schools.

## 5. `gemini_setup/schools_knowledge_for_gemini.csv`

Auto-generated 24-column clean CSV (`Block`, `Sl_No`, `School_Name`, `Official_UDISE_Name`, `UDISE_Code`, `Category`, `Classes`, `Village`, `Cluster_CRC`, `Road_Dist_Charkhambha_km`, `Est_Drive_Min`, `Main_Road_Route`, `Students`, `Teachers`, `PTR`, `Classrooms`, `Boundary_Wall`, `Girls_Toilets`, `Drinking_Water`, `Library`, `Pin_Accuracy`, `Sheet_vs_UDISE_Note`, `Lat`, `Lon`) designed for uploading directly to a **Gemini Gem** or **NotebookLM**.

## 6. Browser `localStorage` State (`index.html`)

- **Key:** `dadraul_schools_state_v1` *(kept unchanged for backwards compatibility with saved Dadraul notes/shortlists)*
- **Format:**
  ```json
  {
    "home": { "lat": 27.8586, "lon": 79.9101, "label": "Charkhambha, Shahjahanpur" },
    "reviews": {
      "09220107004": {
        "status": "preferred",
        "priority": 1,
        "note": "Close to Dadraul HQ, good pucca road"
      }
    }
  }
  ```
- Exported/imported via **Backup Notes** / **Restore Notes** inside the Saved modal.
