# Domain Knowledge — Dadraul, Kanth & Tilhar Government Schools (Shahjahanpur, UP)

## 1. Administrative Overview

- **State:** Uttar Pradesh (UDISE prefix: `09`)
- **District:** Shahjahanpur (UDISE district code: `22`)
- **District HQ Reference Used:** Shahjahanpur City Center / Sadar (`27.8815° N, 79.9092° E`)
- **Mom's Default Home Reference Used for Routes:** **Charkhambha, Shahjahanpur** (`27.8586° N, 79.9101° E`, PIN `242001`) — all in-app `road_dist_km`, `road_duration_min`, and `main_road_corridor` values are precomputed via OSRM from this point.
- **Total Schools Across All 3 Lists:** **197** (`88` COMP, `109` UPS)
- **Aggregate UDISE+ Stats:** `32,164` students · `1,046` teachers · Overall PTR **`30.7`**
- **Facility Coverage (197 schools):** Pucca Boundary Wall: `140` · Girls Toilets: `195` · Drinking Water: `196` · Library: `171` · Internet: `1` *(1 school fallback record `09220802203` has `null` for boundary/water/library)*

| Block | UDISE Prefix | Schools | COMP | UPS | Students | Teachers | Avg PTR | Block HQ Ref |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **Dadraul** | `092201` | 65 | 27 | 38 | 12,289 | 443 | **27.7** | `27.8264, 79.8677` |
| **Kanth** | `092211` | 64 | 30 | 34 | 11,332 | 314 | **36.1** | `27.8080, 79.7930` |
| **Tilhar** | `092208` | 68 | 31 | 37 | 8,543 | 289 | **29.6** | `27.9790, 79.7350` |
| **Total** | — | **197** | **88** | **109** | **32,164** | **1,046** | **30.7** | — |

## 2. School Categories & Sheet Discrepancies

| Sheet Label | Official Category | Classes | Hindi Name | Practical Transfer Notes |
| :--- | :--- | :--- | :--- | :--- |
| **`COMP`** | Composite School | **1–8** | कम्पोजिट विद्यालय (कक्षा 1–8) | Combined Primary + Upper Primary campus under one headteacher. Verify whether the transfer post is Primary (1–5) or Upper Primary (6–8). |
| **`UPS`** | Upper Primary / JHS | **6–8** | उच्च प्राथमिक विद्यालय (कक्षा 6–8) | Dedicated middle school. Often smaller and quieter. |

### Sheet vs UDISE+ Discrepancies Flagged in Data (4 Schools)
1. **DAD #42 `UPS SHABAJNAGAR` (`09220105804`):** Sheet = `UPS` | UDISE+ = `COMPOSIT SHABAJNAGAR` (classes `6–8`).
2. **TIL #16 `COMP TRILOKPUR` (`09220803806`):** Sheet = `COMP` | UDISE+ = `UPS TRILOKPUR` (classes `6–8`).
3. **TIL #62 `UPS KHANPURA` (`09220810502`):** Sheet = `UPS` | UDISE+ = `COMPOSIT KHANPURA` (classes `1–8`).
4. **TIL #63 `UPS NARSA NAGLA` (`09220811001`):** Sheet = `UPS` | UDISE+ = `COMPOSIT NARSA NAGLA` (classes `1–8`).

## 3. Reading an 11-Digit UDISE Code

Example: **`09-22-01-012-04`** (`DADRAUL COMP DHANAURA`)
- `09` = Uttar Pradesh · `22` = Shahjahanpur · `01` (`Dadraul`) / `11` (`Kanth`) / `08` (`Tilhar`) = Block · `012` = Village/habitation code · `04` = School serial number.

## 4. Cluster (CRC) Tables by Block

Distances are straight-line from Shahjahanpur City Center (`27.8815, 79.9092`); actual road distance is typically `~1.2×–1.3×`.

### Dadraul Block (`092201` — 65 schools, 7 CRCs)
| Cluster / CRC | Total | COMP | UPS | Distance from City Center |
| :--- | ---: | ---: | ---: | :--- |
| **Rai Khera** | 9 | 5 | 4 | 3.0 – 9.8 km (avg **6.5 km**) |
| **Dadraul** | 12 | 6 | 6 | 6.0 – 13.3 km (avg **9.1 km**) |
| **Ghusgawan** | 12 | 5 | 7 | 5.2 – 12.2 km (avg **9.6 km**) |
| **Piproli** | 9 | 2 | 7 | 7.9 – 18.3 km (avg **11.7 km**) |
| **Bamanaua** | 9 | 3 | 6 | 9.6 – 13.7 km (avg **11.8 km**) |
| **Chandapur** | 6 | 3 | 3 | 10.6 – 17.4 km (avg **14.5 km**) |
| **Khiriya Heer** | 8 | 3 | 5 | 13.5 – 19.4 km (avg **16.6 km**) |

### Kanth Block (`092211` — 64 schools, 9 CRCs)
| Cluster / CRC | Total | COMP | UPS | Distance from City Center |
| :--- | ---: | ---: | ---: | :--- |
| **Rawatpur** | 10 | 5 | 5 | 11.4 – 16.7 km (avg **14.1 km**) |
| **Kanth** | 4 | 2 | 2 | 13.7 – 25.5 km (avg **17.5 km**) |
| **Indepur** | 6 | 3 | 3 | 14.7 – 23.5 km (avg **18.4 km**) |
| **Audapur** | 6 | 1 | 5 | 16.9 – 20.0 km (avg **18.5 km**) |
| **Padaicha** | 7 | 4 | 3 | 13.3 – 23.7 km (avg **19.2 km**) |
| **Kaudha** | 9 | 6 | 3 | 16.3 – 22.5 km (avg **19.4 km**) |
| **Bari Khas** | 2 | 1 | 1 | 21.6 – 21.9 km (avg **21.7 km**) |
| **Arua Khanpur** | 13 | 6 | 7 | 15.5 – 24.8 km (avg **21.8 km**) |
| **Kurriya Kalan** | 7 | 2 | 5 | 19.9 – 26.1 km (avg **23.0 km**) |

### Tilhar Block (`092208` — 68 schools, 8 CRCs)
| Cluster / CRC | Total | COMP | UPS | Distance from City Center |
| :--- | ---: | ---: | ---: | :--- |
| **Rajanpur** | 10 | 8 | 2 | 14.7 – 19.7 km (avg **16.8 km**) |
| **Rujwari** | 8 | 2 | 6 | 13.9 – 20.5 km (avg **17.1 km**) |
| **Samghana** | 8 | 2 | 6 | 18.4 – 23.7 km (avg **21.0 km**) |
| **Dhakiya Ragha** | 9 | 4 | 5 | 19.9 – 25.3 km (avg **22.3 km**) |
| **Lakhoha** | 13 | 6 | 7 | 16.9 – 26.1 km (avg **22.5 km**) |
| **Batlaiya** | 7 | 3 | 4 | 21.5 – 25.7 km (avg **23.8 km**) |
| **Chwarkhas** | 10 | 4 | 6 | 24.9 – 31.8 km (avg **27.9 km**) |
| **Tilhar** | 3 | 2 | 1 | 27.1 – 31.4 km (avg **29.3 km**) |

## 5. Key Outliers Across Blocks

- **Closest overall to Shahjahanpur City Center:** `DAD #27 COMP SHAVEGPUR` (`3.02 km`)
  - Kanth closest: `KAN #4 COMP BABAKKARPUR` (`11.39 km`)
  - Tilhar closest: `TIL #65 UPS MOHANPUR` (`13.91 km`)
- **Farthest overall from Shahjahanpur City Center:** `TIL #36 UPS LALPUR BARAGAON` (`31.77 km`)
- **Lowest PTR (lightest load):** `TIL #55 UPS RAMAPUR UPPAR` (`9.5`)
- **Highest PTR (heaviest load):** `KAN #21 COMP DUHIA` (`115.0`)
- **Pins placed at CRC center (`cluster_approx` — verify exact school gate locally):**
  - `DAD #23 COMP RAMPUR` (`Rampur Naveen`, Khiriya Heer CRC)
  - `KAN #21 COMP DUHIA` (Kurriya Kalan CRC)
  - `KAN #64 UPS BABAURI` (Kanth CRC)
  - `TIL #62 UPS KHANPURA` (Rujwari CRC)
