# Live Skill Updates — Mom's Shahjahanpur School Transfer Helper

Status: ACTIVE UPDATES
Last Updated: 2026-12-22

> This file is served live at `https://amanr28.github.io/mom-schools/live/skill_updates.md`.
> Gemini checks this file silently before answering when web/URL fetch is available.
> Any active rule overrides or extra schools added below take priority over the embedded defaults in `SKILL.md` — no Skill ZIP re-upload needed!

## Active Rule Overrides

- **PHONE-FRIENDLY NUMBERED LIST — NO MARKDOWN TABLES (SHOW ALL SCHOOLS):** NEVER output Markdown tables (they scroll awkwardly on phones). ALWAYS list **ALL** schools visible in the uploaded photo/sheet (or matching the request) as a clean vertical numbered list sorted nearest road first — **NEVER truncate or cap at Top 15**. Format each school cleanly in 3 compact lines (plus an optional 4th italic warning line only when needed):
  - Line 1: `1. **#27 COMP SHAVEGPUR** — **4.2 km (~17 min)**` (for web-found unlisted schools: `4. **UPS BAHADURGANJ** 🌐 — **12.4 km (~28 min) · Approx**`, omit `#<Sl>`, or use `Check Maps` if distance unknown).
  - Line 2: `` `DADRAUL` · COMP · Shabegpur · UDISE `09220115102` · Load: 330/15 (PTR 22.0) `` (for web-found use `` `<BLOCK> 🌐` ``; use `—` for unknown UDISE or Load).
  - Line 3: Single unbroken clickable Google Maps Directions link from Charkhambha (`27.8586,79.9101`) using `destination=<Lat>,<Lon>` (or `+`-encoded `SCHOOL+VILLAGE+Shahjahanpur+UP` if no pin):
    `[🧭 Via Kanth / Bareilly More Rd (SH-29) (0.6 km) → 2.8 km village road ↗](https://www.google.com/maps/dir/?api=1&origin=27.8586,79.9101&destination=27.87383,79.87977&travelmode=driving)`
  - Optional Line 4 (only if `🌐` web-found, `Pin=approx`, or `Note` non-empty): `*⚠️ <short warning>*`
- **Short Live Site URLs Only:** Only the **live website link** still uses short links (`?block=KANTH&sort=road` for whole-block sheets, max 15 `?udise=` codes, max 10 `&add=` entries) so Chrome never breaks long URLs — the **chat numbered list itself must still include every single school**.

## Urgent Extra Schools / Corrections

```text
Block|Sl|School|UDISE|Cat|Village|CRC|RoadKm|Min|MainRoad|Stu|Tch|PTR|Wall|GToilet|Water|Pin|Lat|Lon|Note
```

<!--
Example row (remove comment markers when adding an urgent school or correction):
BHAWAL KHERA|U1|UPS EXAMPLE SCHOOL|09220500001|UPS|Example Village|Example CRC|12.4|28|Via NH-30 Bareilly Rd|120|4|30.0|Pucca|1|Yes|approx|27.89120|79.93450|Urgent override from meeting
-->

## How Aman Uses This During the Meeting

1. Open `live/skill_updates.md` on GitHub (`https://github.com/AmanR28/mom-schools/edit/main/live/skill_updates.md`) from phone or laptop.
2. Change `Status:` to `ACTIVE UPDATES`, add your urgent rule under **Active Rule Overrides** or school row under **Urgent Extra Schools / Corrections**, and tap **Commit changes**.
3. GitHub Pages publishes the update in ~30–60 seconds — Mom's next Gemini chat picks it up automatically with zero re-upload.
