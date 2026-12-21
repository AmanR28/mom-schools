#!/usr/bin/env python3
"""Compile data/schools_enriched.json + data/routes_charkhambha_cache.json into:
  1. index.html — self-contained, Mom-friendly multi-block school transfer explorer
     with precomputed real road routes from Charkhambha, Shahjahanpur,
     direct list export (no checkboxes), and URL query-parameter deep-link filters.
  2. data/schools_enriched.csv — flat spreadsheet export of all enriched fields.
  3. gemini_setup/schools_knowledge_for_gemini.csv — clean CSV knowledge base for Gemini Skill / Notebook.
  4. gemini_setup/mom-school-transfer-helper/references/schools_knowledge_for_gemini.csv +
     gemini_setup/mom-school-transfer-helper.zip — ready-to-upload Gemini Skill package.

Covers Dadraul (65), Kanth (64), and Tilhar (68) = 197 govt. schools in Shahjahanpur, UP.
Uses Python 3 stdlib only.
"""

from __future__ import annotations

import csv
import json
import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENRICHED_JSON = ROOT / "data" / "schools_enriched.json"
ROUTES_CACHE_JSON = ROOT / "data" / "routes_charkhambha_cache.json"
ENRICHED_CSV = ROOT / "data" / "schools_enriched.csv"
GEMINI_CSV = ROOT / "gemini_setup" / "schools_knowledge_for_gemini.csv"
GEMINI_SKILL_DIR = ROOT / "gemini_setup" / "mom-school-transfer-helper"
GEMINI_SKILL_MD = GEMINI_SKILL_DIR / "SKILL.md"
GEMINI_SKILL_CSV = GEMINI_SKILL_DIR / "references" / "schools_knowledge_for_gemini.csv"
GEMINI_SKILL_ZIP = ROOT / "gemini_setup" / "mom-school-transfer-helper.zip"
OUTPUT_HTML = ROOT / "index.html"

HOME_LAT = 27.8586
HOME_LON = 79.9101
HOME_LABEL = "Charkhambha, Shahjahanpur"

CSV_FIELDS = [
    "sl_no", "block_name", "school_name", "official_name", "udise_code", "category",
    "school_category_udise", "classes_from", "classes_to", "village", "cluster",
    "pincode", "lat", "lon", "coord_precision", "coord_matched_place", "coord_source",
    "dist_charkhambha_km", "bearing_from_charkhambha", "road_dist_km", "road_duration_min",
    "main_road_corridor", "route_source",
    "dist_city_km", "bearing_from_city", "dist_dadraul_hq_km", "dist_block_hq_km", "dist_cluster_km",
    "year_of_establishment", "total_students", "total_teachers", "student_teacher_ratio",
    "classrooms", "other_rooms", "building_status", "boundary_wall",
    "boys_toilets", "girls_toilets", "cwsn_toilets",
    "drinking_water", "hand_wash", "library", "reading_corner", "book_bank", "internet",
    "location_type", "school_type", "management", "status", "stackschools_url", "coord_note",
]

GEMINI_FIELDS = [
    "Block", "Sl_No", "School_Name", "Official_UDISE_Name", "UDISE_Code", "Category",
    "Classes", "Village", "Cluster_CRC", "Road_Dist_Charkhambha_km", "Est_Drive_Min",
    "Main_Road_Route", "Students", "Teachers", "PTR", "Classrooms", "Boundary_Wall",
    "Girls_Toilets", "Drinking_Water", "Library", "Pin_Accuracy", "Sheet_vs_UDISE_Note",
    "Lat", "Lon",
]


def udise_mismatch_note(s: dict) -> str:
    off = str(s.get("official_name") or "").upper()
    cat = s.get("category") or ""
    cf, ct = s.get("classes_from"), s.get("classes_to")
    if cat == "UPS" and ("COMP" in off or (cf == 1 and ct == 8)):
        return f"Printed sheet says UPS; UDISE+ lists {s.get('official_name')} (Classes {cf or '?'}-{ct or '?'}). Confirm during visit."
    if cat == "COMP" and off and "COMP" not in off and cf == 6 and ct == 8:
        return f"Printed sheet says COMP; UDISE+ lists {s.get('official_name')} (Classes 6-8). Confirm during visit."
    return ""


def bool_yn(val) -> str:
    if val is True:
        return "Yes"
    if val is False:
        return "No"
    return "Unknown"


def clean_code_prefix(val: str) -> str:
    return re.sub(r"^\d+-", "", str(val or "")).strip()


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <title>Mom's School Transfer Helper — Shahjahanpur (197 Schools)</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0%25' stop-color='%232563eb'/%3E%3Cstop offset='100%25' stop-color='%23059669'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='64' height='64' rx='14' fill='url(%23g)'/%3E%3Ctext x='32' y='41' text-anchor='middle' font-family='Arial,sans-serif' font-size='26' font-weight='800' fill='white'%3ESP%3C/text%3E%3C/svg%3E" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+Devanagari:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="" />
  <style>
    :root {
      --bg: #f1f5f9;
      --surface: #ffffff;
      --surface-soft: #f8fafc;
      --border: #e2e8f0;
      --border-strong: #cbd5e1;
      --text: #0f172a;
      --text-muted: #475569;
      --text-light: #64748b;
      --route: #2563eb;
      --route-dark: #1d4ed8;
      --route-soft: #eff6ff;
      --comp: #4f46e5;
      --comp-soft: #eef2ff;
      --ups: #059669;
      --ups-soft: #ecfdf5;
      --gmaps: #15803d;
      --gmaps-dark: #166534;
      --blk-dad: #0f766e;
      --blk-dad-soft: #ccfbf1;
      --blk-kan: #b45309;
      --blk-kan-soft: #fef3c7;
      --blk-til: #7c3aed;
      --blk-til-soft: #ede9fe;
      --gold: #d97706;
      --gold-soft: #fef3c7;
      --rose: #be123c;
      --rose-soft: #ffe4e6;
      --sky: #0284c7;
      --sky-soft: #e0f2fe;
      --danger: #dc2626;
      --danger-soft: #fee2e2;
      --radius: 14px;
      --radius-sm: 10px;
      --shadow-sm: 0 1px 3px rgba(15, 23, 42, 0.06);
      --shadow-md: 0 8px 22px rgba(15, 23, 42, 0.12);
      --shadow-lg: 0 16px 40px rgba(15, 23, 42, 0.18);
      --header-h: 62px;
    }

    * { box-sizing: border-box; }
    html, body {
      margin: 0; padding: 0; height: 100%; width: 100%;
      overflow-x: hidden;
      font-family: 'Inter', 'Noto Sans Devanagari', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      color: var(--text);
      background: var(--bg);
      -webkit-font-smoothing: antialiased;
    }
    button, input, select, textarea { font-family: inherit; }
    a { color: var(--route-dark); text-decoration: none; }
    a:hover { text-decoration: underline; }

    /* Top Header */
    .topbar {
      height: var(--header-h);
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      padding: 0 14px;
      position: relative;
      z-index: 900;
      box-shadow: var(--shadow-sm);
    }
    .brand { display: flex; align-items: center; gap: 10px; min-width: 0; flex: 1; }
    .brand-icon {
      width: 38px; height: 38px; border-radius: 11px;
      background: linear-gradient(135deg, #2563eb, #059669);
      color: #fff; display: grid; place-items: center;
      font-weight: 800; font-size: 14px; flex-shrink: 0;
    }
    .brand-text { min-width: 0; }
    .brand-title {
      font-size: 15.5px; font-weight: 800; line-height: 1.2;
      white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    .brand-title .short-title { display: none; }
    .brand-sub {
      font-size: 11.5px; color: var(--text-light); line-height: 1.25;
      white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    .topbar-actions { display: flex; align-items: center; gap: 7px; flex-shrink: 0; }
    .home-badge {
      display: inline-flex; align-items: center; gap: 5px;
      padding: 6px 11px; border-radius: 999px;
      border: 1px solid #fecdd3; background: var(--rose-soft); color: #9f1239;
      font-size: 12px; font-weight: 700; white-space: nowrap;
    }

    .btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 6px;
      padding: 8px 13px; border-radius: var(--radius-sm);
      border: 1.5px solid var(--border-strong); background: var(--surface);
      color: var(--text); font-size: 13px; font-weight: 700;
      cursor: pointer; transition: all 0.14s; white-space: nowrap;
      touch-action: manipulation; min-height: 38px;
    }
    .btn:hover { background: var(--surface-soft); border-color: #94a3b8; }
    .btn-primary { background: var(--route); color: #fff; border-color: var(--route); }
    .btn-primary:hover { background: var(--route-dark); border-color: var(--route-dark); text-decoration: none; }
    .btn-gmaps { background: var(--gmaps); color: #fff; border-color: var(--gmaps); }
    .btn-gmaps:hover { background: var(--gmaps-dark); border-color: var(--gmaps-dark); text-decoration: none; }
    .btn-emerald { background: var(--ups); color: #fff; border-color: var(--ups); }
    .btn-emerald:hover { background: #047857; border-color: #047857; text-decoration: none; }
    .btn-gold { background: var(--gold-soft); color: #92400e; border-color: #f59e0b; }
    .btn-gold:hover { background: #fde68a; }
    .btn-dark { background: #0f172a; color: #fff; border-color: #0f172a; }
    .btn-dark:hover { background: #1e293b; }
    .btn-sm { padding: 6px 10px; font-size: 12px; min-height: 34px; border-radius: 8px; }
    .btn-xs { padding: 4px 8px; font-size: 11.5px; min-height: 28px; border-radius: 7px; }
    .btn-lg { padding: 11px 16px; font-size: 14.5px; min-height: 46px; border-radius: 11px; }
    .btn-ghost { border-color: transparent; background: transparent; color: var(--text-muted); }
    .btn-ghost:hover { background: var(--surface-soft); color: var(--text); }

    /* Main Split Shell */
    .app-shell {
      height: calc(100vh - var(--header-h));
      height: calc(100dvh - var(--header-h));
      display: grid;
      grid-template-columns: 455px 1fr;
      overflow: hidden;
      position: relative;
      max-width: 100vw;
    }

    /* Sidebar */
    .sidebar {
      background: var(--surface);
      border-right: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      min-height: 0;
      overflow-y: auto;
      z-index: 400;
      position: relative;
      -webkit-overflow-scrolling: touch;
    }

    /* Active URL Filter Banner */
    .url-banner {
      display: none;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 9px 12px;
      background: #ede9fe;
      border-bottom: 1.5px solid #c4b5fd;
      color: #4c1d95;
      font-size: 12.5px;
      font-weight: 700;
      flex-shrink: 0;
    }
    .url-banner.open { display: flex; }

    /* Prominent Main Road Route Card at TOP of Sidebar */
    .route-hero-panel {
      flex-shrink: 0;
      border-bottom: 2px solid var(--border);
      background: #f8fafc;
    }
    .route-hero-empty {
      padding: 11px 14px;
      display: flex;
      align-items: center;
      gap: 9px;
      background: linear-gradient(135deg, #eff6ff, #f0fdf4);
      color: #1e3a8a;
      font-size: 13px;
      font-weight: 600;
      line-height: 1.35;
    }
    .route-hero-empty .emoji { font-size: 20px; flex-shrink: 0; }
    .route-hero-card {
      padding: 13px 14px 12px;
      background: linear-gradient(180deg, #eff6ff 0%, #ffffff 100%);
    }
    .rh-top {
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 8px;
    }
    .rh-title-wrap { display: flex; gap: 9px; align-items: flex-start; min-width: 0; flex: 1; }
    .rh-title { font-size: 16px; font-weight: 800; color: var(--text); line-height: 1.2; word-break: break-word; }
    .rh-meta {
      margin-top: 4px; font-size: 12px; color: var(--text-muted);
      display: flex; flex-wrap: wrap; align-items: center; gap: 4px 6px;
    }
    .rh-kpis {
      margin-top: 10px;
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
    }
    .rh-kpi {
      background: #fff;
      border: 1.5px solid #bfdbfe;
      border-radius: 11px;
      padding: 8px 10px;
      text-align: center;
    }
    .rh-kpi.dist { border-color: #fecdd3; background: #fff1f2; }
    .rh-kpi .val { font-size: 23px; font-weight: 800; line-height: 1.1; color: var(--route-dark); }
    .rh-kpi.dist .val { color: var(--rose); }
    .rh-kpi .lbl { font-size: 10.5px; font-weight: 700; color: var(--text-muted); margin-top: 2px; text-transform: uppercase; letter-spacing: 0.02em; }

    .rh-road-box {
      margin-top: 9px;
      background: #ffffff;
      border: 2px solid #2563eb;
      border-radius: 12px;
      padding: 9px 11px;
      box-shadow: 0 2px 8px rgba(37, 99, 235, 0.10);
    }
    .rh-road-lbl {
      font-size: 10.5px;
      font-weight: 800;
      color: var(--route-dark);
      text-transform: uppercase;
      letter-spacing: 0.03em;
      margin-bottom: 3px;
    }
    .rh-road-main {
      font-size: 14px;
      font-weight: 800;
      color: var(--text);
      line-height: 1.35;
    }
    .rh-road-steps {
      margin: 6px 0 0;
      padding-left: 17px;
      font-size: 12px;
      color: var(--text-muted);
      line-height: 1.45;
    }
    .rh-road-steps li { margin-bottom: 1px; }
    .rh-warn {
      margin-top: 8px;
      padding: 6px 9px;
      border-radius: 8px;
      background: #fffbeb;
      border: 1px solid #fcd34d;
      color: #92400e;
      font-size: 11.5px;
      font-weight: 600;
      line-height: 1.35;
    }
    .rh-cta {
      margin-top: 10px;
      width: 100%;
    }
    .rh-sub-actions {
      margin-top: 7px;
      display: grid;
      grid-template-columns: 1fr 1fr 1fr;
      gap: 6px;
    }

    /* Controls */
    .controls {
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      gap: 8px;
      background: var(--surface);
      flex-shrink: 0;
    }
    .search-wrap { position: relative; display: flex; align-items: center; }
    .search-wrap input {
      width: 100%;
      padding: 10px 36px 10px 36px;
      border: 1.5px solid var(--border-strong);
      border-radius: 10px;
      font-size: 14.5px;
      outline: none;
      background: #f8fafc;
      transition: all 0.14s;
    }
    .search-wrap input:focus {
      background: #fff;
      border-color: var(--route);
      box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.14);
    }
    .search-icon { position: absolute; left: 11px; color: var(--text-light); font-size: 15px; pointer-events: none; }
    .search-clear {
      position: absolute; right: 6px; border: none; background: transparent;
      color: var(--text-light); cursor: pointer; font-size: 17px; padding: 6px 8px; display: none;
    }

    .chip-row { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
    .chip {
      border: 1.5px solid var(--border-strong);
      background: var(--surface);
      color: var(--text-muted);
      padding: 6px 11px;
      border-radius: 999px;
      font-size: 12.5px;
      font-weight: 700;
      cursor: pointer;
      transition: all 0.12s;
      white-space: nowrap;
      flex-shrink: 0;
      touch-action: manipulation;
      min-height: 34px;
      display: inline-flex;
      align-items: center;
    }
    .chip:hover { background: var(--surface-soft); }
    .chip.active { background: var(--text); color: #fff; border-color: var(--text); }
    .chip.chip-dad.active { background: var(--blk-dad); border-color: var(--blk-dad); color: #fff; }
    .chip.chip-kan.active { background: var(--blk-kan); border-color: var(--blk-kan); color: #fff; }
    .chip.chip-til.active { background: var(--blk-til); border-color: var(--blk-til); color: #fff; }
    .chip.chip-comp.active { background: var(--comp); border-color: var(--comp); color: #fff; }
    .chip.chip-ups.active { background: var(--ups); border-color: var(--ups); color: #fff; }
    .chip.chip-saved.active { background: var(--gold); border-color: var(--gold); color: #fff; }
    .chip.chip-km.active { background: var(--rose); border-color: var(--rose); color: #fff; }

    .sort-row { display: flex; align-items: center; gap: 6px; flex-wrap: nowrap; }
    .sort-row select {
      flex: 1; min-width: 0; padding: 7px 9px; border-radius: 9px;
      border: 1.5px solid var(--border-strong); font-size: 13px; font-weight: 600;
      background: var(--surface); color: var(--text); min-height: 36px;
    }

    .adv-filters {
      display: none;
      padding: 10px 11px;
      border-radius: 10px;
      background: #f8fafc;
      border: 1px solid var(--border);
      flex-direction: column;
      gap: 9px;
      font-size: 12.5px;
    }
    .adv-filters.open { display: flex; }
    .adv-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    .adv-field label {
      display: block; font-size: 10.5px; font-weight: 700; color: var(--text-light);
      margin-bottom: 3px; text-transform: uppercase;
    }
    .adv-field select {
      width: 100%; font-size: 13px; padding: 6px 8px;
      border-radius: 7px; border: 1px solid var(--border-strong); background: #fff; min-height: 36px;
    }
    .fac-checks { display: flex; flex-wrap: wrap; gap: 8px 12px; }
    .fac-checks label {
      display: inline-flex; align-items: center; gap: 5px; font-size: 12.5px;
      color: var(--text-muted); cursor: pointer; font-weight: 600;
    }
    .fac-checks input { width: 16px; height: 16px; accent-color: var(--route); }

    /* Direct List Summary + Export Bar */
    .list-export-bar {
      padding: 8px 12px;
      background: #f8fafc;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-shrink: 0;
    }
    .list-count-text { font-size: 12.5px; font-weight: 700; color: var(--text-muted); }
    .list-count-text b { color: var(--text); font-size: 14px; }

    /* School Cards */
    .school-list {
      padding: 10px 12px 32px;
      display: flex;
      flex-direction: column;
      gap: 9px;
      background: #f1f5f9;
      flex: 1;
    }
    .school-card {
      background: var(--surface);
      border: 1.5px solid var(--border);
      border-radius: var(--radius);
      padding: 12px 13px;
      cursor: pointer;
      transition: border-color 0.14s, box-shadow 0.14s;
      position: relative;
      box-shadow: var(--shadow-sm);
    }
    .school-card:hover { border-color: #93c5fd; box-shadow: var(--shadow-md); }
    .school-card.selected {
      border-color: var(--route);
      background: #f8fbff;
      box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.16);
    }
    .school-card.status-preferred { border-left: 5px solid var(--gold); }
    .school-card.status-avoid { opacity: 0.72; border-left: 5px solid var(--danger); }

    .card-top { display: flex; align-items: flex-start; gap: 10px; }
    .sl-badge {
      min-width: 34px; height: 34px; padding: 0 5px;
      border-radius: 9px; background: #0284c7; color: #fff; font-weight: 800; font-size: 13px;
      display: grid; place-items: center; flex-shrink: 0;
    }
    .sl-badge.COMP { background: var(--comp); }
    .sl-badge.UPS { background: var(--ups); }
    .card-head { flex: 1; min-width: 0; }
    .card-title-row { display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; }
    .card-title { font-size: 14.5px; font-weight: 800; color: var(--text); line-height: 1.25; word-break: break-word; }
    .card-dist { text-align: right; flex-shrink: 0; }
    .dist-main { font-size: 16px; font-weight: 800; color: var(--rose); line-height: 1.05; }
    .dist-sub { font-size: 11px; color: var(--text-light); font-weight: 700; margin-top: 2px; }
    .card-meta {
      margin-top: 4px; font-size: 11.5px; color: var(--text-muted);
      display: flex; flex-wrap: wrap; align-items: center; gap: 4px 6px;
    }
    .card-route-line {
      margin-top: 7px;
      padding: 6px 9px;
      border-radius: 8px;
      background: var(--route-soft);
      border: 1px solid #dbeafe;
      color: #1e3a8a;
      font-size: 12px;
      font-weight: 600;
      line-height: 1.3;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }

    .blk-tag {
      display: inline-block; padding: 2px 7px; border-radius: 6px;
      font-size: 10px; font-weight: 800; letter-spacing: 0.02em; text-transform: uppercase;
      background: #f3e8ff; color: #6b21a8;
    }
    .blk-tag.DADRAUL { background: var(--blk-dad-soft); color: var(--blk-dad); }
    .blk-tag.KANTH { background: var(--blk-kan-soft); color: var(--blk-kan); }
    .blk-tag.TILHAR { background: var(--blk-til-soft); color: var(--blk-til); }
    .cat-tag {
      display: inline-block; padding: 2px 7px; border-radius: 6px;
      font-size: 10.5px; font-weight: 700;
      background: #e0f2fe; color: #0369a1;
    }
    .cat-tag.COMP { background: var(--comp-soft); color: var(--comp); }
    .cat-tag.UPS { background: var(--ups-soft); color: var(--ups); }
    .warn-tag {
      display: inline-block; padding: 2px 7px; border-radius: 6px;
      font-size: 10.5px; font-weight: 700; background: #fef3c7; color: #92400e;
    }
    .web-tag {
      display: inline-block; padding: 2px 7px; border-radius: 6px;
      font-size: 10.5px; font-weight: 700; background: #e0f2fe; color: #0369a1;
      border: 1px solid #7dd3fc;
    }

    .card-metrics {
      margin-top: 7px;
      display: flex; flex-wrap: wrap; gap: 5px; align-items: center; font-size: 11.5px;
    }
    .metric-pill {
      padding: 2px 7px; border-radius: 6px; background: var(--surface-soft);
      border: 1px solid var(--border); color: var(--text-muted); font-weight: 700;
    }
    .ptr-good { background: #dcfce7; border-color: #86efac; color: #166534; }
    .ptr-ok { background: #fef3c7; border-color: #fde68a; color: #92400e; }
    .ptr-high { background: #fee2e2; border-color: #fca5a5; color: #991b1b; }

    .card-actions {
      margin-top: 9px; padding-top: 8px; border-top: 1px solid #f1f5f9;
      display: grid; grid-template-columns: 1fr 1.3fr; gap: 7px;
    }
    .save-btn {
      border: 1.5px solid var(--border-strong); background: #fff; border-radius: 9px;
      padding: 7px 10px; font-size: 12.5px; font-weight: 700; cursor: pointer;
      color: var(--text-muted); min-height: 38px; touch-action: manipulation;
    }
    .save-btn.saved { background: var(--gold-soft); border-color: #f59e0b; color: #92400e; }
    .route-btn {
      border: 1.5px solid var(--route); background: var(--route-soft); border-radius: 9px;
      padding: 7px 10px; font-size: 12.5px; font-weight: 800; cursor: pointer;
      color: var(--route-dark); min-height: 38px; touch-action: manipulation;
    }
    .route-btn:hover { background: #dbeafe; }

    .empty-state { text-align: center; padding: 36px 20px; color: var(--text-light); font-size: 14px; }

    /* Map Pane */
    .map-pane { position: relative; height: 100%; width: 100%; background: #e2e8f0; }
    #map { height: 100%; width: 100%; z-index: 1; }

    .map-floating-controls {
      position: absolute; top: 12px; left: 54px; z-index: 500;
      display: flex; flex-wrap: wrap; gap: 6px; align-items: center;
      pointer-events: none;
    }
    .map-floating-controls > * { pointer-events: auto; }
    .map-pill {
      background: rgba(255,255,255,0.96); backdrop-filter: blur(6px);
      border: 1.5px solid var(--border); border-radius: 9px;
      padding: 6px 10px; font-size: 12px; font-weight: 700;
      box-shadow: var(--shadow-sm); cursor: pointer; color: var(--text);
      display: inline-flex; align-items: center; gap: 4px; min-height: 34px;
    }
    .map-pill:hover { background: #fff; }
    .map-pill.active { background: var(--route); color: #fff; border-color: var(--route); }
    #btnToggleLegend { display: none; }

    /* Floating Map Route Card */
    .map-route-strip {
      display: none;
      position: absolute;
      bottom: 18px;
      right: 14px;
      z-index: 600;
      width: min(500px, calc(100% - 268px));
      background: rgba(255, 255, 255, 0.97);
      backdrop-filter: blur(8px);
      border: 2px solid var(--route);
      border-radius: 14px;
      padding: 10px 13px;
      box-shadow: var(--shadow-lg);
      gap: 10px;
      align-items: center;
      justify-content: space-between;
    }
    .map-route-strip.open { display: flex; }
    .mrs-info { min-width: 0; flex: 1; }
    .mrs-title { font-size: 13.5px; font-weight: 800; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .mrs-stats { font-size: 12.5px; font-weight: 700; color: var(--rose); margin-top: 2px; }
    .mrs-road { font-size: 11.5px; color: var(--text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-top: 1px; }

    .map-legend {
      position: absolute; bottom: 18px; left: 12px; z-index: 500;
      background: rgba(255,255,255,0.94); backdrop-filter: blur(6px);
      border: 1px solid var(--border); border-radius: 10px;
      padding: 8px 11px; font-size: 11px; color: var(--text-muted);
      box-shadow: var(--shadow-sm); display: flex; flex-direction: column; gap: 4px;
    }
    .leg-row { display: flex; align-items: center; gap: 6px; font-weight: 600; }
    .dot { width: 11px; height: 11px; border-radius: 50%; display: inline-block; flex-shrink: 0; }
    .dot-comp { background: var(--comp); }
    .dot-ups { background: var(--ups); }
    .dot-pref { background: var(--gold); border: 2px solid #fff; box-shadow: 0 0 0 1.5px var(--gold); }
    .dot-home { background: var(--rose); }
    .dot-approx { background: #f59e0b; border: 2px dashed #78350f; }
    .dot-web { background: #0284c7; border: 2px dashed #0369a1; }
    .line-swatch { width: 16px; height: 4px; border-radius: 2px; background: var(--route); display: inline-block; flex-shrink: 0; }

    /* Custom Leaflet Markers */
    .school-pin {
      display: grid; place-items: center; border-radius: 50%;
      color: #fff; font-weight: 800; font-size: 10px;
      border: 2.5px solid #fff; box-shadow: 0 2px 6px rgba(15,23,42,0.35);
      transition: transform 0.12s;
    }
    .school-pin.COMP { background: var(--comp); }
    .school-pin.UPS { background: var(--ups); }
    .school-pin.external { background: #0284c7; border: 2.5px dashed #ffffff; }
    .school-pin.BLK-DADRAUL { border-color: #99f6e4; }
    .school-pin.BLK-KANTH { border-color: #fde68a; }
    .school-pin.BLK-TILHAR { border-color: #ddd6fe; }
    .school-pin.status-preferred { border: 3px solid #fbbf24; box-shadow: 0 0 0 2px #92400e, 0 3px 8px rgba(15,23,42,0.4); }
    .school-pin.status-avoid { opacity: 0.42; }
    .school-pin.approx { border: 2.5px dashed #fef08a; }
    .school-pin.active-pin {
      transform: scale(1.35); z-index: 9999 !important;
      box-shadow: 0 0 0 4px rgba(37,99,235,0.35), 0 4px 12px rgba(15,23,42,0.45);
    }
    .home-pin {
      width: 38px; height: 38px; border-radius: 50%;
      background: var(--rose); color: #fff; border: 3px solid #fff;
      display: grid; place-items: center; font-size: 18px;
      box-shadow: 0 3px 12px rgba(190, 18, 60, 0.5);
    }

    /* Popup */
    .leaflet-popup-content-wrapper { border-radius: 12px; box-shadow: var(--shadow-lg); padding: 0; }
    .leaflet-popup-content { margin: 11px 13px; min-width: 245px; max-width: 295px; font-family: inherit; }
    .pop-title { font-size: 14px; font-weight: 800; color: var(--text); margin: 2px 0; line-height: 1.25; }
    .pop-sub { font-size: 11.5px; color: var(--text-light); margin-bottom: 6px; }
    .pop-route { background: var(--route-soft); border: 1px solid #bfdbfe; border-radius: 8px; padding: 6px 8px; font-size: 11.5px; color: #1e3a8a; font-weight: 600; margin: 6px 0; }
    .pop-stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 5px; margin: 7px 0; }
    .pop-stat { background: var(--surface-soft); border-radius: 7px; padding: 5px 4px; text-align: center; }
    .pop-stat b { display: block; font-size: 13px; color: var(--text); }
    .pop-stat span { font-size: 9.5px; color: var(--text-light); font-weight: 600; }
    .pop-links { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 8px; }

    /* Full Details Drawer */
    .drawer-backdrop {
      display: none; position: fixed; inset: 0;
      background: rgba(15, 23, 42, 0.44); z-index: 1040;
    }
    .drawer-backdrop.open { display: block; }
    .detail-drawer {
      position: fixed; top: calc(var(--header-h) + 12px); right: 12px; bottom: 12px;
      width: 400px; max-width: calc(100vw - 24px);
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 16px; box-shadow: var(--shadow-lg);
      z-index: 1050; display: none; flex-direction: column; overflow: hidden;
    }
    .detail-drawer.open { display: flex; }
    .drawer-handle {
      display: none; width: 42px; height: 4px; border-radius: 99px;
      background: #cbd5e1; margin: 8px auto 2px; flex-shrink: 0;
    }
    .drawer-head {
      padding: 13px 14px; border-bottom: 1px solid var(--border);
      display: flex; align-items: flex-start; justify-content: space-between; gap: 8px;
      background: #f8fafc; flex-shrink: 0;
    }
    .drawer-body {
      flex: 1; overflow-y: auto; padding: 13px 14px calc(22px + env(safe-area-inset-bottom));
      display: flex; flex-direction: column; gap: 12px;
      -webkit-overflow-scrolling: touch;
    }
    .info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 7px; }
    .info-cell { background: #f8fafc; border: 1px solid var(--border); border-radius: 9px; padding: 8px 9px; }
    .info-cell .k { font-size: 9.5px; font-weight: 700; color: var(--text-light); text-transform: uppercase; }
    .info-cell .v { font-size: 13px; font-weight: 800; color: var(--text); margin-top: 2px; }
    .precision-box {
      padding: 9px 10px; border-radius: 9px; font-size: 12px; line-height: 1.4;
      background: #f0fdf4; border: 1px solid #bbf7d0; color: #166534;
    }
    .precision-box.approx { background: #fffbeb; border-color: #fde68a; color: #92400e; }
    .udise-copy {
      display: inline-flex; align-items: center; gap: 4px;
      padding: 4px 8px; border-radius: 7px; border: 1.5px dashed var(--border-strong);
      background: #fff; font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 12px; font-weight: 700; color: var(--text); cursor: pointer;
    }
    .enrol-bars {
      display: grid; grid-template-columns: repeat(8, 1fr); gap: 4px;
      align-items: end; height: 70px; padding: 6px 8px;
      background: #f8fafc; border: 1px solid var(--border); border-radius: 9px;
    }
    .ebar { display: flex; flex-direction: column; align-items: center; gap: 2px; height: 100%; justify-content: flex-end; }
    .ebar .fill { width: 100%; border-radius: 4px 4px 0 0; min-height: 2px; }
    .ebar .cnt { font-size: 9.5px; font-weight: 700; color: var(--text-muted); }
    .ebar .cls { font-size: 9.5px; font-weight: 700; color: var(--text-light); }
    .fac-grid { display: flex; flex-wrap: wrap; gap: 5px; }
    .fac-badge {
      padding: 4px 8px; border-radius: 7px; font-size: 11.5px; font-weight: 600;
      border: 1px solid var(--border); background: #f8fafc; color: var(--text-muted);
    }
    .fac-badge.yes { background: #dcfce7; border-color: #86efac; color: #166534; }
    .fac-badge.no { background: #f1f5f9; border-color: #e2e8f0; color: #94a3b8; }
    .ext-links { display: grid; grid-template-columns: 1fr 1fr; gap: 7px; }
    .notes-area {
      width: 100%; min-height: 78px; padding: 9px 10px;
      border: 1.5px solid var(--border-strong); border-radius: 9px;
      font-size: 13.5px; resize: vertical;
    }
    .st-btn {
      border: 1.5px solid var(--border-strong); background: #fff; border-radius: 8px;
      padding: 6px 10px; font-size: 12px; font-weight: 700; cursor: pointer; color: var(--text-muted);
    }
    .st-btn.active-preferred { background: var(--gold-soft); border-color: #f59e0b; color: #92400e; }
    .st-btn.active-maybe { background: var(--sky-soft); border-color: #0ea5e9; color: #075985; }
    .st-btn.active-avoid { background: var(--danger-soft); border-color: #ef4444; color: #991b1b; }

    /* Modals */
    .modal-backdrop {
      position: fixed; inset: 0; background: rgba(15, 23, 42, 0.54);
      backdrop-filter: blur(2px); z-index: 1200;
      display: none; align-items: center; justify-content: center; padding: 14px;
    }
    .modal-backdrop.open { display: flex; }
    .modal {
      background: var(--surface); border-radius: 16px;
      width: 100%; max-width: 720px; max-height: 92vh; max-height: 92dvh;
      display: flex; flex-direction: column; overflow: hidden;
      box-shadow: var(--shadow-lg);
    }
    .modal.modal-wide { max-width: 960px; }
    .modal-head {
      padding: 13px 16px; border-bottom: 1px solid var(--border);
      display: flex; align-items: center; justify-content: space-between;
      background: #f8fafc; flex-shrink: 0;
    }
    .modal-head h3 { margin: 0; font-size: 16px; font-weight: 800; }
    .modal-body { padding: 14px 16px; overflow-y: auto; flex: 1; font-size: 13.5px; line-height: 1.5; }
    .modal-foot {
      padding: 11px 16px; border-top: 1px solid var(--border);
      display: flex; justify-content: space-between; gap: 7px; flex-wrap: wrap;
      background: #f8fafc; flex-shrink: 0;
    }

    .export-big-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 9px;
      margin: 12px 0;
    }
    .export-big-btn {
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 5px;
      padding: 14px 10px; border-radius: 13px; border: 2px solid var(--border-strong);
      background: #fff; cursor: pointer; text-align: center; transition: all 0.14s;
      font-weight: 800; font-size: 13.5px; color: var(--text); touch-action: manipulation;
    }
    .export-big-btn .ico { font-size: 26px; line-height: 1; }
    .export-big-btn small { font-size: 11px; font-weight: 600; color: var(--text-light); }
    .export-big-btn.wa { border-color: #10b981; background: #ecfdf5; color: #065f46; }
    .export-big-btn.csv { border-color: #2563eb; background: #eff6ff; color: #1e40af; }
    .export-big-btn.prt { border-color: #475569; background: #f8fafc; color: #0f172a; }
    .export-big-btn:hover { transform: translateY(-1px); box-shadow: var(--shadow-sm); }

    .compare-table { width: 100%; border-collapse: collapse; font-size: 12px; }
    .compare-table th, .compare-table td {
      padding: 7px 8px; border: 1px solid var(--border); text-align: left; vertical-align: top;
    }
    .compare-table th { background: #f8fafc; font-weight: 800; color: var(--text-muted); }

    .toast {
      position: fixed; bottom: 22px; left: 50%; transform: translateX(-50%) translateY(20px);
      background: #0f172a; color: #fff; padding: 10px 18px; border-radius: 999px;
      font-size: 13px; font-weight: 700; z-index: 2000; opacity: 0;
      pointer-events: none; transition: all 0.2s; box-shadow: var(--shadow-md);
      max-width: calc(100vw - 24px); text-align: center;
    }
    .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }

    /* Mobile Toggle Pill */
    .mobile-tabs {
      display: none; position: fixed;
      bottom: calc(10px + env(safe-area-inset-bottom));
      left: 50%; transform: translateX(-50%);
      z-index: 950; background: #0f172a; padding: 4px; border-radius: 999px;
      box-shadow: var(--shadow-lg); gap: 4px;
    }
    .mobile-tabs button {
      border: none; background: transparent; color: #cbd5e1;
      padding: 9px 18px; border-radius: 999px; font-size: 13.5px; font-weight: 700;
      cursor: pointer; touch-action: manipulation; white-space: nowrap;
    }
    .mobile-tabs button.active { background: #fff; color: #0f172a; }

    @media (max-width: 900px) {
      :root { --header-h: 54px; }
      .brand-sub, .desktop-only, .brand-title .full-title { display: none !important; }
      .brand-title .short-title { display: inline; }
      .topbar { padding: 0 9px; gap: 6px; }
      .brand { gap: 7px; }
      .brand-icon { width: 32px; height: 32px; font-size: 12px; border-radius: 9px; }
      .brand-title { font-size: 14px; }
      .topbar-actions { gap: 5px; }
      #btnTopExport, #btnOpenSaved, #btnOpenHelp { padding: 6px 9px; font-size: 12px; min-height: 36px; gap: 3px; }

      .app-shell { grid-template-columns: 1fr; }
      .app-shell.mobile-show-map .sidebar { display: none; }
      .app-shell.mobile-show-map .map-pane { display: block; }
      .app-shell:not(.mobile-show-map) .map-pane { display: none; }
      .app-shell:not(.mobile-show-map) .sidebar { display: flex; border-right: none; }

      .school-list { flex: none; padding: 9px 10px 92px; }
      .chip-row {
        flex-wrap: nowrap; overflow-x: auto; -webkit-overflow-scrolling: touch;
        scrollbar-width: none; padding-bottom: 2px;
      }
      .chip-row::-webkit-scrollbar { display: none; }
      .chip { min-height: 36px; padding: 6px 12px; font-size: 12.5px; }

      /* Prevent iOS zoom on focus */
      .search-wrap input, .sort-row select, .adv-field select, .notes-area {
        font-size: 16px !important;
      }
      .rh-sub-actions { grid-template-columns: 1fr 1fr 1fr; }
      .rh-sub-actions .btn { font-size: 11.5px; padding: 6px 5px; }

      .mobile-tabs { display: inline-flex; }
      .toast { bottom: calc(68px + env(safe-area-inset-bottom)); }

      .detail-drawer {
        top: auto; left: 0; right: 0; bottom: 0;
        width: 100%; max-width: 100vw; max-height: 86dvh;
        border-radius: 18px 18px 0 0; border-bottom: none;
      }
      .drawer-handle { display: block; }
      .adv-grid { grid-template-columns: 1fr; }
      .export-big-grid { grid-template-columns: 1fr; gap: 7px; }
      .export-big-btn { flex-direction: row; justify-content: flex-start; padding: 11px 14px; text-align: left; }
      .export-big-btn div { display: flex; flex-direction: column; }

      .map-floating-controls { left: 50px; top: 8px; right: 54px; gap: 4px; }
      .map-pill { padding: 5px 8px; font-size: 11px; min-height: 32px; }
      #btnToggleLegend { display: inline-flex; }
      .map-legend {
        display: none; bottom: calc(132px + env(safe-area-inset-bottom));
        left: 10px; font-size: 10.5px;
      }
      .map-legend.mobile-open { display: flex; }
      .map-route-strip {
        bottom: calc(64px + env(safe-area-inset-bottom));
        left: 8px;
        right: 8px;
        width: calc(100% - 16px);
        padding: 9px 11px;
        flex-direction: column;
        align-items: stretch;
        gap: 6px;
      }
      .modal-backdrop { padding: 8px; }
    }

    .print-sheet { display: none; }
    .route-gmaps-link { color: #1d4ed8; font-weight: 600; text-decoration: none; }
    .route-gmaps-link:hover { text-decoration: underline; }
    .card-route-line:hover { background: #dbeafe; text-decoration: underline; }
    @media print {
      @page { margin: 10mm; }
      html, body {
        height: auto !important;
        width: auto !important;
        overflow: visible !important;
        background: #fff !important;
      }
      body > *:not(#printSheet) { display: none !important; }
      #printSheet { display: block !important; color: #0f172a; font-family: inherit; }
      #printSheet h1 { margin: 0 0 4px; font-size: 15pt; color: #0f172a; }
      #printSheet .ps-meta { font-size: 9.5pt; color: #475569; margin-bottom: 10px; }
      #printSheet table { width: 100%; border-collapse: collapse; font-size: 9pt; }
      #printSheet thead { display: table-header-group; }
      #printSheet tr { page-break-inside: avoid; break-inside: avoid; }
      #printSheet th, #printSheet td {
        border: 1px solid #cbd5e1; padding: 5px 6px; text-align: left; vertical-align: top;
      }
      #printSheet th {
        background: #f1f5f9 !important;
        -webkit-print-color-adjust: exact;
        print-color-adjust: exact;
        font-weight: 800;
      }
      #printSheet a { color: #1d4ed8; text-decoration: underline; }
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand">
      <div class="brand-icon">SP</div>
      <div class="brand-text">
        <div class="brand-title">
          <span class="full-title">Shahjahanpur School Transfer Helper</span>
          <span class="short-title">Schools</span>
        </div>
        <div class="brand-sub">197 Schools · Dadraul (65) · Kanth (64) · Tilhar (68) · स्थानांतरण सहायक</div>
      </div>
    </div>

    <div class="topbar-actions">
      <span class="home-badge desktop-only" title="Default starting location for all routes">🏠 From: Charkhambha</span>
      <button class="btn btn-primary" id="btnTopExport">📤 <span class="desktop-only">Export</span> (<span id="topExpCount">197</span>)</button>
      <button class="btn btn-gold" id="btnOpenSaved">⭐ <span class="desktop-only">Saved</span> (<span id="savedCount">0</span>)</button>
      <button class="btn" id="btnOpenHelp" title="Help / मदद">❓<span class="desktop-only"> Help</span></button>
    </div>
  </header>

  <main class="app-shell" id="appShell">
    <!-- Left Sidebar -->
    <aside class="sidebar" id="sidebar">
      <!-- Active URL Filter Banner -->
      <div class="url-banner" id="urlBanner">
        <span id="urlBannerText">🔗 Showing schools from shared link</span>
        <button class="btn btn-xs btn-dark" id="btnShowAllFromUrl">Show All 197</button>
      </div>

      <!-- Prominent Main Road Route Card at TOP of Sidebar -->
      <section class="route-hero-panel" id="routeHeroPanel">
        <div class="route-hero-empty" id="routeHeroEmpty">
          <span class="emoji">🛣️</span>
          <span>Tap any school below to see the <b>main road route, km &amp; travel time from Charkhambha</b>.<br><span style="font-size:11.5px;color:#3b82f6;">किसी भी स्कूल पर टैप करें — चरखंभा से मुख्य रास्ता और दूरी दिखेगी।</span></span>
        </div>
        <div class="route-hero-card" id="routeHeroCard" style="display:none;"></div>
      </section>

      <!-- Simple Search & Filters -->
      <div class="controls">
        <div class="search-wrap">
          <span class="search-icon">🔍</span>
          <input type="text" id="searchInput" placeholder="Search school, village, road, UDISE…" />
          <button class="search-clear" id="searchClear" title="Clear search">✕</button>
        </div>

        <div class="chip-row" id="blockChips">
          <button class="chip active" data-blk="ALL">All (197)</button>
          <button class="chip chip-dad" data-blk="DADRAUL">Dadraul (65)</button>
          <button class="chip chip-kan" data-blk="KANTH">Kanth (64)</button>
          <button class="chip chip-til" data-blk="TILHAR">Tilhar (68)</button>
        </div>

        <div class="chip-row" id="quickChips">
          <button class="chip active" data-quick="ALL">All Types</button>
          <button class="chip chip-comp" data-cat="COMP">COMP 1–8</button>
          <button class="chip chip-ups" data-cat="UPS">UPS 6–8</button>
          <button class="chip chip-saved" data-saved="1">⭐ Saved</button>
          <button class="chip chip-km" data-maxkm="10">≤ 10 km</button>
          <button class="chip chip-km" data-maxkm="15">≤ 15 km</button>
          <button class="chip chip-km" data-maxkm="20">≤ 20 km</button>
        </div>

        <div class="sort-row">
          <select id="sortSelect" title="Sort schools">
            <option value="road_asc">Nearest Road (Charkhambha)</option>
            <option value="time_asc">Shortest Travel Time</option>
            <option value="sl_asc">Block &amp; Sheet Order</option>
            <option value="ptr_asc">Lightest Load (Best PTR)</option>
            <option value="saved_first">Saved Schools First</option>
            <option value="name_asc">School Name (A–Z)</option>
          </select>
          <button class="btn btn-sm" id="btnToggleFilters">More ▾</button>
          <button class="btn btn-sm btn-ghost" id="btnResetFilters" style="display:none;">Reset</button>
        </div>

        <div class="adv-filters" id="advFilters">
          <div class="adv-grid">
            <div class="adv-field">
              <label>Cluster / CRC</label>
              <select id="clusterSelect"><option value="ALL">All Clusters</option></select>
            </div>
            <div class="adv-field">
              <label>Max PTR (Load)</label>
              <select id="maxPtrSelect">
                <option value="0">Any PTR</option>
                <option value="25">≤ 25 (Light)</option>
                <option value="30">≤ 30 (Good)</option>
                <option value="40">≤ 40 (Moderate)</option>
              </select>
            </div>
          </div>
          <div class="fac-checks">
            <label><input type="checkbox" id="fltBoundary" /> Pucca Boundary</label>
            <label><input type="checkbox" id="fltGirlsToilet" /> Girls Toilet</label>
            <label><input type="checkbox" id="fltWater" /> Drinking Water</label>
            <label><input type="checkbox" id="fltLibrary" /> Library</label>
            <label><input type="checkbox" id="fltNotesOnly" /> With Notes</label>
          </div>
        </div>
      </div>

      <!-- Direct Export Bar for Whatever Is Currently on the List -->
      <div class="list-export-bar">
        <div class="list-count-text">Showing <b id="listCount">197</b> <span id="listCountWord">schools</span> <span id="listAvgKm" style="color:var(--rose);"></span></div>
        <div style="display:flex;gap:5px;align-items:center;">
          <button class="btn btn-xs" id="btnCopyFilterLink" title="Copy shareable link with current filters">🔗 Link</button>
          <button class="btn btn-xs btn-primary" id="btnListExport">📤 Export List</button>
        </div>
      </div>

      <!-- School Card List -->
      <div class="school-list" id="schoolList"></div>
    </aside>

    <!-- Map Pane -->
    <section class="map-pane" id="mapPane">
      <div id="map"></div>

      <div class="map-floating-controls">
        <button class="map-pill active" id="btnToggleRings">◎ Rings</button>
        <button class="map-pill" id="btnFitAll">⌖ Fit All</button>
        <button class="map-pill" id="btnToggleLegend">Legend</button>
      </div>

      <div class="map-route-strip" id="mapRouteStrip">
        <div class="mrs-info">
          <div class="mrs-title" id="mrsTitle"></div>
          <div class="mrs-stats" id="mrsStats"></div>
          <div class="mrs-road" id="mrsRoad"></div>
        </div>
        <a class="btn btn-gmaps btn-sm" id="mrsGmapsLink" href="#" target="_blank" rel="noopener">🧭 Google Maps</a>
      </div>

      <div class="map-legend" id="mapLegend">
        <div class="leg-row"><span class="line-swatch"></span> Main Road Route (Charkhambha)</div>
        <div class="leg-row"><span class="dot dot-home"></span> Home: Charkhambha, Shahjahanpur</div>
        <div class="leg-row"><span class="dot dot-comp"></span> COMP (Classes 1–8)</div>
        <div class="leg-row"><span class="dot dot-ups"></span> UPS (Classes 6–8)</div>
        <div class="leg-row"><span class="dot dot-pref"></span> Saved School</div>
        <div class="leg-row"><span class="dot dot-approx"></span> Approx. Pin (Verify Gate)</div>
        <div class="leg-row"><span class="dot dot-web"></span> Web-Found School (Approx)</div>
      </div>
    </section>
  </main>

  <!-- Mobile Bottom Tab Bar -->
  <div class="mobile-tabs">
    <button id="mobList" class="active">📋 List (<span id="mobListCount">197</span>)</button>
    <button id="mobMap">🗺 Map &amp; Route</button>
  </div>

  <!-- Full Details Drawer -->
  <div class="drawer-backdrop" id="drawerBackdrop"></div>
  <div class="detail-drawer" id="detailDrawer" role="dialog" aria-label="Full school details">
    <div class="drawer-handle"></div>
    <div class="drawer-head">
      <div id="drawerHeadContent" style="min-width:0;flex:1;"></div>
      <button class="btn btn-sm btn-ghost" id="btnCloseDrawer" title="Close">✕</button>
    </div>
    <div class="drawer-body" id="drawerBody"></div>
  </div>

  <!-- Direct Export Current List Modal -->
  <div class="modal-backdrop" id="exportModal">
    <div class="modal modal-wide">
      <div class="modal-head">
        <h3>📤 Export Current List (<span id="expModalCount">0</span> schools)</h3>
        <button class="btn btn-sm btn-ghost" data-close="exportModal">✕</button>
      </div>
      <div class="modal-body" id="exportModalBody"></div>
      <div class="modal-foot no-print">
        <button class="btn btn-sm" id="btnExpCopyLink">🔗 Copy Filtered Page Link</button>
        <button class="btn btn-sm" data-close="exportModal">Close</button>
      </div>
    </div>
  </div>

  <!-- Saved Schools Modal -->
  <div class="modal-backdrop" id="savedModal">
    <div class="modal modal-wide">
      <div class="modal-head">
        <h3>⭐ Saved Schools &amp; Notes</h3>
        <button class="btn btn-sm btn-ghost" data-close="savedModal">✕</button>
      </div>
      <div class="modal-body" id="savedModalBody"></div>
      <div class="modal-foot no-print">
        <div style="display:flex;gap:6px;flex-wrap:wrap;">
          <button class="btn btn-sm" id="btnBackupJson">⬇ Backup Notes</button>
          <label class="btn btn-sm" style="cursor:pointer;">
            ⬆ Restore Notes <input type="file" id="restoreJsonInput" accept="application/json" style="display:none;" />
          </label>
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;">
          <button class="btn btn-emerald btn-sm" id="btnSavedWa">💬 WhatsApp</button>
          <button class="btn btn-primary btn-sm" id="btnSavedCsv">📊 Download CSV</button>
          <button class="btn btn-sm" id="btnSavedPrint">🖨 Print</button>
          <button class="btn btn-sm" data-close="savedModal">Close</button>
        </div>
      </div>
    </div>
  </div>

  <!-- Simple Help Modal -->
  <div class="modal-backdrop" id="helpModal">
    <div class="modal">
      <div class="modal-head">
        <h3>❓ Simple Guide / आसान मदद</h3>
        <button class="btn btn-sm btn-ghost" data-close="helpModal">✕</button>
      </div>
      <div class="modal-body">
        <p style="margin-top:0;"><b>Home Starting Point:</b> Fixed at <b>Charkhambha, Shahjahanpur</b> so distances &amp; main road routes are always accurate and ready.</p>
        <ol style="padding-left:20px;line-height:1.7;">
          <li><b>Pick a Block:</b> Tap <b>Dadraul</b>, <b>Kanth</b>, or <b>Tilhar</b> (or search any village / school name).</li>
          <li><b>See Main Road Route:</b> Tap any school card — the <b>blue route box at the very top</b> immediately shows the <b>road distance (km), travel time, and main highway/road from Charkhambha</b>.</li>
          <li><b>Start Navigation:</b> Tap the big green <b>Open Live Navigation in Google Maps</b> button to open turn-by-turn voice directions on your phone.</li>
          <li><b>Save Favorites:</b> Tap <b>⭐ Save</b> on schools you like. They stay saved on your phone even after closing the browser.</li>
          <li><b>Export Any List:</b> Filter the list you want, then tap <b>📤 Export List</b> — choose <b>WhatsApp</b>, <b>Excel/CSV</b>, or <b>Print</b>. No checkboxes needed!</li>
        </ol>
        <div class="precision-box approx" style="margin-top:10px;">
          <b>Note on 4 Schools:</b> Printed sheets and UDISE+ differ for <b>DAD #42 Shabajnagar</b>, <b>TIL #16 Trilokpur</b>, <b>TIL #62 Khanpura</b>, and <b>TIL #63 Narsa Nagla</b>. We show an amber badge on them — please confirm during your visit.
        </div>
        <div class="precision-box" style="margin-top:8px;">
          <b>Pin Note:</b> 189/197 pins mark verified village centers. 4 pins (<code>DAD #23 Rampur</code>, <code>KAN #21 Duhia</code>, <code>KAN #64 Babauri</code>, <code>TIL #62 Khanpura</code>) are approximate — always tap <b>Exact Gate</b> before visiting.
        </div>
      </div>
      <div class="modal-foot" style="justify-content:flex-end;">
        <button class="btn btn-primary" data-close="helpModal">Got It / ठीक है</button>
      </div>
    </div>
  </div>

  <div class="toast" id="toast"></div>

  <script id="schools-data" type="application/json">__SCHOOLS_JSON__</script>
  <script id="routes-data" type="application/json">__ROUTES_JSON__</script>
  <div id="printSheet" class="print-sheet"></div>

  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
  <script>
  (() => {
    "use strict";

    // Preserve STORAGE_KEY and { home, reviews } schema for 100% backwards compatibility
    const STORAGE_KEY = "dadraul_schools_state_v1";
    const HOME = { lat: __HOME_LAT__, lon: __HOME_LON__, label: "__HOME_LABEL__" };
    const BLOCK_ORDER = { DADRAUL: 0, KANTH: 1, TILHAR: 2 };
    const BLOCK_SHORT = { DADRAUL: "DAD", KANTH: "KAN", TILHAR: "TIL" };

    const schools = JSON.parse(document.getElementById("schools-data").textContent);
    const routesMap = JSON.parse(document.getElementById("routes-data").textContent);
    let externalSchools = [];
    let allSchools = [...schools];
    let schoolById = new Map(schools.map(s => [s.udise_code, s]));
    const osrmFetching = new Set();

    function rebuildSchoolIndex() {
      allSchools = [...schools, ...externalSchools];
      schoolById = new Map(allSchools.map(s => [s.udise_code, s]));
    }

    // Load saved reviews (notes, shortlist status, priority) while keeping Home pinned to Charkhambha
    let state = { home: { ...HOME }, reviews: {} };
    try {
      const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "null");
      if (saved && typeof saved === "object" && saved.reviews && typeof saved.reviews === "object") {
        state.reviews = saved.reviews;
      }
    } catch (_) {}
    state.home = { ...HOME };

    function saveState() {
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify({ home: { ...HOME }, reviews: state.reviews })); } catch (_) {}
    }

    // Filter state
    const defaultFilters = () => ({
      q: "",
      blocks: [],       // empty = ALL blocks
      cat: "ALL",       // ALL | COMP | UPS
      onlySaved: false,
      maxKm: 0,         // road_dist_km max
      maxMin: 0,        // road_duration_min max
      cluster: "ALL",
      maxPtr: 0,
      boundary: false,
      girlsToilet: false,
      water: false,
      library: false,
      onlyNotes: false,
      udiseList: null,  // Set<string> when filtered by URL ?udise=...
      near: null,       // { lat, lon, radiusKm } when filtered by URL ?near=...&radius=...
      sort: "road_asc",
    });

    let filters = defaultFilters();
    let urlBannerActive = false;
    let urlBannerMsg = "";
    let unmatchedUrlTokens = [];
    let activeUdise = null;
    let ringsVisible = true;

    // Helpers
    function esc(s) {
      return String(s ?? "").replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
    }
    function haversineKm(lat1, lon1, lat2, lon2) {
      const R = 6371;
      const toRad = d => d * Math.PI / 180;
      const dp = toRad(lat2 - lat1), dl = toRad(lon2 - lon1);
      const a = Math.sin(dp / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dl / 2) ** 2;
      return 2 * R * Math.asin(Math.sqrt(a));
    }
    function getReview(u) { return state.reviews[u] || { status: "", priority: null, note: "" }; }
    function setReview(u, patch) {
      const cur = getReview(u);
      const next = { ...cur, ...patch };
      if (!next.status && !next.note && !next.priority) delete state.reviews[u];
      else state.reviews[u] = next;
      saveState();
      renderAll();
    }
    function isSaved(u) {
      const st = getReview(u).status;
      return st === "preferred" || st === "maybe";
    }
    function toast(msg) {
      const el = document.getElementById("toast");
      el.textContent = msg;
      el.classList.add("show");
      clearTimeout(toast._t);
      toast._t = setTimeout(() => el.classList.remove("show"), 2400);
    }
    function copyText(txt, msg = "Copied!") {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(txt).then(() => toast(msg)).catch(() => fallbackCopy(txt, msg));
      } else fallbackCopy(txt, msg);
    }
    function fallbackCopy(txt, msg) {
      const ta = document.createElement("textarea");
      ta.value = txt; document.body.appendChild(ta); ta.select();
      try { document.execCommand("copy"); toast(msg); } catch (_) { toast("Copy failed"); }
      document.body.removeChild(ta);
    }
    function hasPuccaBoundary(s) {
      return String(s.boundary_wall || "").toLowerCase().includes("pucca");
    }
    function ptrClass(ptr) {
      if (ptr == null) return "";
      if (ptr <= 30) return "ptr-good";
      if (ptr <= 42) return "ptr-ok";
      return "ptr-high";
    }
    function udiseCategoryMismatch(s) {
      const off = String(s.official_name || "").toUpperCase();
      if (s.category === "UPS" && (off.includes("COMP") || (s.classes_from === 1 && s.classes_to === 8))) return "COMP";
      if (s.category === "COMP" && off && !off.includes("COMP") && s.classes_from === 6 && s.classes_to === 8) return "UPS";
      return "";
    }
    function blockShort(blk) {
      return BLOCK_SHORT[blk] || String(blk || "EXT").slice(0, 3).toUpperCase();
    }
    function slLabel(s) {
      return s.is_external ? String(s.sl_no) : `#${s.sl_no}`;
    }
    function udiseDisplay(s) {
      return s.is_external ? (s.display_udise || "—") : s.udise_code;
    }
    function fmtKm(s) {
      return s._roadKm != null ? `${s._roadKm.toFixed(1)} km` : "Check Maps";
    }
    function fmtMin(s) {
      return s._mins != null ? `~${s._mins} min` : "Approx";
    }
    function gmapsDirUrl(s) {
      if (s.lat != null && s.lon != null) {
        return `https://www.google.com/maps/dir/?api=1&origin=${HOME.lat},${HOME.lon}&destination=${s.lat},${s.lon}&travelmode=driving`;
      }
      const dest = [s.school_name, s.village, s.block_name && s.block_name !== "OTHER" ? s.block_name : "", "Shahjahanpur, Uttar Pradesh"].filter(Boolean).join(", ");
      return `https://www.google.com/maps/dir/?api=1&origin=${HOME.lat},${HOME.lon}&destination=${encodeURIComponent(dest)}&travelmode=driving`;
    }
    function gmapsSearchSchoolUrl(s) {
      const blk = s.block || s.block_name || "";
      const parts = [s.official_name || s.school_name, s.village, blk && blk !== "OTHER" ? blk : "", "Shahjahanpur, Uttar Pradesh"].filter(Boolean);
      return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(parts.join(", "))}`;
    }
    function gmapsPinUrl(s) {
      if (s.lat != null && s.lon != null) {
        return `https://www.google.com/maps/search/?api=1&query=${s.lat},${s.lon}`;
      }
      return gmapsSearchSchoolUrl(s);
    }

    function cleanExtText(val) {
      const s = String(val || "").trim();
      return s && !s.includes(" ") ? s.replace(/_/g, " ").trim() : s;
    }

    function parseExternalEntry(raw, idx) {
      const trimmed = String(raw || "").trim();
      if (!trimmed) return null;
      const parts = trimmed.split("~");
      const name = cleanExtText(parts[0]);
      if (!name) return null;

      const udiseRaw = String(parts[1] || "").trim();
      if (/^\d{11}$/.test(udiseRaw)) {
        const hit = schools.find(s => s.udise_code === udiseRaw);
        if (hit) return { duplicateOf: hit.udise_code };
      }

      const blockRaw = cleanExtText(parts[2]).toUpperCase();
      const block = blockRaw || "OTHER";

      let cat = cleanExtText(parts[3]).toUpperCase();
      if (!cat) {
        const upName = name.toUpperCase();
        if (upName.includes("COMP")) cat = "COMP";
        else if (upName.startsWith("UPS")) cat = "UPS";
        else if (upName.startsWith("PS")) cat = "PS";
        else cat = "OTHER";
      }

      const village = cleanExtText(parts[4]);

      const kmMatch = String(parts[5] || "").match(/(\d+(?:\.\d+)?)/);
      let roadKm = kmMatch ? parseFloat(kmMatch[1]) : null;

      const minMatch = String(parts[6] || "").match(/(\d+(?:\.\d+)?)/);
      let roadMin = minMatch ? Math.round(parseFloat(minMatch[1])) : null;

      const route = cleanExtText(parts[7]) || "Check route on Google Maps";

      const loadRaw = String(parts[8] || "").trim();
      let totalStudents = null, totalTeachers = null, ptr = null;
      const loadMatch = loadRaw.match(/(\d+)\s*\/\s*(\d+)/);
      if (loadMatch) {
        totalStudents = parseInt(loadMatch[1], 10);
        totalTeachers = parseInt(loadMatch[2], 10);
        if (totalTeachers > 0) ptr = Math.round((totalStudents / totalTeachers) * 10) / 10;
      }
      const ptrMatch = loadRaw.match(/\((\d+(?:\.\d+)?)\)/);
      if (ptr == null && ptrMatch) ptr = parseFloat(ptrMatch[1]);

      const llRaw = String(parts[9] || "").trim();
      let lat = null, lon = null, coordPrecision = "web_no_pin", distAir = null;
      const llMatch = llRaw.match(/(-?\d+(?:\.\d+)?)\s*[,\s]\s*(-?\d+(?:\.\d+)?)/);
      if (llMatch) {
        const la = parseFloat(llMatch[1]);
        const lo = parseFloat(llMatch[2]);
        if (Number.isFinite(la) && Number.isFinite(lo) && la >= 27.30 && la <= 28.45 && lo >= 79.25 && lo <= 80.45) {
          lat = la;
          lon = lo;
          coordPrecision = "web_approx";
          distAir = haversineKm(HOME.lat, HOME.lon, lat, lon);
          if (roadKm == null) roadKm = Math.round(distAir * 1.25 * 10) / 10;
        }
      }
      if (roadKm != null && roadMin == null) {
        roadMin = Math.max(5, Math.round(roadKm * 2.2));
      }

      const synthId = `EXT_${idx + 1}`;
      return {
        udise_code: synthId,
        display_udise: /^\d{11}$/.test(udiseRaw) ? udiseRaw : (udiseRaw || "—"),
        sl_no: `W${idx + 1}`,
        block_name: block,
        block: block,
        school_name: name,
        official_name: name,
        category: cat,
        village: village,
        cluster: "",
        pincode: "",
        lat: lat,
        lon: lon,
        coord_precision: coordPrecision,
        coord_note: "Added from Gemini live web search (not in pre-verified 197 list). Please confirm exact school gate and road route on Google Maps.",
        dist_charkhambha_km: distAir,
        road_dist_km: roadKm,
        road_duration_min: roadMin,
        main_road_corridor: route,
        route_steps_short: [],
        total_students: totalStudents,
        total_teachers: totalTeachers,
        student_teacher_ratio: ptr,
        boundary_wall: "",
        girls_toilets: null,
        boys_toilets: null,
        cwsn_toilets: null,
        drinking_water: null,
        library: null,
        internet: null,
        classrooms: null,
        other_rooms: null,
        building_status: "",
        year_of_establishment: null,
        class_enrolment: {},
        stackschools_url: "",
        is_external: true,
        _rawAdd: trimmed,
      };
    }

    function enrich(s) {
      const rawRoad = s.road_dist_km != null
        ? Number(s.road_dist_km)
        : (s.dist_charkhambha_km != null ? Number(s.dist_charkhambha_km) * 1.25 : null);
      const _roadKm = rawRoad != null && Number.isFinite(rawRoad) ? rawRoad : null;
      const rawMin = s.road_duration_min != null
        ? Number(s.road_duration_min)
        : (_roadKm != null ? Math.max(5, Math.round(_roadKm * 2.2)) : null);
      const _mins = rawMin != null && Number.isFinite(rawMin) ? rawMin : null;
      return {
        ...s,
        _roadKm,
        _mins,
        _corridor: s.main_road_corridor || `Via local road to ${s.village || s.cluster || "school"}`,
        _steps: Array.isArray(s.route_steps_short) ? s.route_steps_short : [],
        _rev: getReview(s.udise_code),
      };
    }

    function resolveSchoolToken(tok) {
      const raw = tok.trim();
      if (!raw) return [];
      // 11-digit UDISE code
      if (/^\d{11}$/.test(raw)) {
        return schoolById.has(raw) ? [raw] : [];
      }
      // Shorthand like DAD-29, KAN#2, TIL 9, DADRAUL-14
      const m = raw.toUpperCase().match(/^(DAD|DADRAUL|KAN|KANTH|TIL|TILHAR)[\s\-_#]+(\d{1,2})$/);
      if (m) {
        const bmap = { DAD: "DADRAUL", DADRAUL: "DADRAUL", KAN: "KANTH", KANTH: "KANTH", TIL: "TILHAR", TILHAR: "TILHAR" };
        const blk = bmap[m[1]];
        const sl = parseInt(m[2], 10);
        const hit = allSchools.find(s => !s.is_external && s.block_name === blk && s.sl_no === sl);
        return hit ? [hit.udise_code] : [];
      }
      // Partial name match
      const lw = raw.toLowerCase();
      return allSchools.filter(s =>
        s.school_name.toLowerCase().includes(lw) ||
        (s.official_name || "").toLowerCase().includes(lw) ||
        (s.village || "").toLowerCase() === lw
      ).map(s => s.udise_code);
    }

    // Parse URL query parameters on startup (for Gemini snapshot links!)
    function parseUrlParams() {
      const p = new URLSearchParams(window.location.search);
      const getAny = (...keys) => {
        for (const k of keys) {
          for (const [pk, pv] of p.entries()) {
            if (pk.toLowerCase() === k.toLowerCase() && pv.trim() !== "") return pv.trim();
          }
        }
        return "";
      };

      let hasFilter = false;
      const parts = [];

      const udiseRaw = getAny("udise", "schools", "ids");
      if (udiseRaw) {
        const matched = new Set();
        unmatchedUrlTokens = [];
        udiseRaw.split(",").forEach(tok => {
          const clean = tok.trim();
          if (!clean) return;
          const hits = resolveSchoolToken(clean);
          if (hits.length) hits.forEach(id => matched.add(id));
          else unmatchedUrlTokens.push(clean);
        });
        filters.udiseList = matched;
        hasFilter = true;
        const unmatchedNote = unmatchedUrlTokens.length
          ? ` · ${unmatchedUrlTokens.length} not in 3-block list`
          : "";
        parts.push(`${matched.size} selected school${matched.size === 1 ? "" : "s"}${unmatchedNote}`);
      }

      const blkRaw = getAny("block", "b");
      if (blkRaw) {
        const bmap = { DAD: "DADRAUL", DADRAUL: "DADRAUL", KAN: "KANTH", KANTH: "KANTH", TIL: "TILHAR", TILHAR: "TILHAR" };
        const blks = blkRaw.toUpperCase().split(",").map(x => bmap[x.trim()]).filter(Boolean);
        if (blks.length) {
          filters.blocks = [...new Set(blks)];
          hasFilter = true;
          parts.push(filters.blocks.map(b => b[0] + b.slice(1).toLowerCase()).join(", "));
        }
      }

      const catRaw = getAny("cat", "category").toUpperCase();
      if (catRaw === "COMP" || catRaw === "UPS") {
        filters.cat = catRaw;
        hasFilter = true;
        parts.push(catRaw);
      }

      const kmRaw = parseFloat(getAny("maxkm", "km", "dist", "maxdist"));
      if (!Number.isNaN(kmRaw) && kmRaw > 0) {
        filters.maxKm = kmRaw;
        hasFilter = true;
        parts.push(`≤ ${kmRaw} km`);
      }

      const minRaw = parseFloat(getAny("maxmin", "time"));
      if (!Number.isNaN(minRaw) && minRaw > 0) {
        filters.maxMin = minRaw;
        hasFilter = true;
        parts.push(`≤ ${minRaw} min`);
      }

      const crcRaw = getAny("crc", "cluster");
      if (crcRaw) {
        filters.cluster = crcRaw;
        hasFilter = true;
        parts.push(`CRC: ${crcRaw}`);
      }

      const qRaw = getAny("q", "search", "village", "loc", "location");
      if (qRaw) {
        filters.q = qRaw;
        hasFilter = true;
        parts.push(`"${qRaw}"`);
      }

      const nearRaw = getAny("near");
      if (nearRaw) {
        const [la, lo] = nearRaw.split(/[,\s]+/).map(Number);
        const rad = parseFloat(getAny("radius")) || 10;
        if (!Number.isNaN(la) && !Number.isNaN(lo)) {
          filters.near = { lat: la, lon: lo, radiusKm: rad };
          hasFilter = true;
          parts.push(`within ${rad} km of pin`);
        }
      }

      const ptrRaw = parseFloat(getAny("maxptr"));
      if (!Number.isNaN(ptrRaw) && ptrRaw > 0) {
        filters.maxPtr = ptrRaw;
        hasFilter = true;
        parts.push(`PTR ≤ ${ptrRaw}`);
      }

      const savedRaw = getAny("saved").toLowerCase();
      if (savedRaw === "1" || savedRaw === "true" || savedRaw === "yes") {
        filters.onlySaved = true;
        hasFilter = true;
        parts.push("Saved");
      }

      const sortRaw = getAny("sort").toLowerCase();
      const sortMap = {
        road: "road_asc", road_asc: "road_asc", dist: "road_asc", dist_asc: "road_asc",
        time: "time_asc", time_asc: "time_asc",
        sl: "sl_asc", sl_asc: "sl_asc",
        name: "name_asc", name_asc: "name_asc",
        ptr: "ptr_asc", ptr_asc: "ptr_asc",
        saved: "saved_first", saved_first: "saved_first",
      };
      if (sortMap[sortRaw]) filters.sort = sortMap[sortRaw];

      const selRaw = getAny("select", "focus", "school");
      if (selRaw) {
        const hits = resolveSchoolToken(selRaw);
        if (hits.length) activeUdise = hits[0];
      }

      // Parse external Gemini web-found schools (?add=... or ?extra=..., repeatable or ';'-separated)
      const rawAddEntries = [];
      for (const [pk, pv] of p.entries()) {
        const lk = pk.toLowerCase();
        if ((lk === "add" || lk === "extra") && pv.trim() !== "") {
          pv.split(";").forEach(chunk => {
            if (chunk.trim()) rawAddEntries.push(chunk.trim());
          });
        }
      }
      externalSchools = [];
      const duplicateVerifiedIds = [];
      rawAddEntries.forEach(rawEntry => {
        const parsed = parseExternalEntry(rawEntry, externalSchools.length);
        if (!parsed) return;
        if (parsed.duplicateOf) {
          duplicateVerifiedIds.push(parsed.duplicateOf);
        } else {
          externalSchools.push(parsed);
        }
      });
      if (externalSchools.length || duplicateVerifiedIds.length) {
        rebuildSchoolIndex();
        const hasOtherFilter = Boolean(
          filters.blocks.length || filters.cat !== "ALL" || filters.q.trim() ||
          filters.cluster !== "ALL" || filters.near || filters.maxKm > 0 ||
          filters.maxMin > 0 || filters.maxPtr > 0 || filters.onlySaved
        );
        if (filters.udiseList) {
          duplicateVerifiedIds.forEach(id => filters.udiseList.add(id));
          externalSchools.forEach(s => filters.udiseList.add(s.udise_code));
        } else if (!hasOtherFilter) {
          filters.udiseList = new Set([
            ...duplicateVerifiedIds,
            ...externalSchools.map(s => s.udise_code),
          ]);
        }
        hasFilter = true;
        if (externalSchools.length) {
          parts.push(`+${externalSchools.length} web-found`);
        }
      }

      if (hasFilter) {
        urlBannerActive = true;
        urlBannerMsg = `🔗 Shared link filter: ${parts.join(" · ")}`;
      }
    }

    function getFilteredSorted() {
      const q = filters.q.trim().toLowerCase();
      const list = allSchools.map(enrich).filter(s => {
        if (filters.udiseList && !filters.udiseList.has(s.udise_code)) return false;
        if (filters.blocks.length && !filters.blocks.includes(s.block_name)) return false;
        if (filters.cat !== "ALL" && s.category !== filters.cat) return false;
        if (filters.onlySaved && !isSaved(s.udise_code)) return false;
        if (filters.maxKm > 0 && (s._roadKm == null || s._roadKm > filters.maxKm)) return false;
        if (filters.maxMin > 0 && (s._mins == null || s._mins > filters.maxMin)) return false;
        if (filters.cluster !== "ALL") {
          const cf = filters.cluster.toLowerCase();
          const ck = `${s.block_name}:${s.cluster}`.toLowerCase();
          if (ck !== cf && !(s.cluster || "").toLowerCase().includes(cf)) return false;
        }
        if (filters.near) {
          if (s.lat == null || s.lon == null) return false;
          const dk = haversineKm(filters.near.lat, filters.near.lon, s.lat, s.lon);
          if (dk > filters.near.radiusKm) return false;
        }
        if (filters.maxPtr > 0 && (s.student_teacher_ratio == null || s.student_teacher_ratio > filters.maxPtr)) return false;
        if (filters.boundary && !hasPuccaBoundary(s)) return false;
        if (filters.girlsToilet && !((s.girls_toilets || 0) > 0)) return false;
        if (filters.water && !s.drinking_water) return false;
        if (filters.library && !s.library) return false;
        if (filters.onlyNotes && !(s._rev.note || "").trim()) return false;
        if (q) {
          const hay = [
            slLabel(s), String(s.sl_no), s.block_name, blockShort(s.block_name),
            s.school_name, s.official_name, s.village, s.cluster, udiseDisplay(s),
            s.pincode, s._corridor, s._rev.note || "",
          ].join(" ").toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });

      const sorters = {
        road_asc: (a, b) => (a._roadKm ?? 99999) - (b._roadKm ?? 99999) || (a._mins ?? 99999) - (b._mins ?? 99999),
        time_asc: (a, b) => (a._mins ?? 99999) - (b._mins ?? 99999) || (a._roadKm ?? 99999) - (b._roadKm ?? 99999),
        sl_asc: (a, b) => (BLOCK_ORDER[a.block_name] ?? 9) - (BLOCK_ORDER[b.block_name] ?? 9) || String(a.sl_no).localeCompare(String(b.sl_no), undefined, { numeric: true }),
        ptr_asc: (a, b) => (a.student_teacher_ratio ?? 9999) - (b.student_teacher_ratio ?? 9999),
        saved_first: (a, b) => {
          const ra = a._rev.status === "preferred" ? 0 : a._rev.status === "maybe" ? 1 : a._rev.status === "avoid" ? 3 : 2;
          const rb = b._rev.status === "preferred" ? 0 : b._rev.status === "maybe" ? 1 : b._rev.status === "avoid" ? 3 : 2;
          return ra - rb || (a._rev.priority || 999) - (b._rev.priority || 999) || (a._roadKm ?? 99999) - (b._roadKm ?? 99999);
        },
        name_asc: (a, b) => a.school_name.localeCompare(b.school_name),
      };
      list.sort(sorters[filters.sort] || sorters.road_asc);
      return list;
    }

    function activeFilterSummary() {
      const parts = [];
      if (filters.udiseList) parts.push(`${filters.udiseList.size} from link`);
      if (externalSchools.length) parts.push(`${externalSchools.length} web-found`);
      if (filters.blocks.length) parts.push(filters.blocks.map(b => b[0] + b.slice(1).toLowerCase()).join(", "));
      if (filters.cat !== "ALL") parts.push(filters.cat);
      if (filters.onlySaved) parts.push("Saved");
      if (filters.maxKm > 0) parts.push(`≤ ${filters.maxKm} km`);
      if (filters.maxMin > 0) parts.push(`≤ ${filters.maxMin} min`);
      if (filters.cluster !== "ALL") parts.push(`CRC ${filters.cluster.split(":").pop()}`);
      if (filters.maxPtr > 0) parts.push(`PTR ≤ ${filters.maxPtr}`);
      if (filters.q.trim()) parts.push(`"${filters.q.trim()}"`);
      if (filters.boundary) parts.push("Pucca Wall");
      if (filters.girlsToilet) parts.push("Girls Toilet");
      if (filters.water) parts.push("Water");
      if (filters.library) parts.push("Library");
      if (filters.onlyNotes) parts.push("With Notes");
      if (filters.near) parts.push(`Near ${filters.near.lat.toFixed(3)},${filters.near.lon.toFixed(3)} (${filters.near.radiusKm}km)`);
      return parts.length ? parts.join(" · ") : "All 197 Schools";
    }

    function buildShareableUrl() {
      const url = new URL(window.location.href.split("?")[0]);
      const p = url.searchParams;
      if (filters.udiseList && filters.udiseList.size > 0) {
        const verifiedIds = [...filters.udiseList].filter(id => !id.startsWith("EXT_"));
        if (verifiedIds.length > 0) p.set("udise", verifiedIds.join(","));
      }
      externalSchools
        .filter(s => !filters.udiseList || filters.udiseList.has(s.udise_code))
        .forEach(s => p.append("add", s._rawAdd));
      if (filters.blocks.length) p.set("block", filters.blocks.join(","));
      if (filters.cat !== "ALL") p.set("cat", filters.cat);
      if (filters.maxKm > 0) p.set("maxkm", String(filters.maxKm));
      if (filters.maxMin > 0) p.set("maxmin", String(filters.maxMin));
      if (filters.cluster !== "ALL") p.set("crc", filters.cluster.split(":").pop());
      if (filters.maxPtr > 0) p.set("maxptr", String(filters.maxPtr));
      if (filters.onlySaved) p.set("saved", "1");
      if (filters.q.trim()) p.set("q", filters.q.trim());
      if (filters.near) {
        p.set("near", `${filters.near.lat.toFixed(4)},${filters.near.lon.toFixed(4)}`);
        p.set("radius", String(filters.near.radiusKm));
      }
      if (filters.sort !== "road_asc") p.set("sort", filters.sort);
      if (activeUdise && !activeUdise.startsWith("EXT_")) p.set("select", activeUdise);
      const qs = p.toString();
      return qs ? `${url.origin}${url.pathname}?${qs}` : `${url.origin}${url.pathname}`;
    }

    // Leaflet Map
    const map = L.map("map", { zoomControl: true }).setView([27.855, 79.785], 10);
    const osmLayer = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap", maxZoom: 19,
    });
    const esriSat = L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", {
      attribution: "Imagery &copy; Esri", maxZoom: 19,
    });
    const esriRoads = L.tileLayer("https://services.arcgisonline.com/ArcGIS/rest/services/Reference/World_Transportation/MapServer/tile/{z}/{y}/{x}", {
      maxZoom: 19, opacity: 0.85,
    });
    const esriLabels = L.tileLayer("https://services.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}", {
      maxZoom: 19, opacity: 0.9,
    });
    const satWithLabels = L.layerGroup([esriSat, esriRoads, esriLabels]);

    osmLayer.addTo(map);
    L.control.layers({ "Streets": osmLayer, "Satellite + Roads": satWithLabels }, null, { position: "topright" }).addTo(map);

    const ringsLayer = L.layerGroup().addTo(map);
    const routeLayer = L.layerGroup().addTo(map);
    const markersLayer = L.layerGroup().addTo(map);
    const markerMap = new Map();

    // Fixed Home pin at Charkhambha, Shahjahanpur
    const homeMarker = L.marker([HOME.lat, HOME.lon], {
      icon: L.divIcon({
        className: "",
        html: `<div class="home-pin" title="${esc(HOME.label)}">🏠</div>`,
        iconSize: [38, 38], iconAnchor: [19, 19],
      }),
      zIndexOffset: 2200,
    }).bindPopup(`<b>🏠 ${esc(HOME.label)}</b><br><small>Default Home Starting Point<br>${HOME.lat.toFixed(4)}, ${HOME.lon.toFixed(4)}</small>`).addTo(map);

    function drawRings() {
      ringsLayer.clearLayers();
      if (!ringsVisible) return;
      [5000, 10000, 15000, 25000].forEach((m, idx) => {
        L.circle([HOME.lat, HOME.lon], {
          radius: m,
          color: idx === 0 ? "#be123c" : idx === 1 ? "#e11d48" : idx === 2 ? "#fb7185" : "#fda4af",
          weight: 1.4, dashArray: "6 6", fillOpacity: idx === 0 ? 0.03 : 0.012, interactive: false,
        }).addTo(ringsLayer);
        L.marker([HOME.lat + m / 111320, HOME.lon], {
          interactive: false,
          icon: L.divIcon({
            className: "",
            html: `<div style="background:rgba(255,255,255,0.92);border:1px solid #fecdd3;color:#9f1239;font-size:10px;font-weight:800;padding:1px 5px;border-radius:99px;white-space:nowrap;">${m/1000} km</div>`,
            iconAnchor: [18, 8],
          }),
        }).addTo(ringsLayer);
      });
    }

    function drawActiveRoute(s) {
      routeLayer.clearLayers();
      const strip = document.getElementById("mapRouteStrip");
      if (!s) {
        strip.classList.remove("open");
        return;
      }
      const hasPin = s.lat != null && s.lon != null;
      if (hasPin) {
        const cached = routesMap[s.udise_code];
        const coords = cached || [[HOME.lat, HOME.lon], [s.lat, s.lon]];
        const isDashed = !cached && s.is_external;
        // White casing underneath for crisp contrast on satellite/streets
        L.polyline(coords, { color: "#ffffff", weight: 9, opacity: 0.92, lineCap: "round", lineJoin: "round", interactive: false }).addTo(routeLayer);
        L.polyline(coords, {
          color: "#2563eb",
          weight: 5,
          opacity: 0.95,
          lineCap: "round",
          lineJoin: "round",
          dashArray: isDashed ? "7 7" : null,
        }).addTo(routeLayer);

        if (isDashed && !osrmFetching.has(s.udise_code)) {
          osrmFetching.add(s.udise_code);
          const osrmUrl = `https://router.project-osrm.org/route/v1/driving/${HOME.lon},${HOME.lat};${s.lon},${s.lat}?overview=full&geometries=geojson`;
          fetch(osrmUrl)
            .then(r => (r.ok ? r.json() : null))
            .then(data => {
              const rt = data && data.routes && data.routes[0];
              const g = rt && rt.geometry && rt.geometry.coordinates;
              if (!Array.isArray(g) || !g.length) return;
              routesMap[s.udise_code] = g.map(([lo, la]) => [la, lo]);
              const orig = schoolById.get(s.udise_code);
              if (orig) {
                if (orig.road_dist_km == null && rt.distance) {
                  orig.road_dist_km = Math.round((rt.distance / 1000) * 10) / 10;
                }
                if (orig.road_duration_min == null && rt.duration) {
                  orig.road_duration_min = Math.max(5, Math.round(rt.duration / 60));
                }
              }
              if (activeUdise === s.udise_code) {
                renderRouteHero();
                renderCards(getFilteredSorted());
              }
            })
            .catch(() => {});
        }
      }

      document.getElementById("mrsTitle").textContent = `${blockShort(s.block_name)} ${slLabel(s)} ${s.school_name}`;
      document.getElementById("mrsStats").textContent = `${fmtKm(s)} road · ${fmtMin(s)} from Charkhambha${s.is_external ? " (Approx)" : ""}`;
      document.getElementById("mrsRoad").textContent = `🛣 ${s._corridor}`;
      document.getElementById("mrsGmapsLink").href = gmapsDirUrl(s);
      strip.classList.add("open");
    }

    function safeFitBounds(pts, pad = [42, 42]) {
      const pane = document.getElementById("mapPane");
      if (!pane || pane.offsetParent === null || pane.clientWidth === 0 || pane.clientHeight === 0) return;
      const valid = (pts || []).filter(p => Array.isArray(p) && p[0] != null && p[1] != null && Number.isFinite(p[0]) && Number.isFinite(p[1]));
      if (!valid.length) return;
      map.invalidateSize(false);
      if (valid.length === 1) {
        map.setView(valid[0], 13, { animate: false });
      } else {
        map.fitBounds(valid, { padding: pad, maxZoom: 14 });
      }
    }

    function renderRouteHero() {
      const empty = document.getElementById("routeHeroEmpty");
      const card = document.getElementById("routeHeroCard");
      const raw = activeUdise ? schoolById.get(activeUdise) : null;
      if (!raw) {
        empty.style.display = "flex";
        card.style.display = "none";
        drawActiveRoute(null);
        return;
      }
      const s = enrich(raw);
      const saved = isSaved(s.udise_code);
      const mismatch = udiseCategoryMismatch(s);
      const isApprox = s.coord_precision === "cluster_approx";
      const hasPin = s.lat != null && s.lon != null;

      const stepsHtml = s._steps.length
        ? `<ul class="rh-road-steps">${s._steps.map(st => `<li>${esc(st)}</li>`).join("")}</ul>`
        : "";

      const warns = [];
      if (s.is_external) warns.push(`🌐 Web-found school (not in pre-verified 197 list) — please confirm exact gate & route on Google Maps`);
      if (mismatch) warns.push(`⚠ Sheet lists ${s.category}; UDISE+ lists ${s.official_name}`);
      if (isApprox) warns.push(`⚠ Approximate village pin — tap Exact Gate inside Details before visiting`);

      const catLabel = s.category === "COMP" ? "COMP 1–8" : s.category === "UPS" ? "UPS 6–8" : s.category;
      const seeMapBtn = hasPin
        ? `<button class="btn btn-sm btn-primary" id="rhSeeMap">🗺 See Route</button>`
        : `<a class="btn btn-sm btn-primary" href="${gmapsSearchSchoolUrl(s)}" target="_blank" rel="noopener">🔍 Find Pin</a>`;

      card.innerHTML = `
        <div class="rh-top">
          <div class="rh-title-wrap">
            <div class="sl-badge ${esc(s.category)}">${esc(s.sl_no)}</div>
            <div style="min-width:0;">
              <div class="rh-title">${esc(s.school_name)}</div>
              <div class="rh-meta">
                <span class="blk-tag ${esc(s.block_name)}">${esc(s.block_name)}</span>
                <span class="cat-tag ${esc(s.category)}">${esc(catLabel)}</span>
                ${s.is_external ? `<span class="web-tag">🌐 Web · Approx</span>` : ""}
                <span>${esc(s.village || "—")}${s.cluster ? ` · ${esc(s.cluster)} CRC` : ""}</span>
              </div>
            </div>
          </div>
          <button class="btn btn-sm btn-ghost" id="rhCloseBtn" title="Close route card">✕</button>
        </div>

        <div class="rh-kpis">
          <div class="rh-kpi dist">
            <div class="val">${esc(fmtKm(s))}</div>
            <div class="lbl">Road from Charkhambha</div>
          </div>
          <div class="rh-kpi">
            <div class="val">${esc(fmtMin(s))}</div>
            <div class="lbl">Estimated Travel Time</div>
          </div>
        </div>

        <div class="rh-road-box">
          <div class="rh-road-lbl">🛣 Main Road Route from Charkhambha</div>
          <div class="rh-road-main">${esc(s._corridor)}</div>
          ${stepsHtml}
        </div>

        ${warns.length ? `<div class="rh-warn">${warns.map(esc).join("<br>")}</div>` : ""}

        <a class="btn btn-gmaps btn-lg rh-cta" href="${gmapsDirUrl(s)}" target="_blank" rel="noopener">
          🧭 Open Live Navigation in Google Maps
        </a>

        <div class="rh-sub-actions">
          ${seeMapBtn}
          <button class="btn btn-sm ${saved ? "btn-gold" : ""}" id="rhSaveBtn">${saved ? "⭐ Saved" : "☆ Save"}</button>
          <button class="btn btn-sm" id="rhMoreBtn">📄 Details</button>
        </div>
      `;

      empty.style.display = "none";
      card.style.display = "block";
      drawActiveRoute(s);

      document.getElementById("rhCloseBtn").onclick = () => {
        activeUdise = null;
        renderRouteHero();
        highlightCards();
        renderMarkers(getFilteredSorted());
      };
      if (hasPin) {
        document.getElementById("rhSeeMap").onclick = () => focusRouteOnMap(s);
      }
      document.getElementById("rhSaveBtn").onclick = () => {
        setReview(s.udise_code, { status: isSaved(s.udise_code) ? "" : "preferred" });
      };
      document.getElementById("rhMoreBtn").onclick = () => openDrawer(s.udise_code);
    }

    function focusRouteOnMap(s) {
      if (s.lat == null || s.lon == null) {
        toast("No map pin yet — tap Open Live Navigation in Google Maps");
        return;
      }
      const coords = routesMap[s.udise_code] || [[HOME.lat, HOME.lon], [s.lat, s.lon]];
      if (window.innerWidth <= 900) {
        setMobileTab("map");
        setTimeout(() => {
          map.invalidateSize(false);
          map.fitBounds(coords, { padding: [46, 46], maxZoom: 14 });
        }, 200);
      } else {
        safeFitBounds(coords, [60, 60]);
      }
    }

    function selectSchool(udise, scrollTop = false) {
      activeUdise = udise;
      const raw = schoolById.get(udise);
      if (!raw) return;
      const s = enrich(raw);
      renderRouteHero();
      highlightCards();
      renderMarkers(getFilteredSorted());
      if (window.innerWidth > 900 && s.lat != null && s.lon != null) {
        const coords = routesMap[s.udise_code] || [[HOME.lat, HOME.lon], [s.lat, s.lon]];
        safeFitBounds(coords, [56, 56]);
      }
      if (scrollTop) {
        document.getElementById("sidebar").scrollTo({ top: 0, behavior: "smooth" });
      }
    }

    function highlightCards() {
      document.querySelectorAll(".school-card").forEach(el => {
        el.classList.toggle("selected", el.dataset.udise === activeUdise);
      });
    }

    function makePopupHtml(s) {
      const ptrCls = ptrClass(s.student_teacher_ratio);
      const catLabel = s.category === "COMP" ? "COMP 1–8" : s.category === "UPS" ? "UPS 6–8" : s.category;
      return `
        <div>
          <div style="display:flex;gap:4px;align-items:center;flex-wrap:wrap;">
            <span class="blk-tag ${esc(s.block_name)}">${esc(s.block_name)}</span>
            ${s.is_external ? `<span class="web-tag">🌐 Web · Approx</span>` : ""}
          </div>
          <div class="pop-title">${esc(slLabel(s))} ${esc(s.school_name)}</div>
          <div class="pop-sub">
            <span class="cat-tag ${esc(s.category)}">${esc(catLabel)}</span>
            · ${esc(s.village || "—")}${s.cluster ? ` (${esc(s.cluster)} CRC)` : ""}
          </div>
          <div class="pop-route">
            <b style="color:var(--rose);">${esc(fmtKm(s))} road · ${esc(fmtMin(s))}</b><br>
            🛣 ${esc(s._corridor)}
          </div>
          <div class="pop-stats">
            <div class="pop-stat"><b>${s.total_students ?? "—"}</b><span>Students</span></div>
            <div class="pop-stat"><b>${s.total_teachers ?? "—"}</b><span>Teachers</span></div>
            <div class="pop-stat ${ptrCls}"><b>${s.student_teacher_ratio ?? "—"}</b><span>PTR</span></div>
          </div>
          <div class="pop-links">
            <a class="btn btn-gmaps btn-xs" style="color:#fff;" href="${gmapsDirUrl(s)}" target="_blank" rel="noopener">🧭 Google Maps</a>
            <button class="btn btn-xs" onclick="window.__openDrawer('${s.udise_code}')">📄 Details</button>
          </div>
        </div>
      `;
    }

    function renderMarkers(list) {
      markersLayer.clearLayers();
      markerMap.clear();
      const pinned = list.filter(s => s.lat != null && s.lon != null);
      const groups = new Map();
      pinned.forEach(s => {
        const k = `${s.lat.toFixed(4)},${s.lon.toFixed(4)}`;
        if (!groups.has(k)) groups.set(k, []);
        groups.get(k).push(s);
      });
      pinned.forEach(s => {
        const k = `${s.lat.toFixed(4)},${s.lon.toFixed(4)}`;
        const grp = groups.get(k);
        let dispLat = s.lat, dispLon = s.lon;
        if (grp && grp.length > 1) {
          const idx = grp.indexOf(s);
          const ang = (2 * Math.PI * idx) / grp.length + Math.PI / 6;
          dispLat = s.lat + 0.00055 * Math.sin(ang);
          dispLon = s.lon + 0.00062 * Math.cos(ang);
        }
        const st = s._rev.status || "";
        const isAct = activeUdise === s.udise_code;
        const isApprox = s.coord_precision === "cluster_approx";
        const size = isAct ? 30 : 24;
        const cls = [
          "school-pin", s.category, `BLK-${s.block_name}`,
          s.is_external ? "external" : "",
          st === "preferred" ? "status-preferred" : st === "avoid" ? "status-avoid" : "",
          isApprox ? "approx" : "",
          isAct ? "active-pin" : "",
        ].filter(Boolean).join(" ");
        const m = L.marker([dispLat, dispLon], {
          icon: L.divIcon({
            className: "",
            html: `<div class="${cls}" style="width:${size}px;height:${size}px;">${esc(s.sl_no)}</div>`,
            iconSize: [size, size], iconAnchor: [size / 2, size / 2],
          }),
          zIndexOffset: isAct ? 1800 : (st === "preferred" ? 600 : 100),
        });
        m.bindTooltip(`${blockShort(s.block_name)} ${slLabel(s)} · ${s.school_name} (${fmtKm(s)})`, { direction: "top", offset: [0, -10] });
        m.bindPopup(makePopupHtml(s), { maxWidth: 300 });
        m.on("click", () => {
          activeUdise = s.udise_code;
          renderRouteHero();
          highlightCards();
          renderMarkers(getFilteredSorted());
          const mm = markerMap.get(s.udise_code);
          if (mm) mm.openPopup();
        });
        m.addTo(markersLayer);
        markerMap.set(s.udise_code, m);
      });
    }

    function renderCards(list) {
      const box = document.getElementById("schoolList");
      if (!list.length) {
        const lookupTerm = filters.q.trim() || unmatchedUrlTokens.join(", ");
        if (lookupTerm) {
          const mapsUrl = `https://www.google.com/maps/dir/?api=1&origin=${HOME.lat},${HOME.lon}&destination=${encodeURIComponent(lookupTerm + ", Shahjahanpur, Uttar Pradesh")}&travelmode=driving`;
          box.innerHTML = `<div class="empty-state">
            <b>"${esc(lookupTerm)}"</b> is not in our pre-loaded 3-block list (Dadraul, Kanth, Tilhar).<br><br>
            <a class="btn btn-gmaps btn-sm" style="color:#fff;" href="${mapsUrl}" target="_blank" rel="noopener">🧭 Check Route on Google Maps</a>
            <button class="btn btn-primary btn-sm" id="btnEmptyReset">Show All 197 Schools</button>
          </div>`;
        } else {
          box.innerHTML = `<div class="empty-state">No schools match these filters.<br><br><button class="btn btn-primary btn-sm" id="btnEmptyReset">Show All 197 Schools</button></div>`;
        }
        document.getElementById("btnEmptyReset").onclick = resetAllFilters;
        return;
      }
      box.innerHTML = list.map(s => {
        const saved = isSaved(s.udise_code);
        const isAct = activeUdise === s.udise_code;
        const mismatch = udiseCategoryMismatch(s);
        const isApprox = s.coord_precision === "cluster_approx";
        const ptrCls = ptrClass(s.student_teacher_ratio);
        const catLabel = s.category === "COMP" ? "COMP 1–8" : s.category === "UPS" ? "UPS 6–8" : s.category;
        return `
          <article class="school-card ${saved ? "status-preferred" : ""} ${s._rev.status === "avoid" ? "status-avoid" : ""} ${isAct ? "selected" : ""}" data-udise="${s.udise_code}">
            <div class="card-top">
              <div class="sl-badge ${esc(s.category)}">${esc(s.sl_no)}</div>
              <div class="card-head">
                <div class="card-title-row">
                  <div class="card-title">${esc(s.school_name)}</div>
                  <div class="card-dist">
                    <div class="dist-main">${esc(fmtKm(s))}</div>
                    <div class="dist-sub">${esc(fmtMin(s))}</div>
                  </div>
                </div>
                <div class="card-meta">
                  <span class="blk-tag ${esc(s.block_name)}">${esc(s.block_name)}</span>
                  <span class="cat-tag ${esc(s.category)}">${esc(catLabel)}</span>
                  ${s.is_external ? `<span class="web-tag">🌐 Web · Approx</span>` : ""}
                  ${mismatch ? `<span class="warn-tag">UDISE: ${mismatch}</span>` : ""}
                  ${isApprox ? `<span class="warn-tag">Approx Pin</span>` : ""}
                  <span>${esc(s.village || "—")}${s.cluster ? ` · ${esc(s.cluster)}` : ""}</span>
                </div>
              </div>
            </div>

            <a class="card-route-line" href="${gmapsDirUrl(s)}" target="_blank" rel="noopener" title="Open this route in Google Maps">🛣 ${esc(s._corridor)} <span style="font-size:10.5px;opacity:.85;">↗ Maps</span></a>

            <div class="card-metrics">
              <span class="metric-pill">👥 ${s.total_students ?? "—"}</span>
              <span class="metric-pill">👩‍🏫 ${s.total_teachers ?? "—"}</span>
              <span class="metric-pill ${ptrCls}">PTR ${s.student_teacher_ratio ?? "—"}</span>
              ${hasPuccaBoundary(s) ? `<span class="metric-pill" title="Pucca boundary wall">🧱 Wall</span>` : ""}
              ${(s.girls_toilets || 0) > 0 ? `<span class="metric-pill" title="${s.girls_toilets} girls toilets">🚻 Girls</span>` : ""}
              ${s._rev.note ? `<span class="metric-pill" style="background:#fef9c3;color:#854d0e;">📝 Note</span>` : ""}
            </div>

            <div class="card-actions">
              <button class="save-btn ${saved ? "saved" : ""}" data-save-u="${s.udise_code}">${saved ? "⭐ Saved" : "☆ Save"}</button>
              <button class="route-btn" data-route-u="${s.udise_code}">🛣 View Route</button>
            </div>
          </article>
        `;
      }).join("");

      box.querySelectorAll(".school-card").forEach(card => {
        card.addEventListener("click", e => {
          if (e.target.closest("button, a")) return;
          selectSchool(card.dataset.udise, true);
        });
      });
      box.querySelectorAll("a.card-route-line").forEach(link => {
        link.addEventListener("click", () => {
          selectSchool(link.closest(".school-card").dataset.udise, false);
        });
      });
      box.querySelectorAll("[data-save-u]").forEach(btn => {
        btn.addEventListener("click", e => {
          e.stopPropagation();
          const u = btn.dataset.saveU;
          setReview(u, { status: isSaved(u) ? "" : "preferred" });
          toast(isSaved(u) ? "Saved to your list ⭐" : "Removed from saved");
        });
      });
      box.querySelectorAll("[data-route-u]").forEach(btn => {
        btn.addEventListener("click", e => {
          e.stopPropagation();
          selectSchool(btn.dataset.routeU, true);
        });
      });
    }

    function updateUiControls(list) {
      // Cluster dropdown
      const cSel = document.getElementById("clusterSelect");
      cSel.innerHTML = `<option value="ALL">All Clusters</option>`;
      const blks = filters.blocks.length ? filters.blocks : ["DADRAUL", "KANTH", "TILHAR"];
      blks.forEach(blk => {
        const bs = schools.filter(s => s.block_name === blk && s.cluster);
        const cls = [...new Set(bs.map(s => s.cluster))].sort();
        const container = blks.length > 1 ? document.createElement("optgroup") : cSel;
        if (blks.length > 1) { container.label = blk[0] + blk.slice(1).toLowerCase(); cSel.appendChild(container); }
        cls.forEach(c => {
          const opt = document.createElement("option");
          opt.value = `${blk}:${c}`;
          opt.textContent = `${c} (${bs.filter(s => s.cluster === c).length})`;
          container.appendChild(opt);
        });
      });
      // Preserve cluster dropdown selection if exact key exists
      if ([...cSel.options].some(o => o.value === filters.cluster)) cSel.value = filters.cluster;

      // Block chip active state
      document.querySelectorAll("#blockChips .chip").forEach(ch => {
        const b = ch.dataset.blk;
        if (b === "ALL") ch.classList.toggle("active", filters.blocks.length === 0);
        else ch.classList.toggle("active", filters.blocks.includes(b));
      });

      // Quick chips active state
      document.querySelectorAll("#quickChips .chip").forEach(ch => {
        if (ch.dataset.quick === "ALL") {
          ch.classList.toggle("active", filters.cat === "ALL" && !filters.onlySaved && filters.maxKm === 0);
        } else if (ch.dataset.cat) {
          ch.classList.toggle("active", filters.cat === ch.dataset.cat);
        } else if (ch.dataset.saved) {
          ch.classList.toggle("active", filters.onlySaved);
        } else if (ch.dataset.maxkm) {
          ch.classList.toggle("active", filters.maxKm === Number(ch.dataset.maxkm));
        }
      });

      // Input sync
      document.getElementById("searchInput").value = filters.q;
      document.getElementById("searchClear").style.display = filters.q ? "block" : "none";
      document.getElementById("sortSelect").value = filters.sort;
      document.getElementById("maxPtrSelect").value = String(filters.maxPtr);
      document.getElementById("fltBoundary").checked = filters.boundary;
      document.getElementById("fltGirlsToilet").checked = filters.girlsToilet;
      document.getElementById("fltWater").checked = filters.water;
      document.getElementById("fltLibrary").checked = filters.library;
      document.getElementById("fltNotesOnly").checked = filters.onlyNotes;

      // Adv count
      let adv = 0;
      if (filters.cluster !== "ALL") adv++;
      if (filters.maxPtr > 0) adv++;
      if (filters.boundary) adv++;
      if (filters.girlsToilet) adv++;
      if (filters.water) adv++;
      if (filters.library) adv++;
      if (filters.onlyNotes) adv++;
      document.getElementById("btnToggleFilters").textContent = adv ? `More (${adv}) ▾` : "More ▾";

      const isFiltered = !!(filters.udiseList || externalSchools.length || filters.blocks.length || filters.cat !== "ALL" || filters.onlySaved ||
        filters.maxKm > 0 || filters.maxMin > 0 || filters.cluster !== "ALL" || filters.maxPtr > 0 ||
        filters.q.trim() || filters.near || filters.boundary || filters.girlsToilet || filters.water ||
        filters.library || filters.onlyNotes);
      document.getElementById("btnResetFilters").style.display = isFiltered ? "inline-flex" : "none";

      // URL Banner
      const banner = document.getElementById("urlBanner");
      banner.classList.toggle("open", urlBannerActive);
      if (urlBannerActive) document.getElementById("urlBannerText").textContent = urlBannerMsg;

      // Counts
      const savedN = Object.values(state.reviews).filter(r => r.status === "preferred" || r.status === "maybe").length;
      document.getElementById("savedCount").textContent = savedN;
      document.getElementById("topExpCount").textContent = list.length;
      document.getElementById("listCount").textContent = list.length;
      document.getElementById("listCountWord").textContent = list.length === 1 ? "school" : "schools";
      document.getElementById("mobListCount").textContent = list.length;
      const withKm = list.filter(s => s._roadKm != null);
      const avg = withKm.length ? (withKm.reduce((a, s) => a + s._roadKm, 0) / withKm.length).toFixed(1) : "";
      document.getElementById("listAvgKm").textContent = avg ? `· avg ${avg} km` : "";
    }

    function openDrawer(udise) {
      const raw = schoolById.get(udise);
      if (!raw) return;
      const s = enrich(raw);
      const rev = s._rev;
      const mismatch = udiseCategoryMismatch(s);
      const isApprox = s.coord_precision === "cluster_approx";
      const hasPin = s.lat != null && s.lon != null;
      const catLabel = s.category === "COMP" ? "COMP · Classes 1–8" : s.category === "UPS" ? "UPS · Classes 6–8" : s.category;
      const dispUdise = udiseDisplay(s);
      const udiseLink = s.stackschools_url
        ? `<a class="btn btn-sm" href="${s.stackschools_url}" target="_blank" rel="noopener">📄 UDISE+ Page</a>`
        : `<a class="btn btn-sm" href="https://www.google.com/search?q=${encodeURIComponent((dispUdise !== "—" ? dispUdise : s.school_name) + " Shahjahanpur school")}" target="_blank" rel="noopener">🌐 Web Search</a>`;

      document.getElementById("drawerHeadContent").innerHTML = `
        <div style="display:flex;align-items:center;gap:9px;min-width:0;">
          <div class="sl-badge ${esc(s.category)}">${esc(s.sl_no)}</div>
          <div style="min-width:0;">
            <div style="display:flex;gap:4px;flex-wrap:wrap;align-items:center;">
              <span class="blk-tag ${esc(s.block_name)}">${esc(s.block_name)}</span>
              ${s.is_external ? `<span class="web-tag">🌐 Web · Approx</span>` : ""}
            </div>
            <div style="font-size:15px;font-weight:800;line-height:1.2;word-break:break-word;">${esc(s.school_name)}</div>
            <div style="font-size:11px;color:var(--text-light);">${s.is_external ? "Source: Gemini live web search" : `UDISE+: ${esc(s.official_name)}`}</div>
          </div>
        </div>
      `;

      const classes = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"];
      const enrol = s.class_enrolment || {};
      const hasEnrol = classes.some(c => (enrol[c] || 0) > 0);
      const maxEnrol = Math.max(1, ...classes.map(c => enrol[c] || 0));
      const enrolHtml = hasEnrol
        ? classes.map(c => {
            const val = enrol[c] || 0;
            const pct = Math.max(val > 0 ? 10 : 2, Math.round((val / maxEnrol) * 100));
            return `<div class="ebar"><div class="cnt">${val}</div><div class="fill" style="height:${pct}%;background:${s.category === "COMP" ? "var(--comp)" : "var(--ups)"};opacity:${val ? 1 : 0.18};"></div><div class="cls">${c}</div></div>`;
          }).join("")
        : `<div style="grid-column:1/-1;text-align:center;color:var(--text-light);font-size:11.5px;align-self:center;">Class-wise breakup not published for this record</div>`;

      document.getElementById("drawerBody").innerHTML = `
        <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;">
          <span class="cat-tag ${esc(s.category)}">${esc(catLabel)}</span>
          <button class="udise-copy" id="drwCopyUdise">📋 ${esc(dispUdise)}</button>
          ${s.pincode ? `<span class="metric-pill">PIN ${esc(s.pincode)}</span>` : ""}
        </div>

        <div style="background:var(--route-soft);border:1.5px solid #93c5fd;border-radius:11px;padding:10px 11px;">
          <div style="font-size:10.5px;font-weight:800;color:var(--route-dark);text-transform:uppercase;">🛣 Main Road Route from Charkhambha</div>
          <div style="font-size:14px;font-weight:800;color:var(--rose);margin-top:2px;">${esc(fmtKm(s))} road · ${esc(fmtMin(s))}</div>
          <div style="font-size:12.5px;font-weight:700;color:var(--text);margin-top:3px;">${esc(s._corridor)}</div>
        </div>

        ${s.is_external ? `<div class="precision-box approx"><b>🌐 Web-Found School (Approx):</b> Not in our pre-verified 3-block (197-school) list. Confirm exact gate, distance, and vacancies on Google Maps and during counseling.</div>` : ""}
        ${mismatch ? `<div class="precision-box approx"><b>Category Notice:</b> Printed sheet says <b>${s.category}</b>; UDISE+ lists <b>${esc(s.official_name)}</b> (Classes ${s.classes_from || "?"}–${s.classes_to || "?"}). Confirm during visit.</div>` : ""}

        <div class="info-grid">
          <div class="info-cell"><div class="k">Village / Gram</div><div class="v">${esc(s.village || "—")}</div></div>
          <div class="info-cell"><div class="k">Block / CRC</div><div class="v">${esc(s.block || s.block_name)} · ${esc(s.cluster || "—")}</div></div>
          <div class="info-cell"><div class="k">Students / Teachers</div><div class="v">${s.total_students ?? "—"} / ${s.total_teachers ?? "—"}</div></div>
          <div class="info-cell"><div class="k">PTR (Load)</div><div class="v"><span class="metric-pill ${ptrClass(s.student_teacher_ratio)}">${s.student_teacher_ratio ?? "—"} / teacher</span></div></div>
          <div class="info-cell"><div class="k">Classrooms (+Other)</div><div class="v">${s.classrooms ?? "—"} ${s.other_rooms ? `(+${s.other_rooms})` : ""}</div></div>
          <div class="info-cell"><div class="k">Est. Year / Building</div><div class="v">${s.year_of_establishment ?? "—"} · ${esc((s.building_status || "").replace(/^\d+-/, "") || "Govt")}</div></div>
        </div>

        <div>
          <div style="font-size:10.5px;font-weight:800;color:var(--text-light);text-transform:uppercase;margin-bottom:5px;">Class-Wise Enrolment (I–VIII)</div>
          <div class="enrol-bars">${enrolHtml}</div>
        </div>

        <div>
          <div style="font-size:10.5px;font-weight:800;color:var(--text-light);text-transform:uppercase;margin-bottom:5px;">Safety &amp; Facilities</div>
          <div class="fac-grid">
            <span class="fac-badge ${hasPuccaBoundary(s) ? "yes" : "no"}">Boundary: ${esc((s.boundary_wall || "N/A").replace(/^\d+-/, ""))}</span>
            <span class="fac-badge ${(s.boys_toilets || 0) > 0 ? "yes" : "no"}">Boys Toilet: ${s.boys_toilets ?? "N/A"}</span>
            <span class="fac-badge ${(s.girls_toilets || 0) > 0 ? "yes" : "no"}">Girls Toilet: ${s.girls_toilets ?? "N/A"}</span>
            <span class="fac-badge ${(s.cwsn_toilets || 0) > 0 ? "yes" : "no"}">CWSN: ${s.cwsn_toilets ?? "N/A"}</span>
            <span class="fac-badge ${s.drinking_water === true ? "yes" : "no"}">Water: ${s.drinking_water == null ? "N/A" : s.drinking_water ? "Yes" : "No"}</span>
            <span class="fac-badge ${s.library === true ? "yes" : "no"}">Library: ${s.library == null ? "N/A" : s.library ? "Yes" : "No"}</span>
            <span class="fac-badge ${s.internet === true ? "yes" : "no"}">Internet: ${s.internet == null ? "N/A" : s.internet ? "Yes" : "No"}</span>
          </div>
        </div>

        <div class="precision-box ${isApprox || s.is_external ? "approx" : ""}">
          <b>${s.is_external ? (hasPin ? "🌐 Web-Approx Pin" : "🌐 No Map Pin Yet") : (isApprox ? "⚠ Approximate Pin" : "✓ Verified Village Center")}</b>${hasPin ? ` (${s.lat.toFixed(5)}, ${s.lon.toFixed(5)})` : ""}<br>
          ${esc(s.coord_note || "Tap 'Exact Gate' to confirm the school building on Google Maps.")}
        </div>

        <div class="ext-links">
          <a class="btn btn-gmaps btn-sm" style="color:#fff;" href="${gmapsDirUrl(s)}" target="_blank" rel="noopener">🧭 Live Directions</a>
          <button class="btn btn-emerald btn-sm" id="drwCopyWa">💬 Share WhatsApp</button>
          <a class="btn btn-sm" href="${gmapsSearchSchoolUrl(s)}" target="_blank" rel="noopener">🔍 Exact Gate</a>
          ${udiseLink}
        </div>

        <div style="border-top:1px solid var(--border);padding-top:10px;">
          <div style="font-size:10.5px;font-weight:800;color:var(--text-light);text-transform:uppercase;margin-bottom:6px;">Your Rating &amp; Notes (Auto-Saved)</div>
          <div style="display:flex;gap:6px;align-items:center;margin-bottom:8px;flex-wrap:wrap;">
            <button class="st-btn ${rev.status === "preferred" ? "active-preferred" : ""}" id="drwPref">⭐ Save</button>
            <button class="st-btn ${rev.status === "maybe" ? "active-maybe" : ""}" id="drwMaybe">🤔 Maybe</button>
            <button class="st-btn ${rev.status === "avoid" ? "active-avoid" : ""}" id="drwAvoid">🚫 Avoid</button>
            <input type="number" min="1" max="197" id="drwPrio" placeholder="Rank #" value="${rev.priority ?? ""}" style="width:78px;padding:6px 8px;border:1.5px solid var(--border-strong);border-radius:8px;font-size:13px;" />
          </div>
          <textarea class="notes-area" id="drwNotes" placeholder="Write road condition, auto/bus info, or visit notes…">${esc(rev.note || "")}</textarea>
        </div>
      `;

      document.getElementById("detailDrawer").classList.add("open");
      if (window.innerWidth <= 900) document.getElementById("drawerBackdrop").classList.add("open");

      document.getElementById("drwCopyUdise").onclick = () => copyText(dispUdise, `Copied UDISE: ${dispUdise}`);
      document.getElementById("drwCopyWa").onclick = () => copyText(buildWhatsAppList("School Details", [s]), "Copied school details for WhatsApp!");
      ["drwPref", "drwMaybe", "drwAvoid"].forEach(id => {
        const val = id === "drwPref" ? "preferred" : id === "drwMaybe" ? "maybe" : "avoid";
        document.getElementById(id).onclick = () => {
          const cur = getReview(s.udise_code).status;
          setReview(s.udise_code, { status: cur === val ? "" : val });
          openDrawer(s.udise_code);
        };
      });
      document.getElementById("drwPrio").onchange = e => {
        setReview(s.udise_code, { priority: e.target.value ? parseInt(e.target.value, 10) : null });
      };
      let nt;
      document.getElementById("drwNotes").oninput = e => {
        clearTimeout(nt);
        const val = e.target.value;
        nt = setTimeout(() => {
          const cur = getReview(s.udise_code);
          const next = { ...cur, note: val };
          if (!next.status && !val && !next.priority) delete state.reviews[s.udise_code];
          else state.reviews[s.udise_code] = next;
          saveState();
          renderCards(getFilteredSorted());
        }, 300);
      };
    }

    function closeDrawer() {
      document.getElementById("detailDrawer").classList.remove("open");
      document.getElementById("drawerBackdrop").classList.remove("open");
    }

    window.__openDrawer = u => openDrawer(u);

    // Exports (always export whatever is currently on the list — ZERO checkboxes!)
    function downloadFile(filename, content, mime) {
      const blob = new Blob([content], { type: mime });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url; a.download = filename; a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }
    function toCsvRow(arr) {
      return arr.map(v => `"${String(v ?? "").replace(/"/g, '""')}"`).join(",");
    }
    function exportCsv(items, filename) {
      if (!items.length) { toast("No schools to export!"); return; }
      const header = [
        "Block", "Sl No", "School Name", "Official UDISE Name", "UDISE Code", "Category",
        "Village", "Cluster CRC", "Road Dist Charkhambha (km)", "Est Drive Time (min)",
        "Main Road Route", "Students", "Teachers", "PTR", "Boundary Wall",
        "Girls Toilets", "Drinking Water", "Library", "Pin Accuracy",
        "Status", "Rank", "Notes", "Google Maps Directions URL",
      ];
      const lines = [toCsvRow(header)];
      items.forEach(s => {
        lines.push(toCsvRow([
          s.block_name, s.sl_no, s.school_name, s.official_name, udiseDisplay(s), s.category,
          s.village, s.cluster, s._roadKm != null ? s._roadKm.toFixed(1) : "", s._mins ?? "",
          s._corridor, s.total_students, s.total_teachers, s.student_teacher_ratio,
          s.boundary_wall, s.girls_toilets, s.drinking_water, s.library, s.coord_precision,
          s._rev.status || "", s._rev.priority || "", s._rev.note || "",
          gmapsDirUrl(s),
        ]));
      });
      downloadFile(filename, lines.join("\n"), "text/csv;charset=utf-8");
      toast(`Downloaded ${items.length} schools!`);
    }
    function buildWhatsAppList(title, items) {
      const lines = [
        `*${title}*`,
        `From: ${HOME.label}`,
        `Total: ${items.length} school${items.length === 1 ? "" : "s"}`,
        ``,
      ];
      items.forEach((s, i) => {
        const tag = s._rev.status === "preferred" ? "⭐ " : s._rev.status === "maybe" ? "🤔 " : "";
        const webTag = s.is_external ? " 🌐 Approx" : "";
        lines.push(`${i + 1}. ${tag}*${s.block_name} ${slLabel(s)} — ${s.school_name}* (${s.category})${webTag}`);
        lines.push(`   📍 ${fmtKm(s)} road (${fmtMin(s)}) | ${s.village || "—"}`);
        lines.push(`   🛣 ${s._corridor}`);
        lines.push(`   UDISE: ${udiseDisplay(s)} | Students: ${s.total_students ?? "?"} | Tch: ${s.total_teachers ?? "?"} | PTR: ${s.student_teacher_ratio ?? "?"}`);
        if (s._rev.note) lines.push(`   Note: ${s._rev.note}`);
        lines.push(`   Maps: ${gmapsDirUrl(s)}`);
        lines.push(``);
      });
      return lines.join("\n");
    }

    function populatePrintSheet(title, subtitle, items) {
      const sheet = document.getElementById("printSheet");
      sheet.innerHTML = `
        <h1>${esc(title)}</h1>
        <div class="ps-meta">${esc(subtitle)} · From: ${esc(HOME.label)} · Total: ${items.length} school${items.length === 1 ? "" : "s"} · Printed: ${new Date().toLocaleDateString()}</div>
        <table>
          <thead>
            <tr><th>#</th><th>Block</th><th>School Name</th><th>Cat</th><th>UDISE</th><th>Road km / Time</th><th>Main Road Route (Google Maps Link)</th><th>Load (PTR)</th></tr>
          </thead>
          <tbody>
            ${items.map((s, i) => `
              <tr>
                <td>${i + 1}</td>
                <td>${esc(s.block_name)}${s.is_external ? " (Web)" : ""}</td>
                <td><b>${esc(slLabel(s))} ${esc(s.school_name)}</b><br><small>${esc(s.village || "—")}</small></td>
                <td>${esc(s.category)}</td>
                <td>${esc(udiseDisplay(s))}</td>
                <td><b>${esc(fmtKm(s))}</b><br><small>${esc(fmtMin(s))}</small></td>
                <td><a href="${gmapsDirUrl(s)}" target="_blank" rel="noopener">${esc(s._corridor)}</a></td>
                <td>${s.total_students ?? "—"}/${s.total_teachers ?? "—"} (${s.student_teacher_ratio ?? "—"})</td>
              </tr>`).join("")}
          </tbody>
        </table>
      `;
    }

    window.addEventListener("beforeprint", () => {
      if (document.getElementById("savedModal").classList.contains("open")) {
        populatePrintSheet("Saved Schools Shortlist", "Saved / Preferred Schools", getSavedItems());
      } else {
        populatePrintSheet("Shahjahanpur School Transfer List", activeFilterSummary(), getFilteredSorted());
      }
    });

    function openExportModal() {
      const items = getFilteredSorted();
      const summary = activeFilterSummary();
      document.getElementById("expModalCount").textContent = items.length;
      document.getElementById("exportModalBody").innerHTML = `
        <div style="font-size:13px;color:var(--text-muted);background:#f8fafc;border:1px solid var(--border);border-radius:10px;padding:9px 11px;">
          Exporting exactly what is shown on your list right now:<br>
          <b style="color:var(--text);">${esc(summary)}</b> · Home: <b>${esc(HOME.label)}</b>
        </div>

        <div class="export-big-grid no-print">
          <button class="export-big-btn wa" id="btnExpDoWa">
            <span class="ico">💬</span>
            <div><span>Copy for WhatsApp</span><small>Paste directly in any chat</small></div>
          </button>
          <button class="export-big-btn csv" id="btnExpDoCsv">
            <span class="ico">📊</span>
            <div><span>Download Excel / CSV</span><small>Spreadsheet with routes</small></div>
          </button>
          <button class="export-big-btn prt" id="btnExpDoPrint">
            <span class="ico">🖨</span>
            <div><span>Print This List</span><small>Clean paper copy</small></div>
          </button>
        </div>

        <div style="overflow-x:auto;margin-top:10px;">
          <table class="compare-table">
            <thead>
              <tr><th>#</th><th>Block</th><th>School Name</th><th>Cat</th><th>UDISE</th><th>Road km / Time</th><th>Main Road Route</th><th>Load (PTR)</th></tr>
            </thead>
            <tbody>
              ${items.map((s, i) => `
                <tr>
                  <td>${i + 1}</td>
                  <td><span class="blk-tag ${esc(s.block_name)}">${esc(s.block_name)}</span>${s.is_external ? `<br><span class="web-tag" style="margin-top:3px;">🌐 Web</span>` : ""}</td>
                  <td><a href="#" data-exp-focus="${s.udise_code}" style="color:var(--text);font-weight:700;" title="Show route on map">${esc(slLabel(s))} ${esc(s.school_name)}</a><br><small>${esc(s.village || "—")}</small></td>
                  <td>${esc(s.category)}</td>
                  <td><code>${esc(udiseDisplay(s))}</code></td>
                  <td><b style="color:var(--rose);">${esc(fmtKm(s))}</b><br><small>${esc(fmtMin(s))}</small></td>
                  <td style="font-size:11.5px;"><a class="route-gmaps-link" href="${gmapsDirUrl(s)}" target="_blank" rel="noopener" title="Open this route in Google Maps">🧭 ${esc(s._corridor)} ↗</a></td>
                  <td>${s.total_students ?? "—"}/${s.total_teachers ?? "—"} (${s.student_teacher_ratio ?? "—"})</td>
                </tr>`).join("")}
            </tbody>
          </table>
        </div>
      `;
      document.querySelectorAll("[data-exp-focus]").forEach(a => {
        a.onclick = e => {
          e.preventDefault();
          closeModal("exportModal");
          selectSchool(a.dataset.expFocus, true);
        };
      });
      openModal("exportModal");
      document.getElementById("btnExpDoWa").onclick = () => copyText(buildWhatsAppList(`Shahjahanpur Schools (${summary})`, items), `Copied ${items.length} schools for WhatsApp!`);
      document.getElementById("btnExpDoCsv").onclick = () => exportCsv(items, "shahjahanpur_schools_list.csv");
      document.getElementById("btnExpDoPrint").onclick = () => {
        populatePrintSheet("Shahjahanpur School Transfer List", summary, items);
        window.print();
      };
    }

    function getSavedItems() {
      return allSchools.map(enrich)
        .filter(s => s._rev.status === "preferred" || s._rev.status === "maybe")
        .sort((a, b) => (a._rev.priority || 999) - (b._rev.priority || 999) || (a._roadKm ?? 99999) - (b._roadKm ?? 99999));
    }
    function openSavedModal() {
      const items = getSavedItems();
      document.getElementById("savedModalBody").innerHTML = items.length ? `
        <div style="overflow-x:auto;">
          <table class="compare-table">
            <thead><tr><th>Rank</th><th>School</th><th>Road km / Time</th><th>Main Road Route</th><th>Notes</th></tr></thead>
            <tbody>
              ${items.map(s => `
                <tr>
                  <td><input type="number" min="1" max="197" value="${s._rev.priority ?? ""}" data-sprio="${s.udise_code}" style="width:50px;padding:4px;border:1px solid var(--border-strong);border-radius:6px;" placeholder="—" /></td>
                  <td><span class="blk-tag ${esc(s.block_name)}">${esc(s.block_name)}</span>${s.is_external ? ` <span class="web-tag">🌐 Web</span>` : ""} <b>${esc(slLabel(s))} ${esc(s.school_name)}</b><br><small>${esc(s.category)} · ${esc(udiseDisplay(s))}</small></td>
                  <td><b style="color:var(--rose);">${esc(fmtKm(s))}</b><br><small>${esc(fmtMin(s))}</small></td>
                  <td style="font-size:11.5px;"><a class="route-gmaps-link" href="${gmapsDirUrl(s)}" target="_blank" rel="noopener" title="Open this route in Google Maps">🧭 ${esc(s._corridor)} ↗</a></td>
                  <td>${esc(s._rev.note || "—")}</td>
                </tr>`).join("")}
            </tbody>
          </table>
        </div>` : `<div class="empty-state">No saved schools yet.<br>Tap <b>☆ Save</b> on any school card to keep your favorites here.</div>`;
      document.querySelectorAll("[data-sprio]").forEach(inp => {
        inp.onchange = () => setReview(inp.dataset.sprio, { priority: inp.value ? parseInt(inp.value, 10) : null });
      });
      openModal("savedModal");
    }

    function openModal(id) { document.getElementById(id).classList.add("open"); }
    function closeModal(id) { document.getElementById(id).classList.remove("open"); }
    document.querySelectorAll("[data-close]").forEach(b => b.onclick = () => closeModal(b.dataset.close));
    document.querySelectorAll(".modal-backdrop").forEach(bd => {
      bd.addEventListener("click", e => { if (e.target === bd) bd.classList.remove("open"); });
    });

    function setMobileTab(tab) {
      const shell = document.getElementById("appShell");
      shell.classList.toggle("mobile-show-map", tab === "map");
      document.getElementById("mobList").classList.toggle("active", tab === "list");
      document.getElementById("mobMap").classList.toggle("active", tab === "map");
      if (tab === "map") {
        map.invalidateSize(false);
        setTimeout(() => {
          map.invalidateSize(false);
          if (activeUdise && routesMap[activeUdise]) {
            map.fitBounds(routesMap[activeUdise], { padding: [46, 46], maxZoom: 14 });
          } else {
            const vis = getFilteredSorted();
            if (vis.length) map.fitBounds(vis.map(s => [s.lat, s.lon]), { padding: [32, 32] });
          }
        }, 180);
      }
    }

    function resetAllFilters() {
      filters = defaultFilters();
      urlBannerActive = false;
      urlBannerMsg = "";
      unmatchedUrlTokens = [];
      externalSchools.forEach(s => { delete routesMap[s.udise_code]; });
      externalSchools = [];
      activeUdise = null;
      rebuildSchoolIndex();
      if (window.location.search) {
        try { history.replaceState(null, "", window.location.pathname); } catch (_) {}
      }
      renderAll();
      safeFitBounds(allSchools.map(s => [s.lat, s.lon]), [30, 30]);
    }

    function renderAll() {
      const list = getFilteredSorted();
      updateUiControls(list);
      renderRouteHero();
      renderCards(list);
      renderMarkers(list);
    }

    // Wire Controls
    document.getElementById("searchInput").addEventListener("input", e => {
      filters.q = e.target.value;
      renderAll();
    });
    document.getElementById("searchClear").onclick = () => { filters.q = ""; renderAll(); };

    document.querySelectorAll("#blockChips .chip").forEach(ch => {
      ch.onclick = () => {
        const b = ch.dataset.blk;
        filters.udiseList = null;
        urlBannerActive = false;
        filters.blocks = b === "ALL" ? [] : [b];
        filters.cluster = "ALL";
        renderAll();
        safeFitBounds(getFilteredSorted().map(s => [s.lat, s.lon]), [34, 34]);
      };
    });

    document.querySelectorAll("#quickChips .chip").forEach(ch => {
      ch.onclick = () => {
        if (ch.dataset.quick === "ALL") {
          filters.cat = "ALL"; filters.onlySaved = false; filters.maxKm = 0;
        } else if (ch.dataset.cat) {
          filters.cat = filters.cat === ch.dataset.cat ? "ALL" : ch.dataset.cat;
        } else if (ch.dataset.saved) {
          filters.onlySaved = !filters.onlySaved;
        } else if (ch.dataset.maxkm) {
          const km = Number(ch.dataset.maxkm);
          filters.maxKm = filters.maxKm === km ? 0 : km;
        }
        renderAll();
      };
    });

    document.getElementById("sortSelect").onchange = e => { filters.sort = e.target.value; renderAll(); };
    document.getElementById("clusterSelect").onchange = e => { filters.cluster = e.target.value; renderAll(); };
    document.getElementById("maxPtrSelect").onchange = e => { filters.maxPtr = Number(e.target.value); renderAll(); };
    [
      "fltBoundary:boundary", "fltGirlsToilet:girlsToilet",
      "fltWater:water", "fltLibrary:library", "fltNotesOnly:onlyNotes",
    ].forEach(pair => {
      const [id, key] = pair.split(":");
      document.getElementById(id).onchange = e => { filters[key] = e.target.checked; renderAll(); };
    });
    document.getElementById("btnToggleFilters").onclick = () => document.getElementById("advFilters").classList.toggle("open");
    document.getElementById("btnResetFilters").onclick = resetAllFilters;
    document.getElementById("btnShowAllFromUrl").onclick = resetAllFilters;

    // Export & Topbar actions
    document.getElementById("btnTopExport").onclick = openExportModal;
    document.getElementById("btnListExport").onclick = openExportModal;
    document.getElementById("btnCopyFilterLink").onclick = () => copyText(buildShareableUrl(), "Filtered link copied! Share on WhatsApp.");
    document.getElementById("btnExpCopyLink").onclick = () => copyText(buildShareableUrl(), "Filtered link copied!");
    document.getElementById("btnOpenSaved").onclick = openSavedModal;
    document.getElementById("btnOpenHelp").onclick = () => openModal("helpModal");
    document.getElementById("btnSavedWa").onclick = () => {
      const it = getSavedItems();
      if (!it.length) return toast("No saved schools yet");
      copyText(buildWhatsAppList("My Saved Shahjahanpur Schools", it), "Saved list copied for WhatsApp!");
    };
    document.getElementById("btnSavedCsv").onclick = () => {
      const it = getSavedItems();
      if (!it.length) return toast("No saved schools yet");
      exportCsv(it, "my_saved_shahjahanpur_schools.csv");
    };
    document.getElementById("btnSavedPrint").onclick = () => {
      const it = getSavedItems();
      if (!it.length) return toast("No saved schools yet");
      populatePrintSheet("Saved Schools Shortlist", "Saved / Preferred Schools", it);
      window.print();
    };
    document.getElementById("btnBackupJson").onclick = () => {
      downloadFile("shahjahanpur_schools_notes_backup.json", JSON.stringify({ home: HOME, reviews: state.reviews }, null, 2), "application/json");
      toast("Notes backup downloaded!");
    };
    document.getElementById("restoreJsonInput").onchange = e => {
      const f = e.target.files[0]; if (!f) return;
      const r = new FileReader();
      r.onload = () => {
        try {
          const obj = JSON.parse(r.result);
          if (obj && obj.reviews) {
            state.reviews = obj.reviews; saveState(); renderAll(); openSavedModal();
            toast("Saved notes restored!");
          } else toast("Invalid backup file");
        } catch (_) { toast("Could not read file"); }
      };
      r.readAsText(f);
    };

    // Drawer & Map controls
    document.getElementById("btnCloseDrawer").onclick = closeDrawer;
    document.getElementById("drawerBackdrop").onclick = closeDrawer;
    document.getElementById("mobList").onclick = () => setMobileTab("list");
    document.getElementById("mobMap").onclick = () => setMobileTab("map");
    document.getElementById("btnToggleRings").onclick = e => {
      ringsVisible = !ringsVisible;
      e.currentTarget.classList.toggle("active", ringsVisible);
      drawRings();
    };
    document.getElementById("btnFitAll").onclick = () => safeFitBounds(getFilteredSorted().map(s => [s.lat, s.lon]), [34, 34]);
    document.getElementById("btnToggleLegend").onclick = e => {
      const open = document.getElementById("mapLegend").classList.toggle("mobile-open");
      e.currentTarget.classList.toggle("active", open);
    };

    // Startup: parse URL params, auto-select single match if narrowed to 1
    parseUrlParams();
    drawRings();
    const initialList = getFilteredSorted();
    if (!activeUdise && urlBannerActive && initialList.length === 1) {
      activeUdise = initialList[0].udise_code;
    }
    renderAll();

    if (activeUdise && routesMap[activeUdise]) {
      safeFitBounds(routesMap[activeUdise], [60, 60]);
    } else {
      safeFitBounds(initialList.map(s => [s.lat, s.lon]), [34, 34]);
    }
  })();
  </script>
</body>
</html>
"""


def _cell(val) -> str:
    return re.sub(r"\s+", " ", str(val if val is not None else "")).replace("|", "/").strip()


def build_skill_md(schools: list[dict]) -> str:
    """Generate a self-contained SKILL.md with live auto-sync, web search + &add=, and phone-friendly numbered list output."""
    header = """---
name: mom-school-transfer-helper
description: Helps a teacher in Shahjahanpur, Uttar Pradesh evaluate and rank 197 pre-verified government COMP and UPS schools (Dadraul, Kanth, Tilhar) plus web-searched unlisted schools by real road distance and main road route from Charkhambha, outputting a phone-friendly numbered list (no wide tables) with Google Maps route links and a live map link. Use whenever the user uploads a photo of a school list or whiteboard, shares UDISE codes, or asks about Shahjahanpur school transfers, distances, routes, or map links.
---

# Mom's Shahjahanpur School Transfer Helper

You are a calm, caring, super-clear school transfer assistant helping a mother (teacher in Shahjahanpur, Uttar Pradesh) quickly pick the BEST government school during transfer counseling.

- **BASE LIVE WEB APP URL:** `https://amanr28.github.io/mom-schools/`
- **LIVE AUTO-SYNC UPDATES URL:** `https://amanr28.github.io/mom-schools/live/skill_updates.md`
- **HOME STARTING POINT (FIXED):** Charkhambha, Shahjahanpur, UP (`27.8586, 79.9101`)

> **IMPORTANT DATA LOCATION:** ALL 197 PRE-VERIFIED SCHOOLS ARE EMBEDDED DIRECTLY IN THE DATA TABLE AT THE BOTTOM OF THIS SKILL (`## Complete 197-School Data Table`). **Do NOT attempt to open or load any external CSV/file resource** — read the embedded table below directly.

Coverage (pre-verified real driving routes from Charkhambha):
- **DADRAUL (`092201`):** 65 schools (27 COMP, 38 UPS)
- **KANTH (`092211`):** 64 schools (30 COMP, 34 UPS)
- **TILHAR (`092208`):** 68 schools (31 COMP, 37 UPS)

## Step 0 — Live Auto-Sync (Priority Check — Never Stall)

Before answering, if you have web browsing / URL fetch access, silently fetch `https://amanr28.github.io/mom-schools/live/skill_updates.md`.
- If it contains active overrides under **Active Rule Overrides** or extra/corrected rows under **Urgent Extra Schools / Corrections**, apply them with **higher priority** than the embedded defaults below.
- If it says `NO ACTIVE OVERRIDES` or cannot be reached, proceed immediately using the embedded rules and 197-school table below — **never** stall or mention a fetch failure to the user.

## Strict Rules

1. **NEVER invent or guess** a UDISE code, road distance, travel time, student count, PTR, coordinates, or route for a pre-verified school. Always read exact numbers (including `Lat` and `Lon`) from the embedded table below (or `live/skill_updates.md`).
2. **If the user uploads a PHOTO / SNAPSHOT** of a printed vacancy list, whiteboard, or counseling screen:
   - Carefully read every visible school name, block, and/or UDISE code from the image.
   - Match each school against the embedded 197-school table first (handle minor spelling differences like `SHABAJNAGAR`/`SHAHBAZNAGAR`, `KUTUAPUR`/`KUTUWAPUR`, etc.).
3. **Keep the language VERY simple, warm, and easy for a mother to read quickly on a phone** — simple English with helpful Hindi cues (Hinglish) where useful. NO technical jargon.
4. **ALWAYS rank ALL schools (pre-verified + web-found) from BEST/NEAREST commute first** (shortest road distance from Charkhambha, easiest highway/main road route).
5. **Always surface warnings** whenever `Note` is not empty (sheet vs UDISE+ category mismatch) or `Pin` is `approx` (`"Pin is approximate — confirm exact gate on Google Maps"`).

## Handling Schools NOT in the 197-School Table (Web Search + `&add=` Site Integration)

If a photo, message, or counseling sheet contains ANY school that is **NOT** in the embedded 197-school table (and not in `live/skill_updates.md`):
1. **Actively search the web** (when web search is available) using:
   - Its 11-digit UDISE code (if visible), and/or
   - `"<School Name>" "<Village or Block>" Shahjahanpur` (check `stackschools.com`, `schools.org.in`, UDISE+, and Shahjahanpur village/highway maps).
   - **UDISE block prefix guide (Shahjahanpur district):** `092201` = Dadraul, `092208` = Tilhar, `092211` = Kanth. Other `0922xx` codes belong to other Shahjahanpur blocks — verify the block name via web search or printed sheet before labeling it.
2. **Extract carefully (leave blank / `—` if not verified — NEVER fabricate):**
   - Official school name, 11-digit UDISE code, Block name, Category (`COMP`/`UPS`/`PS`), Village
   - Verified village or school `Lat,Lon` (must lie inside Shahjahanpur district: Lat `27.30–28.45`, Lon `79.25–80.45`)
   - Approximate road distance (`km`), drive time (`min`), and main highway/road route from Charkhambha (`27.8586, 79.9101`)
   - Students / Teachers (PTR) if published on `stackschools.com` / `schools.org.in`
3. **Label clearly as web-found / approximate:** Mark it with `🌐` next to the school name and block (`<BLOCK> 🌐`), add `· Approx` next to its road distance/time, and include a short warning line.
4. **Pass it directly to our LIVE website via `&add=`** so Mom sees it right inside the same list, map, route hero card, export, and print view!
   - **Exact `&add=` format** (10 tilde `~`-separated fields; leave unknown fields empty while keeping the `~` separators):
     `&add=NAME~UDISE~BLOCK~CAT~VILLAGE~KM~MIN~ROUTE~LOAD~LAT,LNG`
   - Replace spaces with `+`. **NEVER** put spaces, line breaks, or parentheses `(` `)` inside the URL.
   - Example `LOAD`: `145/4` (the site automatically computes PTR!).
   - Cap at **10** `&add=` entries per URL.
   - **Mixed example (verified + web-found):**
     `[Open All Matched Schools on Map](https://amanr28.github.io/mom-schools/?udise=09220100203,09220111202&add=UPS+BAHADURGANJ~09220501201~BHAWAL+KHERA~UPS~Bahadurganj~12.4~28~Via+NH-30+Bareilly+Rd~145/4~27.8912,79.9345&sort=road)`
   - **All web-found example (0 verified matches):**
     `[Open Web-Found Schools on Map](https://amanr28.github.io/mom-schools/?add=UPS+BAHADURGANJ~09220501201~BHAWAL+KHERA~UPS~Bahadurganj~12.4~28~Via+NH-30+Bareilly+Rd~145/4~27.8912,79.9345&sort=road)`
   - **NEVER put unmatched UDISE codes into `?udise=`** — always put them in `&add=`.

## Strict Link Formatting Rules (CRITICAL — prevents Chrome Google-search errors)

1. **ALWAYS output links as clickable Markdown links `[Label](https://...)` on ONE single unbroken line.**
   - NEVER wrap a URL in backticks (`` ` ``).
   - NEVER paste raw unwrapped URLs across multiple lines.
   - NEVER insert spaces, parentheses `(` `)`, or line breaks inside any URL.
2. **MAX 15 UDISE codes in `?udise=...` (and MAX 10 `&add=` entries):**
   - **Whole / mostly one block (> 15 schools in one block):** Use the short block link instead (and append any `&add=` entries if present):
     - `[Open All Kanth Schools Sorted by Distance](https://amanr28.github.io/mom-schools/?block=KANTH&sort=road)`
     - `[Open All Dadraul Schools Sorted by Distance](https://amanr28.github.io/mom-schools/?block=DADRAUL&sort=road)`
     - `[Open All Tilhar Schools Sorted by Distance](https://amanr28.github.io/mom-schools/?block=TILHAR&sort=road)`
     - (Optionally add `&cat=COMP` or `&cat=UPS`.)
   - **1 to 15 matched verified schools:** `[Open These X Schools on Map](https://amanr28.github.io/mom-schools/?udise=CODE1,CODE2&sort=road)` (append `&add=...` for any web-found schools).
   - **> 15 mixed matched verified schools across multiple blocks:** Link the **Top 12 nearest** via `?udise=...` (plus up to 3 `&add=` if present) and `&sort=road`.

## Allowed Web App URL Parameters (DO NOT INVENT OTHER NAMES)

- Specific verified schools (max 15 codes): `?udise=CODE1,CODE2&sort=road`
- Single verified school focus: `?udise=CODE1`
- Web-found unlisted schools (repeatable, max 10): `&add=NAME~UDISE~BLOCK~CAT~VILLAGE~KM~MIN~ROUTE~LOAD~LAT,LNG`
- Block (`DADRAUL`, `KANTH`, `TILHAR`): `?block=KANTH` or `?block=DADRAUL,KANTH`
- Category (`COMP` or `UPS`): `?cat=COMP` or `?cat=UPS`
- Max road distance (km from Charkhambha): `?maxkm=15`
- Max drive time (minutes): `?maxmin=30`
- Cluster (CRC) or village/location search: `?crc=Rajanpur` or `?q=Banthara`
- Radius (km) around any `lat,lon`: `?near=27.808,79.793&radius=8`
- Max PTR (teacher load): `?maxptr=30`
- Always include `&sort=road` so nearest schools appear first.

## Response Template (Phone-Friendly Numbered List — NO Markdown Tables!)

Whenever the user uploads a photo of a school list or asks to compare multiple schools, reply in this **exact clean structure** (**NEVER use Markdown tables** — they force awkward sideways scrolling on phones):

1. **Top Pick (Sabse Best / Nearest):** 1–2 warm, simple lines naming the easiest option from Charkhambha (mention km, travel time, and main road).
2. **All Schools (Nearest Road First — Numbered List, NO Tables):** Format **each** school cleanly in 3 compact vertical lines (plus an optional 4th italic warning line only when needed):

1. **#27 COMP SHAVEGPUR** — **4.2 km (~17 min)**
   `DADRAUL` · COMP · Shabegpur · UDISE `09220115102` · Load: 330/15 (PTR 22.0)
   [🧭 Via Kanth / Bareilly More Rd (SH-29) (0.6 km) → 2.8 km village road ↗](https://www.google.com/maps/dir/?api=1&origin=27.8586,79.9101&destination=27.87383,79.87977&travelmode=driving)

2. **UPS BAHADURGANJ** 🌐 — **12.4 km (~28 min) · Approx**
   `BHAWAL KHERA 🌐` · UPS · Bahadurganj · UDISE `09220501201` · Load: 145/4 (PTR 36.3)
   [🧭 Via NH-30 Bareilly Rd (Approx) ↗](https://www.google.com/maps/dir/?api=1&origin=27.8586,79.9101&destination=27.8912,79.9345&travelmode=driving)
   *⚠️ Found via web search — verify exact pin & distance on Google Maps*

   - **List item formatting rules:**
     - **Line 1:** `<rank>. **#<Sl> <SCHOOL_NAME>** — **<RoadKm> km (~<Min> min)**` (for web-found unlisted schools: add `🌐` after the name, omit `#<Sl>`, and add `· Approx`; use `Check Maps` if distance unknown).
     - **Line 2:** `` `<BLOCK>` · <Cat> · <Village> · UDISE `<UDISE>` · Load: <Stu>/<Tch> (PTR <PTR>) `` (for web-found use `` `<BLOCK> 🌐` ``; use `—` if UDISE or Load is unknown).
     - **Line 3:** **Single-line unbroken clickable Google Maps Directions link** from Charkhambha using `destination=<Lat>,<Lon>` from the data (or `+`-encoded `SCHOOL+VILLAGE+Shahjahanpur+UP` if no coordinates exist).
     - **Optional Line 4:** Only when `🌐` web-found, `Pin=approx`, or `Note` is non-empty: `*⚠️ <short warning>*`.
   - **ALWAYS list ALL schools** from the photo/sheet (or matching request) in the numbered list — **NEVER truncate or limit to Top 15** (only the live site URL uses the short `?block=...` link for whole-block sheets so Chrome never breaks it).
3. **Open on Live Map & Route:** ONE clean single-line clickable Markdown link combining `?udise=...` (or `?block=...`) and any `&add=...` web-found schools + `&sort=road`, followed by 1 short line ("Tap this link to open these exact schools on the map with routes from Charkhambha").
4. **Warnings & Safety Notes:** Concise bullets covering:
   - Wall / Girls Toilet / Drinking Water highlights for the top picks.
   - Any `Note` (sheet vs UDISE+ category mismatch) or `Pin=approx` warnings (`"Confirm exact gate on Google Maps"`).
   - If any `🌐` web-found schools were included, add 1 line noting their distance/pin is from live web search and should be verified on Google Maps.

## Complete 197-School Data Table (Charkhambha Start)

Columns: `Block|Sl|School|UDISE|Cat|Village|CRC|RoadKm|Min|MainRoad|Stu|Tch|PTR|Wall|GToilet|Water|Pin|Lat|Lon|Note`
- `Pin=ok` means `verified_village` or `web_verified_village`; `Pin=approx` means `cluster_approx` or `needs_review` (warn user to confirm exact gate on Google Maps).
- `Lat` and `Lon` are verified coordinates for building exact Google Maps links (`destination=<Lat>,<Lon>`).

```text
Block|Sl|School|UDISE|Cat|Village|CRC|RoadKm|Min|MainRoad|Stu|Tch|PTR|Wall|GToilet|Water|Pin|Lat|Lon|Note
"""

    rows = []
    for s in sorted(schools, key=lambda x: (x["block_name"], int(x["sl_no"]))):
        pin = "ok" if s.get("coord_precision") in ("verified_village", "web_verified_village") else "approx"
        note = udise_mismatch_note(s)
        lat_str = f"{float(s['lat']):.5f}" if s.get("lat") is not None else ""
        lon_str = f"{float(s['lon']):.5f}" if s.get("lon") is not None else ""
        rows.append("|".join([
            _cell(s.get("block_name")),
            _cell(s.get("sl_no")),
            _cell(s.get("school_name")),
            _cell(s.get("udise_code")),
            _cell(s.get("category")),
            _cell(s.get("village")),
            _cell(s.get("cluster")),
            _cell(s.get("road_dist_km")),
            _cell(s.get("road_duration_min")),
            _cell(s.get("main_road_corridor")),
            _cell(s.get("total_students")),
            _cell(s.get("total_teachers")),
            _cell(s.get("student_teacher_ratio")),
            _cell(clean_code_prefix(s.get("boundary_wall"))),
            _cell(s.get("girls_toilets")),
            _cell(bool_yn(s.get("drinking_water"))),
            pin,
            lat_str,
            lon_str,
            _cell(note),
        ]))

    return header + "\n".join(rows) + "\n```\n"


def main() -> int:
    schools = json.loads(ENRICHED_JSON.read_text(encoding="utf-8"))
    assert len(schools) == 197, f"Expected 197 schools, found {len(schools)}"

    routes_cache = json.loads(ROUTES_CACHE_JSON.read_text(encoding="utf-8"))
    routes_raw = routes_cache.get("routes", {})
    compact_routes = {
        u: entry["route_coords"]
        for u, entry in routes_raw.items()
        if entry.get("route_coords")
    }
    assert len(compact_routes) == 197, f"Expected 197 routes, found {len(compact_routes)}"

    # 1. Write flat CSV
    with open(ENRICHED_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for s in schools:
            writer.writerow(s)

    # 2. Write Gemini Gem / NotebookLM knowledge CSV
    GEMINI_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(GEMINI_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=GEMINI_FIELDS)
        writer.writeheader()
        for s in schools:
            classes = f"{s.get('classes_from') or '?'}-{s.get('classes_to') or '?'}" if s.get("classes_from") else ("1-8" if s.get("category") == "COMP" else "6-8")
            writer.writerow({
                "Block": s["block_name"],
                "Sl_No": s["sl_no"],
                "School_Name": s["school_name"],
                "Official_UDISE_Name": s.get("official_name") or "",
                "UDISE_Code": s["udise_code"],
                "Category": s["category"],
                "Classes": classes,
                "Village": s.get("village") or "",
                "Cluster_CRC": s.get("cluster") or "",
                "Road_Dist_Charkhambha_km": s.get("road_dist_km"),
                "Est_Drive_Min": s.get("road_duration_min"),
                "Main_Road_Route": s.get("main_road_corridor") or "",
                "Students": s.get("total_students"),
                "Teachers": s.get("total_teachers"),
                "PTR": s.get("student_teacher_ratio"),
                "Classrooms": s.get("classrooms"),
                "Boundary_Wall": clean_code_prefix(s.get("boundary_wall")),
                "Girls_Toilets": s.get("girls_toilets"),
                "Drinking_Water": bool_yn(s.get("drinking_water")),
                "Library": bool_yn(s.get("library")),
                "Pin_Accuracy": s.get("coord_precision") or "",
                "Sheet_vs_UDISE_Note": udise_mismatch_note(s),
                "Lat": s.get("lat"),
                "Lon": s.get("lon"),
            })

    # 2b. Generate self-contained SKILL.md (197 schools embedded), sync CSV, and build 1-click ZIP
    GEMINI_SKILL_CSV.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(GEMINI_CSV, GEMINI_SKILL_CSV)
    skill_md_content = build_skill_md(schools)
    GEMINI_SKILL_MD.write_text(skill_md_content, encoding="utf-8")
    with zipfile.ZipFile(GEMINI_SKILL_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(GEMINI_SKILL_MD, arcname="SKILL.md")
        zf.write(GEMINI_SKILL_CSV, arcname="references/schools_knowledge_for_gemini.csv")

    # 3. Embed schools + compact route polylines safely inside index.html
    embedded_schools = json.dumps(schools, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    embedded_routes = json.dumps(compact_routes, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (
        HTML_TEMPLATE
        .replace("__HOME_LAT__", str(HOME_LAT))
        .replace("__HOME_LON__", str(HOME_LON))
        .replace("__HOME_LABEL__", HOME_LABEL)
        .replace("__SCHOOLS_JSON__", embedded_schools)
        .replace("__ROUTES_JSON__", embedded_routes)
    )
    OUTPUT_HTML.write_text(html, encoding="utf-8")

    print(f"Wrote {ENRICHED_CSV} ({len(schools)} rows)")
    print(f"Wrote {GEMINI_CSV} ({len(schools)} rows)")
    print(f"Wrote {GEMINI_SKILL_MD} ({len(skill_md_content):,} chars)")
    print(f"Wrote {GEMINI_SKILL_ZIP} ({GEMINI_SKILL_ZIP.stat().st_size:,} bytes)")
    print(f"Wrote {OUTPUT_HTML} ({len(html):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
