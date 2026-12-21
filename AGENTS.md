# AGENTS.md — AI Assistant Instructions

This file defines repository conventions, commands, and non-negotiable invariants for AI coding/research agents working inside `/mnt/Project/Self/mom_schools`.

## Purpose

A static, self-contained HTML transfer-decision tool for **197 government schools** across **3 blocks** of **Shahjahanpur District, Uttar Pradesh**:
- **Dadraul** (`092201`): 65 schools (`27 COMP`, `38 UPS`, 7 CRCs)
- **Kanth** (`092211`): 64 schools (`30 COMP`, `34 UPS`, 9 CRCs)
- **Tilhar** (`092208`): 68 schools (`31 COMP`, `37 UPS`, 8 CRCs)

## Key Files & Map

- `raw/source_school_list.jpg` — Ground-truth photo for Dadraul (`Sl. No. 1–65`). Never overwrite or delete.
- `raw/source_kanth_list.jpg` — Ground-truth photo for Kanth (`Sl. No. 1–64`). Never overwrite or delete.
- `raw/source_tilhar_list.jpg` — Ground-truth photo for Tilhar (`Sl. No. 1–68`). Never overwrite or delete.
- `data/schools_extracted.{csv,json,md}` — Verbatim extracted lists (`197` rows: `88 COMP`, `109 UPS`).
- `data/udise_metadata_cache.json` — Cached UDISE+ metadata (`196` from `stackschools.com`, `1` verified fallback from `schools.org.in` for `09220802203`).
- `data/schools_enriched.{json,csv}` — Merged source lists + UDISE+ metadata + verified coordinates.
- `data/geocode_audit.json` — Geocoding provenance, 24 `BLOCK:CRC` anchor coordinates, and candidate audit log.
- `scripts/` — Zero-dependency Python 3 stdlib scripts (`fetch_udise_metadata.py`, `geocode_schools.py`, `verify_data.py`, `build_html.py`).
- `index.html` — Generated single-file web app (Leaflet 1.9.4 via CDN + embedded JSON). **Do not edit data inside `index.html` by hand**; edit `data/` or `scripts/build_html.py` and re-run.
- `docs/` — Read [`docs/KNOWLEDGE.md`](docs/KNOWLEDGE.md), [`docs/DATA_SCHEMA.md`](docs/DATA_SCHEMA.md), and [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) before answering domain questions or modifying data.

## Standard Commands

```bash
# 1. Refresh UDISE+ metadata cache (uses cache by default; pass --force to re-fetch)
python3 scripts/fetch_udise_metadata.py

# 2. Re-run multi-block geocoding & cluster disambiguation (uses .geocode_http_cache.json)
python3 scripts/geocode_schools.py

# 3. Validate completeness, uniqueness, UDISE match & per-block geographic bounds
python3 scripts/verify_data.py

# 4. Rebuild self-contained index.html and data/schools_enriched.csv
python3 scripts/build_html.py
```

## Non-Negotiable Invariants

1. **Preserve verbatim sheet transcription:** Never overwrite or delete any source photo in `raw/`. Keep `sl_no`, `block_name`, `school_name`, `udise_code`, and `category` aligned verbatim with the printed sheets. Surface sheet-vs-UDISE+ category discrepancies (`DAD #42`, `TIL #16`, `TIL #62`, `TIL #63`) via `official_name` and UI warning badges — never silently alter the sheet's `category`.
2. **Never fabricate coordinates:** All coordinates must stay verified inside their block envelopes (`DADRAUL`: `[27.68, 28.02] × [79.68, 80.06]`; `KANTH`: `[27.58, 27.98] × [79.55, 79.95]`; `TILHAR`: `[27.84, 28.20] × [79.52, 79.95]`) and must never fall back to generic Shahjahanpur city center `(27.88165, 79.90918)`. Document any manual override in `VERIFIED_OVERRIDES` / `CLUSTER_OVERRIDES` inside `scripts/geocode_schools.py` with its source and honest `coord_precision`.
3. **Verify & rebuild after any edit:** Always run `python3 scripts/verify_data.py` and `python3 scripts/build_html.py` after updating data, overrides, or HTML templates.
4. **Preserve browser `localStorage` compatibility:** Keep `STORAGE_KEY = "dadraul_schools_state_v1"` and the `{ home, reviews }` schema backwards-compatible so saved user notes and shortlist ranks are never lost.
5. **Respect anti-bot boundaries:** Never attempt to scrape or bypass CAPTCHAs on `kys.udiseplus.gov.in`.
