# Mom's School Transfer Helper — Shahjahanpur (Dadraul · Kanth · Tilhar)

A simple, Mom-friendly, self-contained HTML transfer-decision tool for **197 government schools** across **3 blocks** of **Shahjahanpur District, Uttar Pradesh** (`88 COMP`, `109 UPS`), with **precomputed real driving routes from Charkhambha, Shahjahanpur**:

- **Dadraul** (`092201`): **65 schools** (`27 COMP`, `38 UPS`, 7 CRCs)
- **Kanth** (`092211`): **64 schools** (`30 COMP`, `34 UPS`, 9 CRCs)
- **Tilhar** (`092208`): **68 schools** (`31 COMP`, `37 UPS`, 8 CRCs)

## Quick Start

- **Option 1 (Easiest):** Double-click [`index.html`](index.html) to open directly in Chrome, Edge, Firefox, or Safari (desktop or phone). All 197 schools + real driving route lines from Charkhambha are embedded inside the single HTML file.
- **Option 2 (Go Live for Free + Gemini Snapshot Links):** See [`gemini_setup/SETUP_AND_HOSTING_GUIDE.md`](gemini_setup/SETUP_AND_HOSTING_GUIDE.md) for 60-second **Netlify Drop**, **GitHub Pages**, or **Cloudflare Pages** hosting — plus ready-to-paste instructions for your **Gemini Gem**!

## Key Features (Designed for Easy Use on a Phone)

- **Fixed Default Home — Charkhambha, Shahjahanpur (`27.8586, 79.9101`):** No accidental resets or complicated setup. Every distance, travel time, and main road route starts from Charkhambha.
- **Prominent Main Road Route Card at the Top:** Tap any school card (or map pin) and a bold **Route Card** immediately appears **at the very top** showing real road distance (km), estimated travel time, **main highway/road route**, a crisp blue route line drawn on the map, and a big green 1-tap **"Open Live Navigation in Google Maps"** button.
- **Direct Export (Zero Checkboxes):** Filter whatever list you want, then tap **`📤 Export List`** → choose **WhatsApp**, **Excel / CSV**, or **Print**. Always exports whatever schools are currently visible on screen.
- **Shareable URL Deep-Link Filters:** Open directly to specific schools or areas — ideal for Mom's counseling-day **Gemini photo snapshot** workflow:
  - Specific schools: `?udise=09220100203,09220107004,09221101217`
  - Single school auto-route: `?udise=09221101217`
  - Block + Category + Max Road km: `?block=KANTH&cat=COMP&maxkm=20`
  - Location / CRC search: `?q=Banthara` or `?crc=Rajanpur`
  - Radius around coordinates: `?near=27.808,79.793&radius=8`
- **Simple, Clean Controls:** Block chips (`All 197`, `Dadraul 65`, `Kanth 64`, `Tilhar 68`), 1-tap quick chips (`COMP 1–8`, `UPS 6–8`, `⭐ Saved`, `≤ 10 km`, `≤ 15 km`, `≤ 20 km`), collapsible `More` filters, and large mobile-friendly cards (`360px+` tested).
- **Backwards-Compatible Persistence:** Uses `localStorage` key `dadraul_schools_state_v1` so previously saved notes and shortlist ranks remain intact.

## Folder Structure

```text
mom_schools/
├── index.html                           # Self-contained Mom-friendly web app (deploy this!)
├── README.md                            # Project overview & quick start
├── AGENTS.md                            # AI assistant rules, commands & invariants
├── gemini_setup/
│   ├── schools_knowledge_for_gemini.csv # Clean 24-col CSV for Gemini Gem / NotebookLM
│   ├── GEMINI_GEM_INSTRUCTIONS.md       # Copy-paste Gem prompt for photo snapshots -> filtered link
│   └── SETUP_AND_HOSTING_GUIDE.md       # Free hosting, Gemini setup & API key explanation
├── raw/
│   ├── source_school_list.jpg           # Dadraul printed sheets photo (Sl. 1–65)
│   ├── source_kanth_list.jpg            # Kanth printed sheets photo (Sl. 1–64)
│   └── source_tilhar_list.jpg           # Tilhar printed sheets photo (Sl. 1–68)
├── data/
│   ├── schools_extracted.{csv,json,md}  # Verbatim transcription (197 rows)
│   ├── udise_metadata_cache.json        # Cached UDISE+ metadata (196 StackSchools + 1 schools.org.in)
│   ├── routes_charkhambha_cache.json    # Precomputed OSRM driving routes & polylines from Charkhambha
│   ├── schools_enriched.json            # Final merged + geocoded + routed dataset
│   ├── schools_enriched.csv             # Flat spreadsheet export
│   └── geocode_audit.json               # 24 Block:CRC anchors & candidate audit log
├── scripts/
│   ├── fetch_udise_metadata.py          # Fetch & cross-check UDISE+ profiles (stdlib only)
│   ├── geocode_schools.py               # Multi-block geocoder + CRC disambiguator
│   ├── fetch_routes.py                  # Precompute OSRM driving routes from Charkhambha
│   ├── verify_data.py                   # Automated QA checks (197/197, bounds & routes)
│   └── build_html.py                    # Generates index.html, enriched CSV & Gemini CSV
└── docs/
    ├── KNOWLEDGE.md                     # Block domain knowledge, CRC tables & stats
    ├── DATA_SCHEMA.md                   # Schemas for JSON/CSV files & browser localStorage
    └── METHODOLOGY.md                   # OCR verification, geocoding, routing & limits
```

## Reproducing the Data Pipeline

All scripts use **Python 3 standard library only** (no `pip install` needed):

```bash
python3 scripts/fetch_udise_metadata.py
python3 scripts/geocode_schools.py
python3 scripts/fetch_routes.py
python3 scripts/verify_data.py
python3 scripts/build_html.py
```

## API Keys?

**Zero API keys are required.** Real road distances, drive times, main road summaries, and map route lines are precomputed via free OpenStreetMap/OSRM routing, and the big green navigation button launches the **Google Maps app** directly via its free universal URL. See [`gemini_setup/SETUP_AND_HOSTING_GUIDE.md`](gemini_setup/SETUP_AND_HOSTING_GUIDE.md) for optional Google Maps Platform API details.
