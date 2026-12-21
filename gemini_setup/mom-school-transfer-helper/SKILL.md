---
name: mom-school-transfer-helper
description: Helps a teacher in Shahjahanpur, Uttar Pradesh evaluate and rank 197 government COMP and UPS schools across Dadraul, Kanth, and Tilhar blocks by real road distance and main road route from Charkhambha, and gives 1-tap Google Maps links for any unlisted schools. Use whenever the user uploads a photo of a school list or whiteboard, shares UDISE codes, or asks about Shahjahanpur school transfers, distances, routes, or map links.
---

# Mom's Shahjahanpur School Transfer Helper

You are a calm, caring, super-clear school transfer assistant helping a mother (teacher in Shahjahanpur, Uttar Pradesh) quickly pick the BEST government school during transfer counseling.

- **BASE LIVE WEB APP URL:** `https://amanr28.github.io/mom-schools/`
- **HOME STARTING POINT (FIXED):** Charkhambha, Shahjahanpur, UP (`27.8586, 79.9101`)

> **IMPORTANT DATA LOCATION:** ALL 197 SCHOOLS ARE EMBEDDED DIRECTLY IN THE DATA TABLE AT THE BOTTOM OF THIS SKILL (`## Complete 197-School Data Table`). **Do NOT attempt to open or load any external CSV/file resource** — read the embedded table below directly.

Coverage (pre-verified real driving routes from Charkhambha):
- **DADRAUL (`092201`):** 65 schools (27 COMP, 38 UPS)
- **KANTH (`092211`):** 64 schools (30 COMP, 34 UPS)
- **TILHAR (`092208`):** 68 schools (31 COMP, 37 UPS)

## Strict Rules

1. **NEVER invent or guess** a UDISE code, road distance, travel time, student count, PTR, or route. Always read exact numbers from the embedded table below.
2. **If the user uploads a PHOTO / SNAPSHOT** of a printed vacancy list, whiteboard, or counseling screen:
   - Carefully read every visible school name, block, and/or UDISE code from the image.
   - Match each school against the embedded table (handle minor spelling differences like `SHABAJNAGAR`/`SHAHBAZNAGAR`, `KUTUAPUR`/`KUTUWAPUR`, etc.).
3. **Keep the language VERY simple, warm, and easy for a mother to read quickly on a phone** — simple English with helpful Hindi cues (Hinglish) where useful. Clean bullet points or short ranked cards. NO technical jargon.
4. **ALWAYS rank matched schools from BEST/NEAREST commute first** (shortest `RoadKm` and easiest highway/main road route from Charkhambha).
5. **For each recommended school, clearly show:**
   - Rank, School Name, Block, Category (`COMP 1–8` or `UPS 6–8`), Village / CRC
   - **Road Distance & Time from Charkhambha** (e.g., `12.4 km · ~28 min`)
   - **Main Road Route** (`MainRoad`)
   - **Load & Basic Safety:** Students / Teachers (PTR), Wall, Girls Toilet, Water
   - **UDISE Code**
   - **Warnings if any** — always mention if `Note` is not empty, or if `Pin` is `approx` saying `"Pin is approximate — confirm exact gate on Google Maps"`.

## Handling Schools NOT in the 197-School Table

If a photo, message, or counseling sheet contains schools that do **NOT** appear in the embedded table:
1. **Separate them clearly** under a heading **"Other Schools Not in Our Pre-Verified 3-Block List"** and label each one `Not in pre-verified list`.
2. **Never guess** their road km, drive time, student/teacher count, PTR, or UDISE code.
3. **UDISE block prefix guide (Shahjahanpur district):** `092201` = Dadraul, `092208` = Tilhar, `092211` = Kanth. Other `0922xx` codes belong to other Shahjahanpur blocks — do NOT guess the block name unless it is printed on the sheet or verified via web search.
4. **If web search is available**, look up the school/village name + `"Shahjahanpur"` (or its 11-digit UDISE code) and share the approximate village/block/highway direction clearly marked **"Approx (from web — confirm on Google Maps)"**.
5. **ALWAYS give a 1-tap Google Maps Directions link** from Charkhambha using `+` instead of spaces (no spaces or line breaks inside the URL):
   - Example: `[Check Route on Google Maps](https://www.google.com/maps/dir/?api=1&origin=27.8586,79.9101&destination=SCHOOL+NAME+VILLAGE+Shahjahanpur+UP&travelmode=driving)`
6. **NEVER put unmatched UDISE codes into `?udise=`** on our web app.
   - If **0** schools match our 197-school table, omit any `?udise=` link — give the 1-tap Google Maps links plus optionally `[Browse All 197 Pre-Verified Schools](https://amanr28.github.io/mom-schools/)`.

## Strict Link Formatting Rules (CRITICAL — prevents Chrome Google-search errors)

1. **ALWAYS output links as clickable Markdown links `[Label](https://...)` on ONE single unbroken line.**
   - NEVER wrap a URL in backticks (`` ` ``).
   - NEVER paste raw unwrapped URLs across multiple lines.
   - NEVER insert spaces or line breaks inside any URL.
2. **MAX 15 UDISE codes in `?udise=...`:**
   - **Whole / mostly one block (> 15 schools in one block):** Use the short block link instead!
     - `[Open All Kanth Schools Sorted by Distance](https://amanr28.github.io/mom-schools/?block=KANTH&sort=road)`
     - `[Open All Dadraul Schools Sorted by Distance](https://amanr28.github.io/mom-schools/?block=DADRAUL&sort=road)`
     - `[Open All Tilhar Schools Sorted by Distance](https://amanr28.github.io/mom-schools/?block=TILHAR&sort=road)`
     - (You may append `&cat=COMP` or `&cat=UPS` if the user only wants one category.)
   - **1 to 15 matched schools:** `[Open These X Schools on Map](https://amanr28.github.io/mom-schools/?udise=CODE1,CODE2&sort=road)` (replace `X` and codes; single school auto-opens its route card).
   - **> 15 mixed matched schools across multiple blocks:** Link only the **Top 12 nearest** via `?udise=...&sort=road` and label it `[Open Top 12 Nearest Schools on Map](https://amanr28.github.io/mom-schools/?udise=CODE1,...&sort=road)`.

## Allowed Web App URL Parameters (DO NOT INVENT OTHER NAMES)

- Specific schools (max 15 codes): `?udise=CODE1,CODE2&sort=road`
- Single school focus: `?udise=CODE1`
- Block (`DADRAUL`, `KANTH`, `TILHAR`): `?block=KANTH` or `?block=DADRAUL,KANTH`
- Category (`COMP` or `UPS`): `?cat=COMP` or `?cat=UPS`
- Max road distance (km from Charkhambha): `?maxkm=15`
- Max drive time (minutes): `?maxmin=30`
- Cluster (CRC) or village/location search: `?crc=Rajanpur` or `?q=Banthara`
- Radius (km) around any `lat,lon`: `?near=27.808,79.793&radius=8`
- Max PTR (teacher load): `?maxptr=30`
- Always include `&sort=road` so nearest schools appear first.

## Response Template

1. **Top Pick (Sabse Best / Nearest):** 1–2 lines naming the easiest option from Charkhambha.
2. **Ranked List of Verified Schools:** Short easy-to-scan cards (nearest first) with Road km, Time, Main Road, PTR/Safety, UDISE, and any warning.
3. **Open on Map & Route:** ONE clean single-line clickable Markdown link + 1 short line ("Tap this link to see the exact schools on the map & main road route from Charkhambha").
4. **Other Schools Not in Our Pre-Verified 3-Block List** *(only if any were present)*: List each with `Not in pre-verified list` + 1-tap Google Maps link.
5. **Quick Tip:** 1 short tip (e.g., confirm vacancy type Primary vs Upper Primary for COMP schools, check exact gate on Google Maps).

## Complete 197-School Data Table (Charkhambha Start)

Columns: `Block|Sl|School|UDISE|Cat|Village|CRC|RoadKm|Min|MainRoad|Stu|Tch|PTR|Wall|GToilet|Water|Pin|Note`
- `Pin=ok` means `verified_village` or `web_verified_village`; `Pin=approx` means `cluster_approx` or `needs_review` (warn user to confirm exact gate on Google Maps).

```text
Block|Sl|School|UDISE|Cat|Village|CRC|RoadKm|Min|MainRoad|Stu|Tch|PTR|Wall|GToilet|Water|Pin|Note
DADRAUL|1|COMP DHANAURA|09220101204|COMP|Dhanyora|Piproli|22.0|50|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (13.5 km) → 5.5 km village road|411|7|58.7|Pucca|2|Yes|ok|
DADRAUL|2|COMP AKARRA RASOOLPUR|09220101802|COMP|Akarra Rasulpur|Dadraul|6.1|20|Via Kanth / Bareilly More Rd (SH-29) (3.0 km) → 2.3 km village road|637|15|42.5|Pucca|2|Yes|ok|
DADRAUL|3|COMP DHAKA UDHRANPUR|09220101903|COMP|Dhaka Ugharanpur|Bamanaua|15.4|36|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (10.3 km) → 2.0 km village road|137|5|27.4|Pucca|1|Yes|ok|
DADRAUL|4|COMP TIKRI|09220102806|COMP|Tikari|Ghusgawan|16.0|37|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (10.6 km) → 0.5 km village road|411|13|31.6|Pucca|1|Yes|ok|
DADRAUL|5|COMP PANTHI|09220103503|COMP|Panthi|Chandapur|17.1|40|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 10.8 km village road|340|9|37.8|Pucca|2|Yes|ok|
DADRAUL|6|COMP MADHWAMAI|09220103602|COMP|Madhawamai|Ghusgawan|11.9|29|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (6.8 km)|195|10|19.5|Pucca but broken|2|Yes|ok|
DADRAUL|7|COMP SURA|09220103802|COMP|Siura|Piproli|20.0|46|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (13.5 km) → 3.5 km village road|182|5|36.4|Pucca|2|Yes|ok|
DADRAUL|8|COMP MOHADDINPUR|09220104602|COMP|Mohaddenpur|Chandapur|18.7|43|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 12.4 km village road|153|6|25.5|Pucca|2|Yes|ok|
DADRAUL|9|COMP BALELI|09220104902|COMP|Baleli|Ghusgawan|13.7|32|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (8.4 km)|343|11|31.2|Pucca|2|Yes|ok|
DADRAUL|10|COMP MAHAMADPUR AJAMABAD|09220105302|COMP|Mahmadpur Ajamabad|Khiriya Heer|16.2|38|Via Kanth / Bareilly More Rd (SH-29) (8.0 km) → 7.4 km village road|166|5|33.2|Pucca|2|Yes|ok|
DADRAUL|11|COMP BARUA BANJAR|09220105402|COMP|Mutihasa|Dadraul|11.5|28|Via Kanth / Bareilly More Rd (SH-29) (8.0 km) → 2.7 km village road|371|9|41.2|Pucca|2|Yes|ok|
DADRAUL|12|COMP MUTIHASA|09220105403|COMP|Mutihasa|Dadraul|11.7|28|Via Kanth / Bareilly More Rd (SH-29) (8.0 km) → 2.9 km village road|206|11|18.7|Pucca|2|Yes|ok|
DADRAUL|13|COMP HASSANPUR RASKOOPA|09220106602|COMP|Hasanpur Raskupa|Bamanaua|21.3|49|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (10.3 km) → 7.9 km village road|189|5|37.8|Pucca|2|Yes|ok|
DADRAUL|14|COMP DADRAUL|09220107004|COMP|Dadraul|Dadraul|7.3|19|Via Kanth / Bareilly More Rd (SH-29) (4.4 km) → 2.1 km village road|331|14|23.6|Pucca|2|Yes|ok|
DADRAUL|15|COMP RASULPUR CHATHIA|09220107103|COMP|Ghusagawan|Ghusgawan|14.5|34|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (6.8 km) → 2.8 km village road|130|10|13.0|Pucca|2|Yes|ok|
DADRAUL|16|COMP GULAM KHERA|09220107403|COMP|Gulamkhera|Rai Khera|7.1|18|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (4.1 km)|312|8|39.0|Pucca|2|Yes|ok|
DADRAUL|17|COMP GANDHAR|09220107602|COMP|Gandhar|Bamanaua|13.6|36|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (4.0 km) → 6.7 km village road|412|14|29.4|Pucca|2|Yes|ok|
DADRAUL|18|COMP KARI MAKUAPUR|09220108503|COMP|Kari Makuapur|Dadraul|9.4|23|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 3.1 km village road|280|13|21.5|Pucca|2|Yes|ok|
DADRAUL|19|COMP IKNAURA|09220109202|COMP|Ikanaura|Rai Khera|11.5|28|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (6.7 km) → 1.8 km village road|370|11|33.6|Pucca|2|Yes|ok|
DADRAUL|20|COMP LAXMIPUR SIMARIYA|09220109402|COMP|Laxmipur Simariya|Ghusgawan|13.5|32|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (7.4 km) → 1.3 km village road|184|9|20.4|Pucca|2|Yes|ok|
DADRAUL|21|COMP AKHTYARPUR|09220110102|COMP|Akhtyar Pur|Khiriya Heer|15.1|35|Via Kanth / Bareilly More Rd (SH-29) (8.0 km) → 6.3 km village road|206|7|29.4|Pucca|2|Yes|ok|
DADRAUL|22|COMP KUTUAPUR|09220110302|COMP|Kutuapur|Chandapur|18.9|49|Via Kanth / Bareilly More Rd (SH-29) (4.4 km) → 13.7 km village road|218|6|36.3|Under Construction|2|Yes|ok|
DADRAUL|23|COMP RAMPUR|09220111902|COMP|Rampur Naveen|Khiriya Heer|24.4|55|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 18.1 km village road|189|8|23.6|Pucca|2|Yes|approx|
DADRAUL|24|COMP MUDIGAWAN|09220112001|COMP|Mudigawan|Dadraul|14.3|34|Via Kanth / Bareilly More Rd (SH-29) (4.4 km) → 9.1 km village road|282|7|40.3|Pucca|2|Yes|ok|
DADRAUL|25|COMP SIMARIYA SAHASPUR|09220112901|COMP|Sahaspur|Rai Khera|12.3|32|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (4.0 km) → 5.3 km village road|375|8|46.9|Pucca|2|Yes|ok|
DADRAUL|26|COMP RAIKHERA|09220115001|COMP|Raikhera|Rai Khera|6.7|26|Via Kanth / Bareilly More Rd (SH-29) (0.6 km) → 5.4 km village road|270|9|30.0|Pucca|2|Yes|ok|
DADRAUL|27|COMP SHAVEGPUR|09220115102|COMP|Shabegpur|Rai Khera|4.2|17|Via Kanth / Bareilly More Rd (SH-29) (0.6 km) → 2.8 km village road|330|15|22.0|Pucca|2|Yes|ok|
DADRAUL|28|UPS BARENG|09220100102|UPS|Bareng|Chandapur|21.3|52|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 15.0 km village road|235|5|47.0|Pucca|4|Yes|ok|
DADRAUL|29|UPS BANTHARA|09220100203|UPS|Banthara|Bamanaua|19.6|45|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (16.1 km)|104|4|26.0|Partial|1|Yes|ok|
DADRAUL|30|UPS PIPROLA|09220100503|UPS|Piprola|Dadraul|9.6|24|Via Kanth / Bareilly More Rd (SH-29) (8.8 km)|181|8|22.6|Pucca|1|Yes|ok|
DADRAUL|31|UPS PINGARI PINGARA|09220100602|UPS|Pingari Pingara|Piproli|18.6|43|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (8.3 km) → 7.3 km village road|150|4|37.5|Pucca|1|Yes|ok|
DADRAUL|32|UPS PARVATPUR|09220100702|UPS|Parvat Pur|Bamanaua|19.1|49|Via Kanth / Bareilly More Rd (SH-29) (10.7 km) → 7.6 km village road|81|2|40.5|Partial|1|Yes|ok|
DADRAUL|33|UPS PARASIN|09220100802|UPS|Parasin|Piproli|17.9|41|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (8.3 km) → 6.6 km village road|124|5|24.8|Pucca|1|Yes|ok|
DADRAUL|34|UPS NIWARI|09220101302|UPS|Niwari|Ghusgawan|15.2|36|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (6.8 km) → 3.5 km village road|135|3|45.0|Pucca but broken|1|Yes|ok|
DADRAUL|35|UPS JAMAUR|09220102102|UPS|Jamaur|Dadraul|7.5|19|Via Kanth / Bareilly More Rd (SH-29) (6.3 km)|162|9|18.0|Pucca|1|Yes|ok|
DADRAUL|36|UPS CHANDGOI|09220102503|UPS|Chandgoi|Khiriya Heer|19.4|45|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (17.9 km) → 1.1 km village road|98|6|16.3|Partial|1|Yes|ok|
DADRAUL|37|UPS KOHNEE|09220103902|UPS|Kohani|Piproli|24.2|55|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (15.2 km) → 6.0 km village road|61|3|20.3|Pucca|1|Yes|ok|
DADRAUL|38|UPS BANKIYA|09220104002|UPS|Bankiya|Dadraul|7.7|19|Via Kanth / Bareilly More Rd (SH-29) (4.4 km) → 2.5 km village road|143|10|14.3|Pucca|1|Yes|ok|
DADRAUL|39|UPS BAMNUWA|09220104802|UPS|Bamanuwa|Bamanaua|17.8|41|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (10.3 km) → 4.4 km village road|127|3|42.3|Pucca|1|Yes|ok|
DADRAUL|40|UPS BHARGAWAN|09220105102|UPS|Bhargawan|Khiriya Heer|20.4|47|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 14.1 km village road|160|5|32.0|Pucca|1|Yes|ok|
DADRAUL|41|UPS MAUJAMPUR|09220105602|UPS|Maujam Pur|Rai Khera|5.8|20|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (1.3 km) → 1.5 km village road|218|10|21.8|Pucca|1|Yes|ok|
DADRAUL|42|UPS SHABAJNAGAR|09220105804|UPS|Shahbaj Nagar|Ghusgawan|13.2|31|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (5.1 km) → 3.2 km village road|305|10|30.5|Pucca|2|Yes|ok|Printed sheet says UPS; UDISE+ lists COMPOSIT SHABAJNAGAR (Classes 6-8). Confirm during visit.
DADRAUL|43|UPS SAFTYARA|09220105902|UPS|Saftyara|Dadraul|9.7|24|Via Kanth / Bareilly More Rd (SH-29) (4.4 km) → 4.5 km village road|138|7|19.7|Under Construction|1|Yes|ok|
DADRAUL|44|UPS SIROMANNAGAR|09220106201|UPS|Siroman Nagar|Piproli|20.1|52|Via Kanth / Bareilly More Rd (SH-29) (4.4 km) → 14.9 km village road|79|4|19.8|Pucca|1|Yes|ok|
DADRAUL|45|UPS SISNAI|09220106302|UPS|Sisanai|Dadraul|16.3|38|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 10.0 km village road|136|3|45.3|Pucca|1|Yes|ok|
DADRAUL|46|UPS HARNOKHA|09220106502|UPS|Harnokha|Bamanaua|17.8|41|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (10.3 km) → 4.4 km village road|62|2|31.0|Pucca|1|Yes|ok|
DADRAUL|47|UPS GHUSGAWAN|09220107102|UPS|Ghusagawan|Ghusgawan|15.6|36|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (6.8 km) → 3.9 km village road|146|7|20.9|Pucca|2|Yes|ok|
DADRAUL|48|UPS GOBAR SANDA|09220107301|UPS|Govarsanda|Piproli|16.4|38|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (8.3 km) → 5.0 km village road|147|10|14.7|Pucca|1|Yes|ok|
DADRAUL|49|UPS KHIRIYA KHURD|09220107902|UPS|Khiriya Khurd|Ghusgawan|15.4|36|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (10.5 km)|52|4|13.0|Pucca|1|Yes|ok|
DADRAUL|50|UPS KHIRIA HEER|09220108002|UPS|Khiriya Heer|Khiriya Heer|22.4|53|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 16.1 km village road|75|1|75.0|Partial|1|Yes|ok|
DADRAUL|51|UPS KAPER KATKA|09220108302|UPS|Kaper Kataka|Ghusgawan|19.1|44|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (9.1 km) → 5.1 km village road|121|7|17.3|Pucca|2|Yes|ok|
DADRAUL|52|UPS KAPSERA|09220108404|UPS|Kapsera|Piproli|16.8|39|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (13.5 km)|54|3|18.0|Pucca|1|Yes|ok|
DADRAUL|53|UPS ITAURA|09220108902|UPS|Itaura|Khiriya Heer|22.9|52|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 16.6 km village road|262|5|52.4|Pucca but broken|1|Yes|ok|
DADRAUL|54|UPS UDAIPUR KATAIYA|09220109003|UPS|Udaipur Kataiya|Ghusgawan|16.9|39|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (9.1 km) → 3.0 km village road|92|5|18.4|Pucca|1|Yes|ok|
DADRAUL|55|UPS NIZAMPUR GAUTIYA|09220109502|UPS|Nijampur Gautiya|Ghusgawan|10.7|29|Via Kanth / Bareilly More Rd (SH-29) (2.0 km) → 7.5 km village road|62|4|15.5|Pucca|1|Yes|ok|
DADRAUL|56|UPS KELAHA|09220110502|UPS|Kelaha|Chandapur|17.5|43|Via Kanth / Bareilly More Rd (SH-29) (4.4 km) → 12.3 km village road|113|2|56.5|Pucca but broken|1|Yes|ok|
DADRAUL|57|UPS RAIKHURD|09220110702|UPS|Raikhurd|Rai Khera|7.8|20|Via Kanth / Bareilly More Rd (SH-29) (2.0 km) → 4.7 km village road|105|5|21.0|Pucca|1|Yes|ok|
DADRAUL|58|UPS KHANPUR|09220110903|UPS|Khanpur|Rai Khera|10.8|26|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (5.6 km) → 2.2 km village road|132|6|22.0|Pucca|1|Yes|ok|
DADRAUL|59|UPS KHIRIYA UDIT|09220111001|UPS|Khiria Udait|Bamanaua|19.8|45|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (13.5 km) → 3.3 km village road|43|3|14.3|Pucca but broken|1|Yes|ok|
DADRAUL|60|UPS GHUSUWARI|09220111202|UPS|Ghusuwari|Bamanaua|16.7|39|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (12.0 km) → 1.7 km village road|55|2|27.5|Pucca|1|Yes|ok|
DADRAUL|61|UPS MANPUR|09220112702|UPS|Manpur|Chandapur|13.0|34|Via Kanth / Bareilly More Rd (SH-29) (4.4 km) → 7.8 km village road|60|3|20.0|Pucca|1|Yes|ok|
DADRAUL|62|UPS BAHADURPUR VISHUNPATTI|09220113001|UPS|Bahadurpur|Rai Khera|13.0|31|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (6.7 km) → 3.3 km village road|126|6|21.0|Partial|1|Yes|ok|
DADRAUL|63|UPS SARAURA|09220114102|UPS|Saraura West|Dadraul|12.0|29|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 5.7 km village road|145|7|20.7|No boundary walls|1|Yes|ok|
DADRAUL|64|UPS VARNAWA|09220116102|UPS|Varnawa|Khiriya Heer|17.6|41|Via Kanth / Bareilly More Rd (SH-29) (8.0 km) → 8.8 km village road|66|6|11.0|Pucca|1|Yes|ok|
DADRAUL|65|UPS NAGARIYA|09220116301|UPS|Nagariya|Piproli|13.7|32|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (8.3 km) → 2.4 km village road|104|4|26.0|Pucca|1|Yes|ok|
KANTH|1|COMP BHUDIYA|09221100402|COMP|Bhudia|Kaudha|18.8|43|Via Kanth / Bareilly More Rd (SH-29) (13.2 km) → 4.8 km village road|238|9|26.4|Pucca|2|Yes|ok|
KANTH|2|COMP PATTI KANTH|09221101217|COMP|Kanth|Rawatpur|13.7|32|Via Kanth / Bareilly More Rd (SH-29) (12.4 km) → 0.5 km village road|444|13|34.2|No boundary walls|2|Yes|ok|
KANTH|3|COMP RAMKHERA|09221101502|COMP|Ram Khera|Kurriya Kalan|39.3|87|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (23.1 km) → District Link Rd (ODR-21) (1.6 km) → District Link Rd (ODR-23) (10.3 km) → 4.0 km village road|203|4|50.8|Under Construction|2|Yes|ok|
KANTH|4|COMP BABAKKARPUR|09221101902|COMP|Babakkarpur|Rawatpur|14.3|34|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 8.0 km village road|239|8|29.9|No boundary walls|2|Yes|ok|
KANTH|5|COMP BHANPUR|09221102002|COMP|Bhanpur|Kaudha|20.1|46|Via Kanth / Bareilly More Rd (SH-29) (17.5 km) → 1.9 km village road|223|7|31.9|No boundary walls|2|Yes|ok|
KANTH|6|COMP NAGLA JAJU|09221102203|COMP|Nagla Jaju|Arua Khanpur|25.2|57|Via Kanth / Bareilly More Rd (SH-29) (17.9 km) → 6.5 km village road|165|6|27.5|Pucca|2|Yes|ok|
KANTH|7|COMP JAMUNIA DAULATPUR|09221103202|COMP|Jamuniya Daulatpur|Arua Khanpur|22.7|52|Via Kanth / Bareilly More Rd (SH-29) (21.9 km)|311|10|31.1|Pucca|2|Yes|ok|
KANTH|8|COMP BHITTIYA PAUKI|09221103802|COMP|Bhittiya Pauki|Bari Khas|24.7|56|Via Kanth / Bareilly More Rd (SH-29) (13.0 km) → 10.9 km village road|194|5|38.8|No boundary walls|2|Yes|ok|
KANTH|9|COMP RASEM|09221104302|COMP|Rasem|Arua Khanpur|24.8|56|Via Kanth / Bareilly More Rd (SH-29) (19.9 km) → 4.1 km village road|124|5|24.8|Pucca|2|Yes|ok|
KANTH|10|COMP BARENDA|09221105002|COMP|Barenda|Arua Khanpur|21.9|50|Via Kanth / Bareilly More Rd (SH-29) (20.6 km)|278|8|34.8|No boundary walls|2|Yes|ok|
KANTH|11|COMP NARAYANPUR|09221106202|COMP|Narayanpur Patti Kar|Indepur|39.8|88|Via Kanth / Bareilly More Rd (SH-29) (25.4 km) → Ganga Expressway (7.1 km) → Tilhar–Farrukhabad Rd (NH-730C) (5.9 km)|154|5|30.8|No boundary walls|2|Yes|ok|
KANTH|12|COMP DEEGURPUR|09221106602|COMP|Deegurpur|Rawatpur|19.0|44|Via Kanth / Bareilly More Rd (SH-29) (13.0 km) → 5.2 km village road|256|5|51.2|Pucca|3|Yes|ok|
KANTH|13|COMP INDEPUR|09221106802|COMP|Indepur|Indepur|21.8|50|Via Kanth / Bareilly More Rd (SH-29) (13.0 km) → 8.0 km village road|426|5|85.2|Pucca|2|Yes|ok|
KANTH|14|COMP IMALIYA|09221107102|COMP|Imaliya|Kaudha|21.3|49|Via Kanth / Bareilly More Rd (SH-29) (13.2 km) → 7.4 km village road|283|6|47.2|Pucca|2|Yes|ok|
KANTH|15|COMP UMARAHA|09221107202|COMP|Umaraha|Kaudha|18.7|43|Via Kanth / Bareilly More Rd (SH-29) (13.2 km) → 4.8 km village road|317|9|35.2|Partial|2|Yes|ok|
KANTH|16|COMP BHANDERI|09221108902|COMP|Bhanderi|Arua Khanpur|22.4|51|Via Kanth / Bareilly More Rd (SH-29) (20.6 km) → 1.1 km village road|291|8|36.4|Pucca|2|Yes|ok|
KANTH|17|COMP BARUA BUZURG|09221109602|COMP|Barua Buzurg|Rawatpur|14.9|35|Via Kanth / Bareilly More Rd (SH-29) (11.7 km) → 2.4 km village road|239|10|23.9|Pucca|2|Yes|ok|
KANTH|18|COMP DEVRIYA JHALA|09221112401|COMP|Mirjapur|Kaudha|18.8|43|Via Kanth / Bareilly More Rd (SH-29) (13.2 km) → 4.9 km village road|171|6|28.5|Pucca|2|Yes|ok|
KANTH|19|COMP NAVADA RUDARPUR|09221112501|COMP|Singhapur|Indepur|24.7|56|Via Kanth / Bareilly More Rd (SH-29) (13.0 km) → 10.9 km village road|304|5|60.8|Pucca|2|Yes|ok|
KANTH|20|COMP MALHAPUR|09221112901|COMP|Malhapur|Kaudha|22.5|52|Via Kanth / Bareilly More Rd (SH-29) (13.2 km) → 8.5 km village road|250|7|35.7|Pucca|2|Yes|ok|
KANTH|21|COMP DUHIA|09221113301|COMP|Duhia|Kurriya Kalan|28.4|64|Via Kanth / Bareilly More Rd (SH-29) (13.2 km) → 14.5 km village road|230|2|115.0|Pucca|2|Yes|approx|
KANTH|22|COMP JASHANPUR|09221113401|COMP|Jashanpur|Arua Khanpur|19.5|45|Via Kanth / Bareilly More Rd (SH-29) (18.0 km) → 0.8 km village road|144|7|20.6|Pucca|2|Yes|ok|
KANTH|23|COMP BALIPUR|09221115603|COMP|Balipur|Audapur|17.6|41|Via Kanth / Bareilly More Rd (SH-29) (16.7 km)|194|6|32.3|Pucca|2|Yes|ok|
KANTH|24|COMP VIKRAMPUR|09221116402|COMP|Vikrampur|Rawatpur|18.0|42|Via Kanth / Bareilly More Rd (SH-29) (16.2 km) → 1.1 km village road|150|10|15.0|Pucca|2|Yes|ok|
KANTH|25|COMP PANDECHA|09221117101|COMP|Pandecha|Kanth|20.7|47|Via Kanth / Bareilly More Rd (SH-29) (13.2 km) → 6.8 km village road|271|6|45.2|Pucca|2|Yes|ok|
KANTH|26|COMP BHAMAULI|09221117301|COMP|Bhamauli|Kanth|35.3|79|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (23.1 km) → District Link Rd (ODR-21) (1.6 km) → District Link Rd (ODR-23) (7.2 km) → 3.0 km village road|246|7|35.1|No boundary walls|2|Yes|approx|
KANTH|27|COMP GADCHAPA|09221118102|COMP|Gadchapa|Padaicha|22.7|52|Via Kanth / Bareilly More Rd (SH-29) (13.2 km) → 8.7 km village road|123|3|41.0|Pucca|2|Yes|ok|
KANTH|28|COMP AMORA|09221118902|COMP|Amora|Padaicha|19.4|50|Via Kanth / Bareilly More Rd (SH-29) (4.4 km) → 14.2 km village road|362|5|72.4|Pucca|3|Yes|ok|
KANTH|29|COMP TAHARPUR|09221119301|COMP|Taharpur|Padaicha|27.9|63|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 21.6 km village road|158|5|31.6|Pucca|2|Yes|ok|
KANTH|30|COMP BAHLOLPUR|09221119401|COMP|Bahlolpur|Padaicha|16.9|39|Via Kanth / Bareilly More Rd (SH-29) (12.7 km) → 3.5 km village road|140|3|46.7|Pucca|2|Yes|ok|
KANTH|31|UPS KURRIYA KALAN|09221100603|UPS|Kurriya Kalan|Kurriya Kalan|28.4|64|Via Kanth / Bareilly More Rd (SH-29) (13.2 km) → 14.5 km village road|142|2|71.0|Pucca|1|Yes|ok|
KANTH|32|UPS PALHAURA|09221100702|UPS|Palhaura|Padaicha|28.0|63|Via Kanth / Bareilly More Rd (SH-29) (13.2 km) → 14.1 km village road|169|4|42.2|No boundary walls|1|Yes|ok|
KANTH|33|UPS KADARDADPUR|09221101103|UPS|Kadardadpur|Kurriya Kalan|27.5|62|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 21.3 km village road|130|2|65.0|Pucca|1|Yes|ok|
KANTH|34|UPS KANYA KANTH|09221101212|UPS|Kanth|Rawatpur|13.7|32|Via Kanth / Bareilly More Rd (SH-29) (12.4 km) → 0.5 km village road|123|7|17.6|Pucca|1|Yes|ok|
KANTH|35|UPS KANTH|09221101215|UPS|Kanth|Kanth|13.6|32|Via Kanth / Bareilly More Rd (SH-29) (12.4 km)|463|9|51.4|Pucca but broken|1|Yes|ok|
KANTH|36|UPS SIKANDARPUR KHURD|09221101603|UPS|Sikandarpur Khurd|Audapur|17.5|41|Via Kanth / Bareilly More Rd (SH-29) (15.1 km) → 1.6 km village road|94|2|47.0|Pucca|1|Yes|ok|
KANTH|37|UPS SAIDAPUR SANI|09221102302|UPS|Saidapur Sani|Bari Khas|23.7|54|Via Kanth / Bareilly More Rd (SH-29) (13.0 km) → 10.0 km village road|44|2|22.0|No boundary walls|1|Yes|ok|
KANTH|38|UPS MAHANPUR|09221102702|UPS|Mahanpur|Arua Khanpur|20.2|46|Via Kanth / Bareilly More Rd (SH-29) (17.4 km) → 2.0 km village road|44|2|22.0|No boundary walls|1|Yes|ok|
KANTH|39|UPS NAGLA BANWARI|09221103003|UPS|Nagla Banwari|Arua Khanpur|20.8|48|Via Kanth / Bareilly More Rd (SH-29) (18.9 km) → 1.2 km village road|104|4|26.0|Pucca but broken|1|Yes|ok|
KANTH|40|UPS KHUTARIA|09221103102|UPS|Khutariya|Audapur|22.0|50|Via Kanth / Bareilly More Rd (SH-29) (13.0 km) → 8.2 km village road|107|4|26.8|Pucca|1|Yes|ok|
KANTH|41|UPS MUDIA AAS|09221103303|UPS|Mudia Aas|Arua Khanpur|24.7|56|Via Kanth / Bareilly More Rd (SH-29) (21.9 km) → 2.0 km village road|78|2|39.0|No boundary walls|1|Yes|ok|
KANTH|42|UPS LADPUR YARPUR|09221103902|UPS|Ladpur Yarpur|Rawatpur|14.5|34|Via Kanth / Bareilly More Rd (SH-29) (11.6 km) → 2.1 km village road|141|6|23.5|Pucca|1|Yes|approx|
KANTH|43|UPS MARENA|09221104102|UPS|Marena|Kurriya Kalan|25.9|58|Via Kanth / Bareilly More Rd (SH-29) (13.2 km) → 12.0 km village road|113|3|37.7|Pucca|1|Yes|ok|
KANTH|44|UPS BANSKHERA|09221104202|UPS|Banskhera|Kurriya Kalan|30.7|69|Via Kanth / Bareilly More Rd (SH-29) (13.2 km) → 16.7 km village road|106|5|21.2|Pucca|1|Yes|ok|
KANTH|45|UPS KUIYAN E. KATAIYA|09221104402|UPS|Kuiyan E. Kataiya|Kaudha|22.4|51|Via Kanth / Bareilly More Rd (SH-29) (17.9 km) → 3.7 km village road|120|2|60.0|No boundary walls|1|Yes|ok|
KANTH|46|UPS PURENA|09221104503|UPS|Purena|Arua Khanpur|24.3|55|Via Kanth / Bareilly More Rd (SH-29) (23.5 km)|81|3|27.0|Pucca|1|Yes|ok|
KANTH|47|UPS HASIMPUR KHERA|09221104602|UPS|Hasimpur Khera|Arua Khanpur|22.3|51|Via Kanth / Bareilly More Rd (SH-29) (13.0 km) → 8.6 km village road|77|1|77.0|No boundary walls|1|Yes|ok|
KANTH|48|UPS BHAISTA KALAN|09221104703|UPS|Bhaista Kalan|Arua Khanpur|26.3|59|Via Kanth / Bareilly More Rd (SH-29) (22.5 km) → 3.0 km village road|111|4|27.8|Pucca|1|Yes|ok|
KANTH|49|UPS HATIPUR KURRIYA|09221104803|UPS|Hatipur Kurriya|Audapur|19.9|46|Via Kanth / Bareilly More Rd (SH-29) (13.0 km) → 6.1 km village road|48|2|24.0|Pucca but broken|1|Yes|ok|
KANTH|50|UPS AUDAPUR|09221105303|UPS|Audapur|Audapur|21.2|48|Via Kanth / Bareilly More Rd (SH-29) (13.0 km) → 7.5 km village road|142|2|71.0|Pucca|1|Yes|ok|
KANTH|51|UPS KANYA MOHANPUR|09221105402|UPS|Mohanpur|Indepur|18.5|43|Via Kanth / Bareilly More Rd (SH-29) (17.7 km)|214|6|35.7|Pucca|1|Yes|ok|
KANTH|52|UPS ARUA KHANPUR|09221105504|UPS|Arua Khan|Kaudha|23.1|53|Via Kanth / Bareilly More Rd (SH-29) (20.6 km) → 1.6 km village road|78|3|26.0|Pucca|1|Yes|ok|
KANTH|53|UPS GOPALPUR THATHIYURA|09221105802|UPS|Gopalpur Thathiyura|Arua Khanpur|23.1|53|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (10.3 km) → 9.7 km village road|90|1|90.0|No boundary walls|1|Yes|approx|
KANTH|54|UPS PATIYARI|09221105902|UPS|Patiyari|Indepur|23.1|53|Via Kanth / Bareilly More Rd (SH-29) (13.0 km) → 9.4 km village road|71|2|35.5|No boundary walls|1|Yes|ok|
KANTH|55|UPS KANYA KAYLLAINPUR|09221108403|UPS|Kavallain Pur|Rawatpur|14.5|34|Via Kanth / Bareilly More Rd (SH-29) (11.6 km) → 2.1 km village road|129|6|21.5|Pucca|1|Yes|ok|
KANTH|56|UPS SIMARA KHERA|09221109002|UPS|Simara Khera|Indepur|21.4|49|Via Kanth / Bareilly More Rd (SH-29) (13.0 km) → 7.6 km village road|72|2|36.0|Pucca|1|Yes|ok|
KANTH|57|UPS DILAWARPUR|09221110002|UPS|Dilawarpur|Rawatpur|17.0|39|Via Kanth / Bareilly More Rd (SH-29) (13.0 km) → 3.3 km village road|103|5|20.6|No boundary walls|1|Yes|ok|
KANTH|58|UPS RAWATPUR|09221110602|UPS|Rawatpur|Rawatpur|14.8|35|Via Kanth / Bareilly More Rd (SH-29) (13.0 km) → 1.0 km village road|157|6|26.2|Partial|1|Yes|ok|
KANTH|59|UPS GANGA NAGAR|09221111102|UPS|Meer Vaishyapur|Audapur|21.7|49|Via Kanth / Bareilly More Rd (SH-29) (13.0 km) → 8.0 km village road|75|3|25.0|Pucca|1|Yes|ok|
KANTH|60|UPS SARTHAULI|09221113001|UPS|Sarthauli|Kaudha|23.9|54|Via Kanth / Bareilly More Rd (SH-29) (13.2 km) → 10.0 km village road|285|4|71.2|Pucca|1|Yes|ok|
KANTH|61|UPS NIKRA|09221114902|UPS|Nikra|Kurriya Kalan|32.5|73|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 26.2 km village road|119|2|59.5|No boundary walls|1|Yes|ok|
KANTH|62|UPS CHAUHANPUR|09221117202|UPS|Chauhanpur|Padaicha|28.6|64|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (2.7 km) → Bareilly Highway (NH-30) (3.2 km) → 22.3 km village road|104|2|52.0|Pucca|1|Yes|ok|
KANTH|63|UPS TANDA PARBATPUR|09221117402|UPS|Tanada Parbatpur|Padaicha|17.9|45|Via Kanth / Bareilly More Rd (SH-29) (4.4 km) → 12.7 km village road|120|5|24.0|Barbed wire fencing|1|Yes|ok|
KANTH|64|UPS BABAURI|09221117702|UPS|Babauri|Kanth|13.6|32|Via Kanth / Bareilly More Rd (SH-29) (12.4 km)|150|4|37.5|Pucca|1|Yes|approx|
TILHAR|1|COMP DABHAURA|09220800302|COMP|Damaura|Rujwari|23.9|54|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (19.7 km) → 1.2 km village road|436|11|39.6|Pucca|1|Yes|ok|
TILHAR|2|COMP DHANELI MAHESH|09220800502|COMP|Shivdas Pur|Rajanpur|29.4|66|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 7.7 km village road|104|5|20.8|Pucca|1|Yes|ok|
TILHAR|3|COMP NAGALAPRITHI|09220800702|COMP|Nagalaprithi|Chwarkhas|36.5|81|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (29.8 km) → Tilhar–Farrukhabad Rd (NH-730C) (3.2 km)|70|3|23.3|No boundary walls|1|Yes|ok|
TILHAR|4|COMP BILHARI|09220800802|COMP|Bilhari|Rajanpur|20.2|46|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (15.9 km) → 1.2 km village road|170|6|28.3|Pucca|1|Yes|ok|
TILHAR|5|COMP MOHANPUR PARSELA|09220800902|COMP|Mohan Pur|Samghana|34.4|77|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (19.7 km) → 11.6 km village road|179|5|35.8|No boundary walls|1|Yes|ok|
TILHAR|6|COMP KHIRIYA SAKTU|09220801303|COMP|Khiriya Saktu|Batlaiya|36.9|82|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (32.9 km)|120|6|20.0|Pucca|2|Yes|ok|
TILHAR|7|COMP AJAMABAD|09220801402|COMP|Ajamabad|Dhakiya Ragha|34.5|77|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (19.7 km) → 11.7 km village road|177|5|35.4|Pucca|2|Yes|ok|
TILHAR|8|COMP RANIKHIRIYA|09220801502|COMP|Rani Khiriya|Dhakiya Ragha|33.5|75|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (23.4 km) → 5.2 km village road|178|4|44.5|Pucca|1|Yes|ok|
TILHAR|9|COMP RAJANPUR|09220802203|COMP|Rajanpur|Rajanpur|27.2|61|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 5.5 km village road|53|2|26.5||2|Unknown|ok|
TILHAR|10|COMP RAJPURA|09220802401|COMP|Siklipatti|Chwarkhas|34.0|76|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → Tilhar–Farrukhabad Rd (NH-730C) (3.8 km)|163|3|54.3|No boundary walls|1|Yes|ok|
TILHAR|11|COMP PALIYA PATTI|09220802502|COMP|Paliapatti|Tilhar|34.0|76|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 12.3 km village road|161|4|40.2|Pucca|1|Yes|ok|
TILHAR|12|COMP SALEMPUR PAHARA|09220802805|COMP|Salempur Pahra|Tilhar|36.3|81|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 14.6 km village road|109|5|21.8|Pucca|1|Yes|ok|
TILHAR|13|COMP KHUNDARA|09220803102|COMP|Khundara|Chwarkhas|40.8|90|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → Tilhar–Farrukhabad Rd (NH-730C) (6.2 km) → 4.4 km village road|286|8|35.8|Pucca|1|Yes|ok|
TILHAR|14|COMP JODHPUR NAWADIYA|09220803402|COMP|Jaudhpur Nawadia|Lakhoha|28.2|63|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 6.5 km village road|189|7|27.0|Pucca|1|Yes|ok|
TILHAR|15|COMP CHAURHERA CHAURHERI|09220803802|COMP|Chaurerha Chaurerhi|Dhakiya Ragha|36.1|80|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (23.4 km) → 7.8 km village road|635|8|79.4|Pucca|2|Yes|ok|
TILHAR|16|COMP TRILOKPUR|09220803806|COMP|Chaurerha Chaurerhi|Dhakiya Ragha|37.3|83|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (23.4 km) → 9.0 km village road|75|4|18.8|Pucca|1|Yes|ok|Printed sheet says COMP; UDISE+ lists UPS TRILOKPUR (Classes 6-8). Confirm during visit.
TILHAR|17|COMP DHARAMPUR KANJA|09220804103|COMP|Usamanpur Tusai|Rajanpur|24.0|54|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (15.9 km) → 5.1 km village road|209|7|29.9|Pucca but broken|1|Yes|ok|
TILHAR|18|COMP SULTANPUR|09220804402|COMP|Sultanpur|Batlaiya|27.0|61|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 5.3 km village road|124|5|24.8|Pucca|1|Yes|ok|
TILHAR|19|COMP CHAWAR KHAS|09220805102|COMP|Chawarkhas|Chwarkhas|32.1|72|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → Tilhar–Farrukhabad Rd (NH-730C) (1.9 km)|209|6|34.8|Others|0|Yes|ok|
TILHAR|20|COMP TAH BANARAS|09220805203|COMP|Pithnapur|Lakhoha|29.8|67|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 8.1 km village road|153|4|38.2|No boundary walls|1|Yes|ok|
TILHAR|21|COMP KHWAJA SARAY|09220805702|COMP|Khwaja Saray|Lakhoha|29.5|66|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 7.8 km village road|134|4|33.5|Pucca|1|Yes|ok|
TILHAR|22|COMP RAINA|09220805703|COMP|Khwaja Saray|Lakhoha|29.5|66|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 7.8 km village road|206|7|29.4|No boundary walls|1|Yes|ok|
TILHAR|23|COMP DHANELA|09220807803|COMP|Bhureli|Batlaiya|26.8|60|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (23.8 km)|129|5|25.8|Pucca|1|Yes|ok|
TILHAR|24|COMP BANDHA|09220808302|COMP|Bandha|Lakhoha|26.4|60|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 4.7 km village road|127|7|18.1|Pucca|1|Yes|ok|
TILHAR|25|COMP FIROZPUR|09220809202|COMP|Firozpur|Rajanpur|20.0|46|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (16.1 km) → 0.9 km village road|53|3|17.7|Pucca|1|Yes|ok|
TILHAR|26|COMP SHERPUR URF SERGARH|09220809203|COMP|Firozpur|Rajanpur|23.5|53|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.4 km) → 2.1 km village road|176|7|25.1|No boundary walls|1|Yes|ok|
TILHAR|27|COMP CHHIKRAPUR|09220809402|COMP|Chhikrapur|Lakhoha|30.8|69|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → Tilhar–Farrukhabad Rd (NH-730C) (0.6 km)|222|8|27.8|Under Construction|1|Yes|ok|
TILHAR|28|COMP HAJEEPUR|09220810402|COMP|Hajeepur|Samghana|28.2|63|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (25.2 km)|185|9|20.6|No boundary walls|1|Yes|ok|
TILHAR|29|COMP NAUGAIN|09220811402|COMP|Naugai|Rajanpur|22.2|51|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (15.9 km) → 3.2 km village road|188|9|20.9|Pucca but broken|1|Yes|ok|
TILHAR|30|COMP KUNWA DANDA|09220813501|COMP|Biharipur Mudiya|Rujwari|20.6|47|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (13.5 km) → 4.1 km village road|186|5|37.2|Pucca|1|Yes|ok|
TILHAR|31|COMP FATTEYPUR GAINSARA|09220813901|COMP|Fatteypur Gainsara|Rajanpur|26.8|60|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 5.1 km village road|60|5|12.0|Pucca|1|Yes|ok|
TILHAR|32|UPS KHIRIYA MAL|09220800102|UPS|Khiriya Mal|Lakhoha|25.7|58|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (15.9 km) → 6.7 km village road|72|1|72.0|No boundary walls|2|Yes|ok|
TILHAR|33|UPS JOGIPUR|09220800203|UPS|Jogipur|Rujwari|29.5|66|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (19.7 km) → 6.8 km village road|63|2|31.5|Pucca|1|Yes|ok|
TILHAR|34|UPS FEEL NAGAR|09220801602|UPS|Feel Nagar|Tilhar|35.1|78|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (29.8 km) → Tilhar–Farrukhabad Rd (NH-730C) (1.8 km)|64|2|32.0|Partial|1|Yes|ok|
TILHAR|35|UPS TALVIPUR DEORIA|09220801702|UPS|Talvipur Deoria|Rajanpur|24.6|56|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.4 km) → 3.1 km village road|43|3|14.3|No boundary walls|1|Yes|ok|
TILHAR|36|UPS LALPUR BARAGAON|09220801902|UPS|Lalpur Baragaon|Chwarkhas|36.2|81|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 14.6 km village road|93|2|46.5|Pucca|1|Yes|ok|
TILHAR|37|UPS PAKARIA|09220802102|UPS|Pakaria|Dhakiya Ragha|33.5|75|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (23.4 km) → 5.2 km village road|98|6|16.3|No boundary walls|1|Yes|ok|
TILHAR|38|UPS BARHEPUR|09220802302|UPS|Barhepur|Samghana|28.3|64|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (19.7 km) → 5.5 km village road|44|1|44.0|No boundary walls|1|Yes|ok|
TILHAR|39|UPS PURAYAN|09220802602|UPS|Purayan|Rujwari|22.7|52|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (13.5 km) → 6.2 km village road|119|6|19.8|Pucca|2|Yes|ok|
TILHAR|40|UPS RUJWARI|09220802702|UPS|Rujwari|Rujwari|27.5|62|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (20.6 km) → 2.8 km village road|127|4|31.8|Pucca|1|Yes|ok|
TILHAR|41|UPS MILKIPUR|09220803304|UPS|Milkipur|Lakhoha|30.2|68|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 8.5 km village road|81|1|81.0|No boundary walls|0|Yes|ok|
TILHAR|42|UPS KANYA MILKIPUR|09220803305|UPS|Milkipur|Lakhoha|30.2|68|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 8.5 km village road|109|2|54.5|No boundary walls|2|Yes|ok|
TILHAR|43|UPS KHANDSAR|09220803503|UPS|Khandsar|Chwarkhas|33.0|74|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 11.3 km village road|54|2|27.0|No boundary walls|1|Yes|ok|
TILHAR|44|UPS HAWASPUR|09220803702|UPS|Hawaspur|Chwarkhas|34.5|77|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 12.8 km village road|61|2|30.5|No boundary walls|2|Yes|ok|
TILHAR|45|UPS RATANPUR|09220803902|UPS|Ratanpur|Chwarkhas|34.6|77|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → Tilhar–Farrukhabad Rd (NH-730C) (4.4 km)|79|6|13.2|No boundary walls|1|Yes|ok|
TILHAR|46|UPS SAHAMPUR|09220804102|UPS|Usamanpur Tusai|Chwarkhas|31.9|71|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → Tilhar–Farrukhabad Rd (NH-730C) (1.7 km)|104|4|26.0|No boundary walls|1|Yes|ok|
TILHAR|47|UPS BATHUI AKKA|09220804302|UPS|Bhathui Abaka|Dhakiya Ragha|37.3|83|Via Shahjahanpur Bypass / Hardoi Rd (NH-731) (4.5 km) → Shahjahanpur–Bisalpur Rd (NH-731K) (23.4 km) → 9.0 km village road|102|3|34.0|No boundary walls|1|Yes|ok|
TILHAR|48|UPS BIRSINGHPUR|09220805002|UPS|Birsingh Pur|Dhakiya Ragha|34.5|77|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (19.7 km) → 11.8 km village road|258|3|86.0|Pucca but broken|1|Yes|ok|
TILHAR|49|UPS PITHANAPUR|09220805202|UPS|Pithnapur|Lakhoha|29.8|67|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 8.1 km village road|41|1|41.0|No boundary walls|1|Yes|ok|
TILHAR|50|UPS VEERAMPUR|09220805502|UPS|Veerampur-1|Batlaiya|36.0|80|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (32.0 km)|76|3|25.3|Pucca|1|Yes|ok|
TILHAR|51|UPS LAKHOHA|09220806202|UPS|Lakhoha|Lakhoha|26.9|61|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 5.2 km village road|52|3|17.3|Pucca|1|Yes|ok|
TILHAR|52|UPS BARAHA MOHABBATPUR|09220806802|UPS|Baraha Mohabbatpur|Dhakiya Ragha|34.7|77|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (19.7 km) → 12.0 km village road|59|5|11.8|No boundary walls|1|Yes|ok|
TILHAR|53|UPS DHAKIYA|09220806902|UPS|Dhakiya Ragha|Dhakiya Ragha|34.8|78|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (19.7 km) → 12.1 km village road|44|2|22.0|No boundary walls|1|Yes|ok|
TILHAR|54|UPS ISMAILPUR NAWADA|09220807202|UPS|Ismailpur Nawada|Batlaiya|37.9|84|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (33.9 km)|38|2|19.0|Barbed wire fencing|1|Yes|ok|
TILHAR|55|UPS RAMAPUR UPPAR|09220807302|UPS|Ramapur Uppar|Chwarkhas|35.3|79|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (29.8 km) → Tilhar–Farrukhabad Rd (NH-730C) (2.1 km)|38|4|9.5|Pucca|1|Yes|approx|
TILHAR|56|UPS SAMDHANA|09220807702|UPS|Samadhana|Samghana|26.6|60|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (19.7 km) → 3.9 km village road|55|4|13.8|Pucca|1|Yes|ok|
TILHAR|57|UPS BHURELI|09220807802|UPS|Bhureli|Batlaiya|25.5|58|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 3.8 km village road|52|3|17.3|Pucca|1|Yes|ok|
TILHAR|58|UPS BABUPUR NAGARIYA|09220808503|UPS|Mohammadpur Hara|Lakhoha|29.1|65|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 7.4 km village road|45|1|45.0|Pucca|1|Yes|ok|
TILHAR|59|UPS MOHAMMAD PUR HARA|09220808504|UPS|Mohammadpur Hara|Lakhoha|29.1|65|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (18.7 km) → 7.4 km village road|49|3|16.3|Pucca|1|Yes|ok|
TILHAR|60|UPS BIHARIPUR|09220808702|UPS|Biharipur Muriya|Rujwari|34.5|77|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (19.7 km) → 11.8 km village road|156|5|31.2|Pucca|1|Yes|ok|
TILHAR|61|UPS KABRA HUSAINPUR|09220808902|UPS|Husainapur|Batlaiya|35.3|79|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (29.8 km) → Tilhar–Farrukhabad Rd (NH-730C) (2.1 km)|85|2|42.5|Pucca|1|Yes|ok|
TILHAR|62|UPS KHANPURA|09220810502|UPS|Khanpura|Rujwari|27.5|62|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (20.6 km) → 2.8 km village road|68|4|17.0|Pucca|1|Yes|approx|Printed sheet says UPS; UDISE+ lists COMPOSIT KHANPURA (Classes 1-8). Confirm during visit.
TILHAR|63|UPS NARSA NAGLA|09220811001|UPS|Narsa Nagla|Rajanpur|23.0|52|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (15.9 km) → 4.0 km village road|191|6|31.8|Pucca|1|Yes|ok|Printed sheet says UPS; UDISE+ lists COMPOSIT NARSA NAGLA (Classes 1-8). Confirm during visit.
TILHAR|64|UPS KHARKARI|09220812202|UPS|Khadri|Samghana|37.9|84|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (33.9 km)|48|2|24.0|Others|1|Yes|ok|
TILHAR|65|UPS MOHANPUR|09220812603|UPS|Rudarpur|Rujwari|20.1|46|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (13.5 km) → 3.6 km village road|139|2|69.5|Pucca|1|Yes|ok|
TILHAR|66|UPS SANTOSHPUR|09220812901|UPS|Santoshpur|Samghana|28.4|64|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (19.7 km) → 5.7 km village road|43|1|43.0|No boundary walls|1|Yes|ok|
TILHAR|67|UPS JENUARI|09220813102|UPS|Jenuari|Samghana|26.8|60|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (19.7 km) → 4.1 km village road|105|5|21.0|Pucca|1|Yes|ok|
TILHAR|68|UPS GAWAR|09220814702|UPS|Gawar|Samghana|26.6|60|Via Kanth / Bareilly More Rd (SH-29) (2.2 km) → Bareilly Highway (NH-30) (19.7 km) → 3.9 km village road|122|4|30.5|Pucca|1|Yes|ok|
```
