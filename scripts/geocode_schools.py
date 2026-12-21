#!/usr/bin/env python3
"""Multi-source geocoder and cluster disambiguator for Dadraul, Kanth & Tilhar schools.

Reads:
  - data/schools_extracted.json
  - data/udise_metadata_cache.json
Writes:
  - data/schools_enriched.json
  - data/geocode_audit.json

Uses Python 3 stdlib only. Strictly rejects generic Shahjahanpur/block-HQ fallbacks
and documents any web-verified overrides explicitly.
"""

from __future__ import annotations

import json
import math
import re
import time
import urllib.parse
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTRACTED_JSON = ROOT / "data" / "schools_extracted.json"
CACHE_JSON = ROOT / "data" / "udise_metadata_cache.json"
ENRICHED_JSON = ROOT / "data" / "schools_enriched.json"
AUDIT_JSON = ROOT / "data" / "geocode_audit.json"

# Per-block geographic configuration (keeps Dadraul envelope exact & unchanged)
BLOCK_CONFIG: dict[str, dict] = {
    "DADRAUL": {
        "bounds": (27.68, 28.02, 79.68, 80.06),  # lat_min, lat_max, lon_min, lon_max
        "hq": (27.82638, 79.86772),
        "photon_bias": (27.84, 79.86),
        "subregion_hints": ("sadar",),
        "cache_prefix": "",  # Preserve existing Dadraul HTTP cache keys
    },
    "KANTH": {
        "bounds": (27.58, 27.98, 79.55, 79.95),
        "hq": (27.8080, 79.7930),
        "photon_bias": (27.80, 79.76),
        "subregion_hints": ("sadar", "jalalabad"),
        "cache_prefix": "kanth:",
    },
    "TILHAR": {
        "bounds": (27.84, 28.20, 79.52, 79.95),
        "hq": (27.9790, 79.7350),
        "photon_bias": (27.98, 79.74),
        "subregion_hints": ("tilhar",),
        "cache_prefix": "tilhar:",
    },
}

# Default Dadraul envelope (retained for compatibility)
LAT_MIN, LAT_MAX, LON_MIN, LON_MAX = BLOCK_CONFIG["DADRAUL"]["bounds"]

# Reference coordinates
CITY_CENTER = (27.8815, 79.9092)   # Shahjahanpur City Center (Sadar / Railway Station)
DADRAUL_HQ = BLOCK_CONFIG["DADRAUL"]["hq"]  # Dadraul Block HQ

USER_AGENT = "MomSchoolsTransferMap/1.0 (local family transfer-planning tool; contact: local)"

# Populated after auditing automated geocoder results with web verification.
# Format: udise_code -> {lat, lon, source, note, place_name, precision}
VERIFIED_OVERRIDES: dict[str, dict] = {
    "09220103802": {
        "lat": 27.95369,
        "lon": 79.81266,
        "place_name": "Seora (Siura)",
        "source": "arcgis:Seora (verified Piproli CRC)",
        "precision": "web_verified_village",
        "note": "Seora/Siura village 2.0 km NW of Piproli CRC (fixes wrong match to Simra 14 km away).",
    },
    "09220104602": {
        "lat": 27.74911,
        "lon": 79.88018,
        "place_name": "Mohiuddinpur (Mohddinpur)",
        "source": "arcgis:Mohiuddinpur (LGD 134285)",
        "precision": "web_verified_village",
        "note": "Mohddinpur in Kutuwapur GP, 2.8 km SW of Chandapur Barkatpur CRC (MapsofIndia ref: 27.7603, 79.8650).",
    },
    "09220105302": {
        "lat": 27.7737,
        "lon": 79.8295,
        "place_name": "Mohammedpur Azmabad",
        "source": "web_verified:villageinfo.in+arcgis:Akhtiyarpur Baghaura",
        "precision": "web_verified_village",
        "note": "Confirmed ~1 km south of Akhtiyarpur Baghaura (27.7827, 79.8295) near Aliyapur (27.7720, 79.8229); same GP.",
    },
    "09220105402": {
        "lat": 27.81171,
        "lon": 79.83085,
        "place_name": "Barwa Khurd / Barua Banjar",
        "source": "arcgis:Barwa Khurd (linked hamlet)",
        "precision": "web_verified_village",
        "note": "Barua Banjar lies adjacent to Barwa Khurd (linked in district PWD tenders), 1.7 km WNW of Mutihasa.",
    },
    "09220107103": {
        "lat": 27.9600,
        "lon": 79.8752,
        "place_name": "Rasoolpur Chathia",
        "source": "mapsofindia:Rasoolpur Chathia (LGD 134222)",
        "precision": "web_verified_village",
        "note": "Situated between Ghusgawan (27.9596, 79.8638) and Madhwamai (27.9529, 79.8932); Madhwamai GP.",
    },
    "09220109202": {
        "lat": 27.88354,
        "lon": 79.82588,
        "place_name": "Akhtyar Nagar Urf Eknaura",
        "source": "arcgis:Akhtyar Nagar",
        "precision": "web_verified_village",
        "note": "Official revenue village name is Akhtiyar Nagar Urf Eknaura (Dadraul block, Rai Khera CRC).",
    },
    "09220110102": {
        "lat": 27.78272,
        "lon": 79.82946,
        "place_name": "Akhtiyarpur Baghaura",
        "source": "arcgis:Akhtiyarpur Baghaura (LGD 134291)",
        "precision": "web_verified_village",
        "note": "Southern Dadraul Akhtiyarpur Baghaura, 1 km N of Mohammedpur Azmabad (same Khiriya Heer CRC).",
    },
    "09220110302": {
        "lat": 27.7440,
        "lon": 79.8624,
        "place_name": "Kutuwapur Elaka Bareng",
        "source": "mapsofindia:Kutuwapur Elaka Bareng",
        "precision": "web_verified_village",
        "note": "Kutuwapur GP hub serving Bareng & Mohddinpur, 1.5 km N of Bareng (Chandapur Barkatpur CRC).",
    },
    "09220104002": {
        "lat": 27.82471,
        "lon": 79.85676,
        "place_name": "Bakia (Bankiya)",
        "source": "arcgis:Bakia",
        "precision": "web_verified_village",
        "note": "Bankiya/Bakia village in Dadraul GP, 1.1 km W of Dadraul Block HQ.",
    },
    "09220106201": {
        "lat": 27.73374,
        "lon": 79.82641,
        "place_name": "Siromanpur (Siromannagar)",
        "source": "arcgis:Siromanpur (Gadchappa GP)",
        "precision": "web_verified_village",
        "note": "Best verified match in Dadraul (near Amora & Gadchappa). UDISE+ lists Piproli CRC — verify exact school gate on Google Maps.",
    },
    "09220108002": {
        "lat": 27.7210,
        "lon": 79.8875,
        "place_name": "Khiriaheer (Khiriya Heer)",
        "source": "web_verified:villageinfo.in+arcgis:Kapas Khiria/Itaura",
        "precision": "web_verified_village",
        "note": "LGD 134321, confirmed ~1.5 km N of Itaura (27.7077, 79.8879) next to Kapas Khiria & Bhargawan (not northern Khiria).",
    },
    "09220108404": {
        "lat": 27.93832,
        "lon": 79.79858,
        "place_name": "Kapsenda (Kapsera)",
        "source": "arcgis:Kapsenda (LGD 134187)",
        "precision": "web_verified_village",
        "note": "Official revenue name is Kapsenda, 3.0 km WSW of Piproli CRC.",
    },
    "09220112702": {
        "lat": 27.78854,
        "lon": 79.88569,
        "place_name": "Manpur Mukilapur",
        "source": "arcgis:Manpur Mukilapur (PIN 242406)",
        "precision": "web_verified_village",
        "note": "Southern Dadraul Manpur, 2.0 km NNW of Chandapur Barkatpur CRC (fixes wrong match to eastern Manpur Chachri).",
    },
    "09220111902": {
        "lat": 27.7180,
        "lon": 79.8780,
        "place_name": "Rampur Naveen",
        "source": "web_verified:Khiriya Heer CRC approx",
        "precision": "cluster_approx",
        "note": "UDISE+ village is Rampur Naveen (Khiriya Heer CRC); open Google Maps link to confirm exact school building.",
    },
    # --- KANTH Block (092211) Verified Overrides ---
    "09221105002": {
        "lat": 27.7629,
        "lon": 79.7287,
        "place_name": "Munawarganj Barenda",
        "source": "mapsofindia:Munawarganj Barenda",
        "precision": "web_verified_village",
        "note": "Official revenue village is Munawarganj Urf Barenda, 0.8 km N of Arua Khanpur CRC.",
    },
    "09221107102": {
        "lat": 27.7446,
        "lon": 79.7860,
        "place_name": "Emliya (Imaliya)",
        "source": "mapsofindia:Emliya (LGD 134146)",
        "precision": "web_verified_village",
        "note": "Emliya/Imaliya village (PIN 242223, Kaudha CRC), 2.1 km ESE of Kaurha.",
    },
    "09221112401": {
        "lat": 27.76755,
        "lon": 79.80438,
        "place_name": "Deora Jhala (Devriya Jhala)",
        "source": "arcgis:Deora Jhala",
        "precision": "web_verified_village",
        "note": "Deoria Jhala in Kanth block (fixes wrong match to Jalalabad Mirzapur 23 km west).",
    },
    "09221113301": {
        "lat": 27.691075,
        "lon": 79.799671,
        "place_name": "Duhia (Kurriya Kalan CRC)",
        "source": "cluster_approx:Kurriya Kalan CRC",
        "precision": "cluster_approx",
        "note": "No exact open GIS pin for Duhia/Duhiya; placed at Kurriya Kalan CRC. Verify exact school gate on Google Maps.",
    },
    "09221117101": {
        "lat": 27.75645,
        "lon": 79.80673,
        "place_name": "Pandaincha (Pandecha)",
        "source": "arcgis:Pandaincha",
        "precision": "web_verified_village",
        "note": "Official spelling Pandaincha (LGD 134302), adjacent to Padaicha CRC.",
    },
    "09221103303": {
        "lat": 27.76261,
        "lon": 79.70229,
        "place_name": "Mundiya Aas (Mudia Aas)",
        "source": "arcgis:Mundiya Aas",
        "precision": "web_verified_village",
        "note": "Official spelling Mundiya Aas (LGD 134092), 2.8 km WNW of Arua Khanpur CRC.",
    },
    "09221104402": {
        "lat": 27.75588,
        "lon": 79.76129,
        "place_name": "Kuiya / Kataiya",
        "source": "arcgis:Kuiya (Kataiya)",
        "precision": "web_verified_village",
        "note": "Kuiyan Elaqa Kataiya (LGD 134139), 0.9 km NW of Kaudha CRC.",
    },
    "09221105303": {
        "lat": 27.8077,
        "lon": 79.7233,
        "place_name": "Audapur",
        "source": "mapsofindia:Audapur (LGD 134060)",
        "precision": "web_verified_village",
        "note": "Audapur CRC HQ in Kanth block (fixes wrong ArcGIS match to Daudapur in Jalalabad).",
    },
    "09221105402": {
        "lat": 27.78129,
        "lon": 79.75241,
        "place_name": "Mohanpur (Kanth)",
        "source": "arcgis:Mohanpur (Sadar)",
        "precision": "web_verified_village",
        "note": "Kanth-block Mohanpur (fixes wrong match to nearby Mahanpur).",
    },
    "09221109002": {
        "lat": 27.84838,
        "lon": 79.73145,
        "place_name": "Simra / Simara Khera",
        "source": "arcgis:Simra (Sadar)",
        "precision": "web_verified_village",
        "note": "Simra/Simara Khera in Kanth block, 3.2 km WSW of Indepur CRC (verify exact gate on Google Maps).",
    },
    "09221117702": {
        "lat": 27.812731,
        "lon": 79.793566,
        "place_name": "Babauri (Kanth CRC)",
        "source": "cluster_approx:Kanth CRC",
        "precision": "cluster_approx",
        "note": "No exact open GIS pin for Babauri; placed at Kanth CRC. Verify exact school gate on Google Maps.",
    },
    # --- TILHAR Block (092208) Verified Overrides ---
    "09220801702": {
        "lat": 27.93502,
        "lon": 79.73843,
        "place_name": "Talbipur (Talvipur Deoria)",
        "source": "arcgis:Talbipur (Rajanpur CRC)",
        "precision": "web_verified_village",
        "note": "Official spelling Talbipur/Talvipur Deoria, 0.7 km ENE of Rajanpur CRC.",
    },
    "09220802805": {
        "lat": 27.95498,
        "lon": 79.60057,
        "place_name": "Pahara (Salempur Pahara)",
        "source": "arcgis:Pahara (Tilhar)",
        "precision": "web_verified_village",
        "note": "Pahara constituent village of Salempur Buzurg GP (fixes wrong match to northern Salempur 23 km away).",
    },
    "09220807802": {
        "lat": 27.96870,
        "lon": 79.71353,
        "place_name": "Mustafabad Urf Bhureli",
        "source": "arcgis:Mustafabad Urf Bhureli",
        "precision": "web_verified_village",
        "note": "Official revenue village is Mustafabad Urf Bhureli (fixes wrong match to BHUDELI 20 km north).",
    },
    "09220810502": {
        "lat": 27.971012,
        "lon": 79.769412,
        "place_name": "Khanpura (Rujwari CRC)",
        "source": "cluster_approx:Rujwari CRC",
        "precision": "cluster_approx",
        "note": "No exact open GIS pin for Tilhar's Khanpura (avoids wrong match to Dadraul's Khanpur 11.5 km SE); placed at Rujwari CRC.",
    },
    "09220813102": {
        "lat": 27.99477,
        "lon": 79.76130,
        "place_name": "Janyuri (Jenuari)",
        "source": "arcgis:Janyuri (Tilhar)",
        "precision": "web_verified_village",
        "note": "Official spelling Janyuri (LGD 133692), 2.3 km SE of Samdhana/Samghana CRC (MapsofIndia ref: 28.0035, 79.7336).",
    },
}

# Known cluster/CRC coordinate overrides (fixes ambiguous village names in Shahjahanpur).
# Keys may be "BLOCK:Cluster" (preferred) or legacy "Cluster".
CLUSTER_OVERRIDES: dict[str, tuple[float, float, str]] = {
    "DADRAUL:Chandapur": (27.77185, 79.89264, "arcgis:Chandapur Barkatpur"),
    "DADRAUL:Khiriya Heer": (27.7210, 79.8875, "web_verified:Khiriaheer (near Itaura & Bhargawan)"),
    "KANTH:Audapur": (27.8077, 79.7233, "mapsofindia:Audapur (LGD 134060)"),
    "KANTH:Kaudha": (27.7491, 79.7656, "mapsofindia:Kaurha / Kaudha"),
    "TILHAR:Chwarkhas": (27.959279, 79.642664, "arcgis:Chavar Khas"),
}

GENERIC_NAMES = {
    "shahjahanpur", "shahajahanpur", "sadar", "uttar pradesh", "india",
    "dadraul", "dadroul", "dadrol", "kanth", "tilhar", "jalalabad",
}

_last_nominatim_ts = 0.0
_http_cache_path = ROOT / "data" / ".geocode_http_cache.json"
_http_cache: dict[str, object] = {}


def load_http_cache() -> None:
    global _http_cache
    if _http_cache_path.exists():
        try:
            _http_cache = json.loads(_http_cache_path.read_text(encoding="utf-8"))
        except Exception:
            _http_cache = {}


def save_http_cache() -> None:
    _http_cache_path.write_text(json.dumps(_http_cache, indent=2, ensure_ascii=False), encoding="utf-8")


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def compass_bearing(lat1: float, lon1: float, lat2: float, lon2: float) -> str:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    deg = (math.degrees(math.atan2(y, x)) + 360.0) % 360.0
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return dirs[int((deg + 22.5) // 45) % 8]


def in_bounds(lat: float, lon: float, bounds: tuple[float, float, float, float] | None = None) -> bool:
    lat_min, lat_max, lon_min, lon_max = bounds or (LAT_MIN, LAT_MAX, LON_MIN, LON_MAX)
    return lat_min <= lat <= lat_max and lon_min <= lon <= lon_max


def norm_alpha(s: str) -> str:
    s = s.lower()
    # Fold diacritics common in ArcGIS UP transliterations
    trans = str.maketrans("āīūēōśṣṇṭḍṛḷḥṅñṃ", "aiueossntdrlhnnm")
    s = s.translate(trans)
    s = re.sub(r"\b(comp|composit|composite|ups|jhs|ps|primary|school|junior|high|village|gp|np|bazar|bazaar)\b", " ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def phonetic_key(s: str) -> str:
    """Fold common Hindi-to-English transliteration differences."""
    t = norm_alpha(s).replace(" ", "")
    t = t.replace("sh", "s").replace("zh", "j").replace("z", "j").replace("ph", "f")
    t = t.replace("bh", "b").replace("kh", "k").replace("gh", "g").replace("dh", "d").replace("th", "t")
    t = t.replace("ch", "c").replace("v", "w").replace("oo", "u").replace("ee", "i")
    t = t.replace("aa", "a").replace("ai", "e").replace("au", "o").replace("ou", "o")
    t = t.replace("wa", "ua").replace("ya", "ia").replace("iy", "i")
    t = re.sub(r"(.)\1+", r"\1", t)
    return t


def name_similarity(target: str, candidate: str) -> float:
    nt, nc = norm_alpha(target), norm_alpha(candidate)
    if not nt or not nc:
        return 0.0
    if nt == nc:
        return 1.0
    raw = SequenceMatcher(None, nt, nc).ratio()
    nospace = SequenceMatcher(None, nt.replace(" ", ""), nc.replace(" ", "")).ratio()
    phon = SequenceMatcher(None, phonetic_key(target), phonetic_key(candidate)).ratio()
    # Also compare individual primary token when target is compound (e.g. "Mahamadpur Ajamabad")
    toks_t = nt.split()
    toks_c = nc.split()
    token_bonus = 0.0
    if toks_t and toks_c:
        p_raw = SequenceMatcher(None, phonetic_key(toks_t[0]), phonetic_key(toks_c[0])).ratio()
        if len(toks_t) == 1 and len(toks_c) == 1:
            token_bonus = p_raw
        elif len(toks_t) > 1 and toks_t[0] in nc.replace(" ", ""):
            token_bonus = 0.72
    return max(raw, nospace, phon, token_bonus)


def is_generic_candidate(place_name: str, allow_block_hq: bool) -> bool:
    np = norm_alpha(place_name)
    if not np:
        return True
    if np in GENERIC_NAMES:
        if allow_block_hq and np in ("dadraul", "dadroul", "dadrol", "kanth", "tilhar"):
            return False
        return True
    return False


def generate_variants(*names: str) -> list[str]:
    special_map = {
        "shabajnagar": ["Shahbaznagar", "Shahbaj Nagar", "Shahbaz Nagar"],
        "siromannagar": ["Shiroman Nagar", "Siroman Nagar", "Shiromannagar"],
        "shavegpur": ["Shahbegpur", "Shavegpur", "Shahbaigpur"],
        "varnawa": ["Barnawa", "Varnawa", "Barnaua"],
        "gobar sanda": ["Gobarsanda", "Gobar Sanda"],
        "kaper katka": ["Kapar Katka", "Kaper Katka", "Kaparkatka"],
        "bamnuwa": ["Bamnua", "Bamanaua", "Bamnuwa"],
        "kohnee": ["Kohni", "Kohnee", "Koni"],
        "mahamadpur ajamabad": ["Mohammadpur Azamabad", "Mahamadpur Ajamabad", "Azamabad"],
        "dhanyora": ["Dhanaura", "Dhanyora"],
        "siura": ["Siura", "Sura"],
        "sura": ["Sura", "Siura"],
        "ghusagawan": ["Ghusgawan", "Ghusagawan", "Ghushgawan"],
        "ghusgawan": ["Ghusgawan", "Ghusagawan", "Ghushgawan"],
        "ghusuwari": ["Ghuswari", "Ghusuwari", "Ghusawari"],
        "mudigawan": ["Mudigawan", "Murigawan", "Mudia Gawan"],
        "kutuapur": ["Kutuapur", "Kuthuapur", "Kutuwa Pur", "Kutuwapur"],
        "akarra rasoolpur": ["Akarra Rasulpur", "Akarra Rasoolpur", "Akara Rasulpur"],
        "hassanpur raskoopa": ["Hasanpur Raskoopa", "Hassanpur Raskupa", "Raskoopa", "Raskupa", "Hasanpur"],
        "rasulpur chathia": ["Rasulpur Chathia", "Rasulpur Chathiya", "Chathia"],
        "dhaka udhranpur": ["Dhaka Udhranpur", "Dhaka Ugharanpur", "Dhaka"],
        "bahadurpur vishunpatti": ["Bahadurpur Vishunpatti", "Bahadurpur Bishunpatti", "Bahadurpur"],
        "nizampur gautiya": ["Nizampur Gautiya", "Nizampur Gotia", "Nizampur"],
        "laxmipur simariya": ["Laxmipur Simariya", "Lakshmipur Simaria", "Laxmipur"],
        "simariya sahaspur": ["Simariya Sahaspur", "Simaria Sahaspur", "Sahaspur"],
        "pingari pingara": ["Pingari Pingara", "Pingri Pingra"],
        "udaipur kataiya": ["Udaipur Kataiya", "Udaipur Kataya", "Kataiya"],
        "kari makuapur": ["Kari Makuapur", "Karimakuapur", "Makuapur"],
        "khiria heer": ["Khiriya Heer", "Khiria Heer", "Khiria Hir"],
        "khiriya khurd": ["Khiriya Khurd", "Khiria Khurd"],
        "khiriya udit": ["Khiriya Udit", "Khiria Udit"],
        "gulam khera": ["Gulamkhera", "Ghulam Khera", "Gulam Khera"],
        "raikhera": ["Rai Khera", "Raikhera"],
        "raikhurd": ["Rai Khurd", "Raikhurd"],
        "saftyara": ["Saftiyara", "Saftyara", "Safatiara"],
        "maujampur": ["Maujampur", "Mauzzampur", "Muazzampur"],
        "bhargawan": ["Bhargawan", "Bhargaua", "Bharagawan"],
        "akhtyarpur": ["Akhtiyarpur", "Akhtyarpur", "Ikhtiyarpur"],
        "barua banjar": ["Barua Banjar", "Baruabanjar"],
        "piprola": ["Piproli", "Piprola"],
    }
    seen: set[str] = set()
    out: list[str] = []

    def add(x: str) -> None:
        x = re.sub(r"\s+", " ", x).strip()
        xl = x.lower()
        if x and xl not in seen:
            seen.add(xl)
            out.append(x)

    for nm in names:
        if not nm:
            continue
        cleaned = re.sub(r"^(COMP|COMPOSIT|COMPOSITE|UPS|U\.P\.S\.?|JHS|J\.H\.S\.?)\s+", "", nm.strip(), flags=re.I).strip()
        key = re.sub(r"\s+", " ", cleaned.lower())
        for alt in special_map.get(key, []):
            add(alt)
        add(cleaned)
        # Split/join common suffixes
        for suf in ("nagar", "pur", "khera", "gawan", "patti", "abad", "khurd", "kalan", "gaon"):
            if key.endswith(suf) and len(key) > len(suf) + 2 and " " not in key:
                add(cleaned[:-len(suf)] + " " + cleaned[-len(suf):])
            if f" {suf}" in key:
                add(cleaned.replace(" ", ""))
        # Simple spelling swaps
        if "sh" in key:
            add(re.sub(r"sh", "s", cleaned, flags=re.I))
        if "ee" in key:
            add(re.sub(r"ee", "i", cleaned, flags=re.I))
        if "oo" in key:
            add(re.sub(r"oo", "u", cleaned, flags=re.I))
        if "v" in key:
            add(re.sub(r"v", "w", cleaned, flags=re.I))
        if "w" in key:
            add(re.sub(r"w", "v", cleaned, flags=re.I))
    return out[:6]


def fetch_json_cached(url: str, key: str, throttle_nominatim: bool = False) -> object | None:
    global _last_nominatim_ts
    if key in _http_cache:
        return _http_cache[key]
    if throttle_nominatim:
        dt = time.time() - _last_nominatim_ts
        if dt < 1.1:
            time.sleep(1.1 - dt)
        _last_nominatim_ts = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8", "ignore"))
        _http_cache[key] = data
        return data
    except Exception:
        return None


def query_arcgis(place: str, block_name: str = "DADRAUL") -> list[dict]:
    cfg = BLOCK_CONFIG[block_name]
    lat_min, lat_max, lon_min, lon_max = cfg["bounds"]
    extent = f"{lon_min},{lat_min},{lon_max},{lat_max}"
    q = f"{place}, Shahjahanpur, Uttar Pradesh"
    url = (
        "https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates"
        f"?f=json&maxLocations=6&outFields=Addr_type,Type,PlaceName,Subregion,City,District,Postal"
        f"&searchExtent={extent}&SingleLine=" + urllib.parse.quote(q)
    )
    data = fetch_json_cached(url, f"{cfg['cache_prefix']}arcgis:{q.lower()}")
    if not isinstance(data, dict):
        return []
    out = []
    for c in data.get("candidates", []):
        loc = c.get("location", {})
        lat, lon = loc.get("y"), loc.get("x")
        if lat is None or lon is None or not in_bounds(lat, lon, cfg["bounds"]):
            continue
        attrs = c.get("attributes", {})
        addr = c.get("address", "")
        # Extract primary locality name (before first comma)
        pname = (attrs.get("PlaceName") or addr.split(",")[0] or "").strip()
        subreg = (attrs.get("Subregion") or "").strip()
        out.append({
            "source": "arcgis",
            "query": place,
            "lat": round(float(lat), 6),
            "lon": round(float(lon), 6),
            "place_name": pname,
            "display_name": addr,
            "type": attrs.get("Type") or attrs.get("Addr_type") or "",
            "subregion": subreg,
            "api_score": float(c.get("score") or 0),
        })
    return out


def query_nominatim(place: str, block_name: str = "DADRAUL") -> list[dict]:
    cfg = BLOCK_CONFIG[block_name]
    lat_min, lat_max, lon_min, lon_max = cfg["bounds"]
    q = f"{place}, Shahjahanpur, Uttar Pradesh"
    url = (
        "https://nominatim.openstreetmap.org/search?format=json&limit=5"
        f"&viewbox={lon_min},{lat_max},{lon_max},{lat_min}&bounded=1&q="
        + urllib.parse.quote(q)
    )
    data = fetch_json_cached(url, f"{cfg['cache_prefix']}nom:{q.lower()}", throttle_nominatim=True)
    if not isinstance(data, list):
        return []
    out = []
    for c in data:
        try:
            lat, lon = float(c["lat"]), float(c["lon"])
        except Exception:
            continue
        if not in_bounds(lat, lon, cfg["bounds"]):
            continue
        pname = (c.get("name") or c.get("display_name", "").split(",")[0]).strip()
        out.append({
            "source": "nominatim",
            "query": place,
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "place_name": pname,
            "display_name": c.get("display_name", ""),
            "type": c.get("type", ""),
            "subregion": "",
            "api_score": float(c.get("importance") or 0) * 100.0,
        })
    return out


def query_photon(place: str, block_name: str = "DADRAUL") -> list[dict]:
    cfg = BLOCK_CONFIG[block_name]
    bias_lat, bias_lon = cfg["photon_bias"]
    q = f"{place} Shahjahanpur"
    url = (
        f"https://photon.komoot.io/api/?lat={bias_lat}&lon={bias_lon}&limit=5&q="
        + urllib.parse.quote(q)
    )
    data = fetch_json_cached(url, f"{cfg['cache_prefix']}photon:{q.lower()}")
    if not isinstance(data, dict):
        return []
    out = []
    for f in data.get("features", []):
        props = f.get("properties", {})
        coords = f.get("geometry", {}).get("coordinates", [])
        if len(coords) != 2:
            continue
        lon, lat = float(coords[0]), float(coords[1])
        if not in_bounds(lat, lon, cfg["bounds"]):
            continue
        county = str(props.get("county", "")).lower()
        city = str(props.get("city", "")).lower()
        if "shahjahanpur" not in county and "shahjahanpur" not in city and "sadar" not in county:
            # Allow if tightly within block bounds and name matches later
            pass
        pname = str(props.get("name", "")).strip()
        display = ", ".join(str(x) for x in [props.get("name"), props.get("city"), props.get("county"), props.get("state")] if x)
        out.append({
            "source": "photon",
            "query": place,
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "place_name": pname,
            "display_name": display,
            "type": str(props.get("osm_value", "")),
            "subregion": str(props.get("county", "")),
            "api_score": 80.0,
        })
    return out


def score_candidate(
    cand: dict,
    targets: list[str],
    allow_block_hq: bool,
    cluster_anchor: tuple[float, float] | None,
    subregion_hints: tuple[str, ...] = ("sadar",),
) -> tuple[float, float, float | None]:
    """Return (combined_score, best_name_sim, dist_to_cluster_km)."""
    pname = cand["place_name"]
    if is_generic_candidate(pname, allow_block_hq=allow_block_hq):
        return (-1.0, 0.0, None)
    best_sim = max(name_similarity(t, pname) for t in targets)
    # Must resemble target name reasonably
    if best_sim < 0.62:
        return (-1.0, best_sim, None)
    # Prefer village/locality/city types
    tlow = cand.get("type", "").lower()
    type_bonus = 0.08 if tlow in ("village", "city", "town", "hamlet", "locality", "suburb") else 0.0
    if tlow in ("school", "other education"):
        type_bonus = 0.06
    # Prefer matching tehsil/subregion slightly
    sub_low = cand.get("subregion", "").lower()
    sub_bonus = 0.05 if any(h in sub_low for h in subregion_hints) else 0.0
    # Prefer Nominatim/ArcGIS village nodes slightly
    src_bonus = 0.04 if cand["source"] == "nominatim" else (0.03 if cand["source"] == "arcgis" else 0.01)

    dist_c = None
    prox_score = 0.0
    if cluster_anchor is not None:
        dist_c = haversine_km(cand["lat"], cand["lon"], cluster_anchor[0], cluster_anchor[1])
        if dist_c <= 4.0:
            prox_score = 0.35
        elif dist_c <= 8.0:
            prox_score = 0.25
        elif dist_c <= 12.0:
            prox_score = 0.12
        elif dist_c <= 18.0:
            prox_score = -0.10
        else:
            prox_score = -0.35
    total = best_sim * 1.0 + type_bonus + sub_bonus + src_bonus + prox_score
    return (round(total, 4), round(best_sim, 3), round(dist_c, 2) if dist_c is not None else None)


def geocode_place(
    targets: list[str],
    block_name: str = "DADRAUL",
    allow_block_hq: bool = False,
    cluster_anchor: tuple[float, float] | None = None,
    try_nominatim: bool = True,
) -> tuple[dict | None, list[dict]]:
    variants = generate_variants(*targets)
    all_cands: list[dict] = []
    seen_coords: set[tuple[str, float, float, str]] = set()
    sub_hints = BLOCK_CONFIG[block_name]["subregion_hints"]

    def add_cands(cs: list[dict]) -> None:
        for c in cs:
            key = (c["source"], round(c["lat"], 4), round(c["lon"], 4), c["place_name"].lower())
            if key not in seen_coords:
                seen_coords.add(key)
                all_cands.append(c)

    # First pass: ArcGIS + Photon on top variants
    for v in variants[:3]:
        add_cands(query_arcgis(v, block_name))
        add_cands(query_photon(v, block_name))

    scored = []
    for c in all_cands:
        sc, sim, dc = score_candidate(c, targets, allow_block_hq, cluster_anchor, sub_hints)
        if sc >= 0:
            scored.append({**c, "score": sc, "name_sim": sim, "dist_cluster_km": dc})

    # If weak or no good match, query Nominatim too (and remaining ArcGIS variants)
    best_so_far = max((x["score"] for x in scored), default=0.0)
    if (best_so_far < 0.95 or len(scored) == 0) and try_nominatim:
        for v in variants[3:]:
            add_cands(query_arcgis(v, block_name))
            add_cands(query_photon(v, block_name))
        for v in variants[:3]:
            add_cands(query_nominatim(v, block_name))
        scored = []
        for c in all_cands:
            sc, sim, dc = score_candidate(c, targets, allow_block_hq, cluster_anchor, sub_hints)
            if sc >= 0:
                scored.append({**c, "score": sc, "name_sim": sim, "dist_cluster_km": dc})

    scored.sort(key=lambda x: (-x["score"], x["dist_cluster_km"] if x["dist_cluster_km"] is not None else 999))
    return (scored[0] if scored else None), scored[:6]


def main() -> int:
    load_http_cache()
    schools = json.loads(EXTRACTED_JSON.read_text(encoding="utf-8"))
    meta_cache = json.loads(CACHE_JSON.read_text(encoding="utf-8"))

    # Step 1: Geocode unique (block, cluster/CRC) centers first
    cluster_keys = sorted({
        (s["block_name"], meta_cache.get(s["udise_code"], {}).get("cluster", "").strip())
        for s in schools
        if meta_cache.get(s["udise_code"], {}).get("cluster", "").strip()
    })
    print(f"Unique (Block, Cluster/CRC) pairs: {len(cluster_keys)}")
    cluster_coords: dict[str, dict] = {}
    for blk, cl in cluster_keys:
        ck = f"{blk}:{cl}"
        ov = CLUSTER_OVERRIDES.get(ck) or CLUSTER_OVERRIDES.get(cl if blk == "DADRAUL" else "")
        if ov:
            lat, lon, src = ov
            cluster_coords[ck] = {"lat": lat, "lon": lon, "source": src, "place_name": cl, "block": blk}
            print(f"  CRC {ck}: OVERRIDE ({lat}, {lon})")
            continue
        allow_hq = cl.lower() in ("dadraul", "dadroul", "kanth", "tilhar")
        best, _ = geocode_place([cl], block_name=blk, allow_block_hq=allow_hq, cluster_anchor=None, try_nominatim=True)
        if best:
            cluster_coords[ck] = {"lat": best["lat"], "lon": best["lon"], "source": f"{best['source']}:{best['place_name']}", "place_name": best["place_name"], "block": blk}
            print(f"  CRC {ck}: ({best['lat']}, {best['lon']}) via {best['source']} '{best['place_name']}' sim={best['name_sim']}")
        else:
            print(f"  CRC {ck}: UNRESOLVED")

    # Step 2: Geocode all schools using block-scoped cluster anchors
    enriched: list[dict] = []
    audit: list[dict] = []
    total = len(schools)
    for idx, s in enumerate(schools, 1):
        blk = s["block_name"]
        cfg = BLOCK_CONFIG[blk]
        udise = s["udise_code"]
        meta = meta_cache.get(udise, {})
        cluster = meta.get("cluster", "").strip()
        village = meta.get("village", "").strip()
        cl_info = cluster_coords.get(f"{blk}:{cluster}")
        cl_anchor = (cl_info["lat"], cl_info["lon"]) if cl_info else None

        sheet_place = re.sub(r"^(COMP|UPS)\s+", "", s["school_name"], flags=re.I).strip()
        sp_norm = norm_alpha(sheet_place)
        vill_norm = norm_alpha(village)
        allow_hq = (
            (blk == "DADRAUL" and s["sl_no"] == 14)
            or sp_norm in ("dadraul", "kanth", "kanya kanth", "patti kanth", "tilhar")
            or vill_norm in ("dadraul", "kanth", "tilhar")
        )
        targets = [t for t in [village, sheet_place] if t]

        if udise in VERIFIED_OVERRIDES:
            ov = VERIFIED_OVERRIDES[udise]
            lat, lon = round(float(ov["lat"]), 6), round(float(ov["lon"]), 6)
            precision = ov.get("precision", "web_verified_village")
            geo_source = ov.get("source", "web_override")
            geo_note = ov.get("note", "")
            matched_place = ov.get("place_name", village or sheet_place)
            top_cands = []
            name_sim = 1.0
        else:
            best, top_cands = geocode_place(targets, block_name=blk, allow_block_hq=allow_hq, cluster_anchor=cl_anchor, try_nominatim=True)
            if best:
                lat, lon = best["lat"], best["lon"]
                geo_source = f"{best['source']}:{best['place_name']}"
                geo_note = best["display_name"]
                matched_place = best["place_name"]
                name_sim = best["name_sim"]
                dc = best["dist_cluster_km"]
                if name_sim >= 0.68 and (dc is None or dc <= 12.0):
                    precision = "verified_village"
                else:
                    precision = "needs_review"
            elif cl_anchor:
                lat, lon = cl_anchor[0], cl_anchor[1]
                geo_source = f"cluster_fallback:{cluster}"
                geo_note = "Village not found in geocoders; placed at CRC center pending verification."
                matched_place = cluster
                name_sim = 0.0
                precision = "cluster_approx"
            else:
                lat, lon = None, None
                geo_source = "unresolved"
                geo_note = ""
                matched_place = ""
                name_sim = 0.0
                precision = "unresolved"

        dist_city = round(haversine_km(CITY_CENTER[0], CITY_CENTER[1], lat, lon), 2) if lat is not None else None
        bearing_city = compass_bearing(CITY_CENTER[0], CITY_CENTER[1], lat, lon) if lat is not None else ""
        dist_hq = round(haversine_km(DADRAUL_HQ[0], DADRAUL_HQ[1], lat, lon), 2) if lat is not None else None
        block_hq = cfg["hq"]
        dist_block_hq = round(haversine_km(block_hq[0], block_hq[1], lat, lon), 2) if lat is not None else None
        dist_cl = round(haversine_km(cl_anchor[0], cl_anchor[1], lat, lon), 2) if (lat is not None and cl_anchor) else None

        rec = {
            **s,
            "official_name": meta.get("official_name", ""),
            "village": village or sheet_place.title(),
            "cluster": cluster,
            "pincode": meta.get("pincode", ""),
            "block": meta.get("block") or blk.title(),
            "district": meta.get("district", "Shahjahanpur"),
            "state": meta.get("state", "Uttar Pradesh"),
            "lat": lat,
            "lon": lon,
            "coord_precision": precision,
            "coord_source": geo_source,
            "coord_matched_place": matched_place,
            "coord_note": geo_note,
            "dist_city_km": dist_city,
            "bearing_from_city": bearing_city,
            "dist_dadraul_hq_km": dist_hq,
            "dist_block_hq_km": dist_block_hq,
            "dist_cluster_km": dist_cl,
            "year_of_establishment": meta.get("year_of_establishment"),
            "total_students": meta.get("total_students"),
            "class_enrolment": meta.get("class_enrolment", {}),
            "total_teachers": meta.get("total_teachers"),
            "student_teacher_ratio": meta.get("student_teacher_ratio"),
            "school_category_udise": meta.get("school_category_udise", ""),
            "school_type": meta.get("school_type", ""),
            "classes_from": meta.get("classes_from"),
            "classes_to": meta.get("classes_to"),
            "management": meta.get("management", ""),
            "status": meta.get("status", ""),
            "location_type": meta.get("location_type", ""),
            "building_status": meta.get("building_status", ""),
            "boundary_wall": meta.get("boundary_wall", ""),
            "classrooms": meta.get("classrooms"),
            "other_rooms": meta.get("other_rooms"),
            "boys_toilets": meta.get("boys_toilets"),
            "girls_toilets": meta.get("girls_toilets"),
            "cwsn_toilets": meta.get("cwsn_toilets"),
            "drinking_water": meta.get("drinking_water"),
            "hand_wash": meta.get("hand_wash"),
            "library": meta.get("library"),
            "reading_corner": meta.get("reading_corner"),
            "book_bank": meta.get("book_bank"),
            "internet": meta.get("internet"),
            "ict_devices": meta.get("ict_devices", {}),
            "stackschools_url": meta.get("stackschools_url", f"https://stackschools.com/schools/{udise}"),
        }
        enriched.append(rec)
        audit.append({
            "block_name": blk,
            "sl_no": s["sl_no"],
            "udise_code": udise,
            "school_name": s["school_name"],
            "village": village,
            "cluster": cluster,
            "lat": lat,
            "lon": lon,
            "precision": precision,
            "source": geo_source,
            "matched_place": matched_place,
            "name_sim": name_sim,
            "dist_cluster_km": dist_cl,
            "top_candidates": [
                {"src": c["source"], "place": c["place_name"], "lat": c["lat"], "lon": c["lon"], "sim": c["name_sim"], "dc": c["dist_cluster_km"], "score": c["score"], "disp": c["display_name"]}
                for c in top_cands[:4]
            ],
        })
        flag = "" if precision in ("verified_village", "web_verified_village") and (dist_cl is None or dist_cl <= 10) else "  <-- REVIEW"
        print(f"[{idx:03d}/{total}] {blk[:3]} #{s['sl_no']:02d} {s['school_name']:28s} | {precision:20s} | ({lat}, {lon}) | CRC={cluster} ({dist_cl} km) | sim={name_sim} | {matched_place}{flag}")

    save_http_cache()
    ENRICHED_JSON.write_text(json.dumps(enriched, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    AUDIT_JSON.write_text(
        json.dumps({"clusters": cluster_coords, "schools": audit}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # Summary
    counts: dict[str, int] = {}
    for r in enriched:
        counts[r["coord_precision"]] = counts.get(r["coord_precision"], 0) + 1
    print("\n=== GEOCODE SUMMARY ===")
    print("Precision counts:", counts)
    # Check duplicates
    coord_map: dict[tuple, list[str]] = {}
    for r in enriched:
        if r["lat"] is not None:
            k = (round(r["lat"], 4), round(r["lon"], 4))
            coord_map.setdefault(k, []).append(f"{r['block_name'][:3]}#{r['sl_no']} {r['school_name']} [{r['village']}]")
    dups = {k: v for k, v in coord_map.items() if len(v) > 1}
    print(f"Shared coordinates ({len(dups)} groups):")
    for k, v in dups.items():
        print(" ", k, "->", v)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
