# Vedic Astrology (Jyotish) Python App — Built From Scratch

A complete, **zero-dependency pure-Python** Vedic Astrology (Jyotish) engine, CLI, and interactive Web App built from scratch using classical principles from:
- *Brihat Parasara Hora Sastra (BPHS)* (R. Santhanam translation, Vols. 1 & 2)
- *Vedic Astrology: An Integrated Approach* (P.V.R. Narasimha Rao)
- *Phaladeepika* (Mantreswara)
- *Brihat Jataka* (Varahamihira)
- *How to Judge a Horoscope* (Dr. B.V. Raman, Vols. 1 & 2)

No C compiler, no `pyswisseph`, and no third-party `pip` packages are required — runs on Python 3.9+ standard library out of the box!

## Highlights
- **184-City World Database (`vedic_astro/cities.py`)**: Full `WORLD_CITIES` list with `[0] = Morbi, Gujarat, India`, `[1] = Ahmedabad, Gujarat, India`, alias lookup (`Bombay`, `Karol Bagh`, `Baroda`, `Kashi`, etc.), and automatic historical DST resolution via Python `zoneinfo` + optional manual `tzOverride`.
- **Default Chart Preloaded**: `Dishant` (`M`, `1999-12-18 12:45:00`, `Morbi, India`, `22.81731°N, 70.8377°E`, `Asia/Kolkata`).
- **Pure-Python Ephemeris**: Lahiri / Raman / KP / Fagan-Bradley Ayanamsa, 9 Grahas (Mean/True Nodes), Retrograde detection, Sidereal Ascendant & MC, Sunrise/Sunset.
- **Complete Jyotish Suite**: Panchanga, all 16 Shodashavargas (`D-1` to `D-60`), Vimsopaka Bala, Shadbala, Avasthas, Bhinna & Sarvashtakavarga (`SAV = 337`) with Sodhya Pindas, Vimshottari / Yogini / Chara Dasas, 35+ Yogas + Kuja Dosha, Chara Karakas, Arudha Padas, Upagrahas & Gulika/Mandi, Longevity, and 12-House Interpretations.

## Quick Start

### 1. Run the Interactive Web App (loads Dishant's default chart)
```bash
python web_app.py
```
Then open **http://127.0.0.1:8080** in your browser.
- Includes live searchable city dropdown across all `WORLD_CITIES` + aliases, Gender, IANA `tzName`, optional `tzOverride`, `/api/chart` JSON endpoint, and `/api/cities?q=...` search endpoint.

### 2. Run the Command-Line Interface (CLI)
Compute the default chart (`Dishant`):
```bash
python cli.py --default
```
Or specify any city / alias and export HTML + JSON:
```bash
python cli.py --name "Dishant" --gender M --date 1999-12-18 --time 12:45:00 --city "Morbi, India" --html dishant.html --json dishant.json
```
Search built-in cities:
```bash
python cli.py --list-cities gujarat
```

### 3. Use as a Python Library
```python
from vedic_astro import VedicHoroscope

chart = VedicHoroscope.from_default()
print(chart.text_report())
```

### 4. Run Unit & Accuracy Tests
```bash
python -m unittest discover -s tests -v
```



## Using `"swisseph-wasm": "^1.1.0"` (Optional High-Precision Backend)

`swisseph-wasm` is a Node.js / Browser WebAssembly npm package. This Python app integrates with it in two clean ways without breaking zero-dependency pure-Python execution:

1. **Node.js Subprocess Bridge (automatic in `ephemeris_backend="auto"` mode):**
   ```bash
   # Requires Node.js v18+
   npm install                 # Installs "swisseph-wasm": "^1.1.0" from package.json
   npm run inspect:swisseph    # Inspect exact exported API methods/constants
   npm run test:swisseph       # Verify live Swiss Ephemeris JSON output on Dishant's birth moment
   python web_app.py --open    # Automatically detects and uses swisseph-wasm!
   ```
   Or force strict mode / inspect status via CLI:
   ```bash
   python cli.py --ephemeris-status
   python cli.py --default --ephemeris swisseph_wasm
   ```
2. **Browser / External JSON Injection (`POST /api/chart/external`):**
   Use `swisseph_bridge/browser_client.example.mjs` in a Vite/Next.js/ESM frontend, or pipe JSON output from any Swiss Ephemeris runner into `python cli.py --default --external-ephemeris out.json`.

> If Node.js or `node_modules/swisseph-wasm` is not present, `auto` mode transparently falls back to the built-in pure-Python ephemeris and reports the exact `ephemeris_fallback_reason` in `meta`, the CLI header, and `/api/ephemeris/status`.

## Version History
- **v2.8.0**: **BPHS Vol. 1 (R. Santhanam) Chapter-by-Chapter Audit — Final Batch (Chapters 34–45 + Errata p. 482 — 45/45 Chapters Complete)**: created `vedic_astro/bphs_yogas_avasthas.py` implementing Nodal Yogakaraka & Non-Yoga caveats (Ch. 34), all 11 remaining Akriti Nabhasa Yogas completing all 32 Nabhasa Yogas (Ch. 35), Subha/Asubha/Bheri/Mridanga/Srinatha/Sarada/Matsya/Khadga/Kusuma/Kalanidhi/Kalpadruma/Trimurti yogas (Ch. 36), Lunar Sun-distance & Day-Jupiter/Night-Venus D-9 yogas (Ch. 37), Maha Raja / Dinardha-Nisardha / Royal Association / Great Affluence / Daridra yogas & Dasavarga dignity readings (Ch. 39–42), Ch. 43 Three-Pairs Moon-in-H1/H7 tie-breaker (`longevity.py`) & Long/Short-life yogas, Ch. 44 Maraka hierarchy / Tara Marakas / Rahu-Ketu Marakas / Serpent Decanates / Pre-natal abode, and full Ch. 45 Sayanadi 12-Avastha engine (with Errata p. 482 Anka Group 4 correction, 108 planetary readings, and v.147–154 rules) + Baladi/Jagradadi yields & Lajjitadi H5/H7/H10 warnings (`strengths.py`).
- **v2.7.0**: **BPHS Vol. 1 (R. Santhanam) Chapter-by-Chapter Audit — Batch 3 (Chapters 24–33)**: added Ch. 24 v.145–148 dual-lordship & `Full/Half/Quarter` yield tiers in `remedies.py`; created `vedic_astro/bphs_jaimini_strengths.py` implementing all 84 Ch. 25 non-luminous planet & Pranapada house effects + v.86–87 dispositor scrutiny, Ch. 29 `compute_graha_arudhas_bphs29()` & AL finance/loss/7th/2nd/AL–A7 analysis, Ch. 30 Upapada & 2nd-from-UL analysis, Ch. 32 `detect_paraspara_yogakarakas_bphs32()` + `BPHS_STHIRA_KARAKAS`/`BPHS_BHAVA_KARAKAS`, and full Ch. 33 `evaluate_karakamsa_bphs33()` (including 12th-from-KK worship deities, 6th-from-AmK D-9, and Jaimini Kemadruma); added Ch. 27 v.21–23 `BPHS_MOTION_VIRUPAS` & v.34–36 `evaluate_shadbala_constituents_bphs27()`; added Ch. 28 v.7–10 `compute_saptavargaja_subhanka_bphs28()`; and enhanced Ch. 31 `compute_argala()` with v.8 strength tiers and v.10 quarter-sign obstruction.
- **v2.6.0**: **BPHS Vol. 1 (R. Santhanam) Chapter-by-Chapter Audit — Batch 2 (Chapters 9–23)**: created `vedic_astro/bphs_houses.py` implementing full verbatim Ch. 9 Balarishta / Matri-Arishta / Pitri-Arishta & Ch. 10 Arishta Bhanga antidotes (wired into `candid_analysis.py`), Ch. 11 v.14–16 `evaluate_bhava_prosperity_bphs11()` for all 12 houses + verbatim `BPHS_HOUSE_SIGNIFICATIONS`, Ch. 12 v.12–15 `compute_drekkana_body_marks_bphs12()` (36-part Drekkana limb/left-right visible-half mapping), and Ch. 12–23 `evaluate_houses_1_to_12_bphs()` (systematic 12-house combinations + Ch. 23 v.8 explicit/secret hemisphere manifestness).
- **v2.5.0**: **BPHS Vol. 1 (R. Santhanam) Chapter-by-Chapter Audit — Batch 1 (Chapters 1–8)**: added 9 Graha Avatars (Ch. 2 v.5–7), complete classical planetary attributes (`complexion`, `abode`, `period`, `taste`, `direction`, `season_ritu`, `dhatu_moola_jeeva`, `robe`, `tree`) & all 27 Nakshatra presiding deities (Ch. 3), `dignity_effect_ratio()` (Ch. 3 v.59–60), `compute_upagraha_afflictions()` (Ch. 3 v.65), `Pranapada` `auspicious_birth` flag (Ch. 3 v.73–74), `varga_deity()` for all 16 divisional charts (Ch. 6 v.6–41), 8-tier `vimsopaka_grade()` (Ch. 7 v.30–32), `compute_hora_strength_bphs7()` (Ch. 7 v.13–16), `compute_bhava_d60_d16_check()` (Ch. 7 v.6–7), and `PANAPHARA`/`APOKLIMA`/`CHATURASRA`/`BPHS_KARAKA_HOUSE_REFS` constants (Ch. 7 v.33–43), verified against all BPHS Ch. 3–8 worked examples.
- **v2.4.0**: Major **UI & Ergonomics Refinement** (`vedic_astro/web_assets.py`, `web_app.py`, `charts.py`): dark-native translucent jewel-toned badges & SAV chips for Midnight Dark Cosmos (replacing bright light-mode pastels); sticky frosted-glass 14-tab command bar with icons & `Alt+←/→` keyboard navigation; **Interactive SVG Chart Zoom Lightbox** (click any of the 21 SVG charts to inspect full-size with `Esc`/backdrop dismiss); collapsible **Hide/Show Inputs** birth-form toggle (`localStorage`-persisted); **Yogas & Doshas Filter Bar** (`All` / `Benefic` / `Challenging` / `Mixed` + keyword search); **Vimshottari Controls** (`Jump to Running`, `Expand All`, `Collapse All`); tabular numerals (`tabular-nums`), sticky table headers, zebra striping, rounded SVG chart frames, floating **Back-to-Top** button, informative workstation footer, and upgraded `@media print` booklet styling.
- **v2.3.2**: Historical life-event verification fixes: added full **Cycle 2 (`12 − cycle1` = 144-year span)** and **12 Antardasas** to both **Narayana Dasa** (*PVR* Ch. 18.2.2 & 18.3) and **Drigdasa** (*PVR* Ch. 21.2) with expandable UI drawers; added classical **Kaksha Vriddhi / Kaksha Hrasa** longevity compartment upgrades/downgrades (*PVR* Ch. 14 / *BPHS* Ch. 43), primary mathematical Ayurdaya method selection (Sun→Pindayu, Lagna→Amsayu, Moon→Naisargayu), and **Synthesized Longevity** reconciliation verified across P.V. Narasimha Rao (83y), A.B. Vajpayee (93y), Pt. Sanjay Rath, and Sri Aurobindo (78y).
- **v2.3.1**: Surfaced retrograde markers for **Rahu & Ketu** consistently across the Web UI (**`Retro (Node)`** badge in Planetary Positions & `R` in Gochara Transits), D-1..D-60 / Varshaphal / Sudarshana SVGs & ASCII charts (`Ra(R)`, `Ke(R)`), CLI `text_report()`, and **Unfiltered Audit** (clearly distinguishing physical retrograde planets `Jupiter, Saturn` from lunar nodes `Rahu, Ketu`—matching AstroSage's 4 retrograde markers while preserving True Node `Direct Node` display).
- **v2.3.0**: Combined **Engineering & Performance Overhaul** + **Astrological Depth Upgrade**: 60× faster Saturn-only `@lru_cache` Sade Sati timeline (cutting full `GET /` page load from `~2,400 ms` to `<50 ms`); persistent NDJSON `swisseph-wasm` worker (`compute.mjs --worker` + `@lru_cache`) with backend propagation into Kalavelas, Varshaphal Solar Return solving, and Birth-Time Rectification; extracted `vedic_astro/web_assets.py` from `web_app.py`; per-port `0600` CSRF token & `Origin` validation on `POST /api/shutdown`; JSON `400` errors on `/api/*` routes; `vpYear` `[1800, 2200]` validation; true ecliptic latitude ($\beta$) in `ephemeris.py` & `compute.mjs` for spherical **Ayana Bala** declination and classical *Surya Siddhanta* northernmost-latitude **Graha Yuddha**; **D-9/D-10/Bhava-Chalit-aware** synthesis in `interpretations.py` & `candid_analysis.py`; graded **Full vs. Partial Neechabhanga**; configurable **Dasa Year Length** (`gregorian` / `sidereal` / `savana`); chart-timezone-aware `find_running_dasa()`; expandable **Yogini & Kalachakra Antardasas**; and deterministic *Naisargika* Chara Karaka tie-breaking.
- **v2.2.0**: Comprehensive retrograde (`Vakra`) verification & upgrades across 7 areas: central-difference daily speed (`t ± 0.05d`) + explicit `Sun`/`Moon` direct guard in `ephemeris.py`; True Node direct-motion support across `swisseph_bridge.py`, `compute.mjs`, and `browser_client.example.mjs`; exact relative-velocity Tajaka `Ithasala`/`Eesarpha` check (fixing double-retrograde separation bugs); corrected Surya Siddhanta Mars combustion orb `(17.0, 17.0)`; aligned `Chesta Bala` / `Retrograde` tooltips & glossary with continuous *BPHS* Ch. 27 *Chesta Kendra*; added all **8 BPHS Ch. 27 Gati motional states** (`Vakra`, `Anuvakra`, `Vikala/Stationary`, `Mandatara`, `Manda`, `Sama`, `Chara`, `Atichara`), `(R)` tags in **Sudarshana Chakra SVG**, **BPHS Ch. 9 v.4 retrograde benefic Balarishta** check, and a dedicated **Retrograde (Vakra) Analysis** panel in Unfiltered Audit, 12-House Judgments, and CLI.
- **v2.1.0**: Deep book cross-verification & comprehensive UI bug-fix release: exact *BPHS* Ch. 27 (p. 271) **Creation Ahargana for Abda & Masa Lords** (`100%` match with *BPHS* `1984-06-01` & AstroSage `1999-12-18`); exact *BPHS* Ch. 26 / *B.V. Raman* **piecewise Drig Bala curve** (`0.00–0.01V` AstroSage match across all 7 planets); *BPHS* Ch. 43 v.9 **retrograde Satrukshetra exemption** + exact **Amsayurdaya (`v.18–22`)** & **Naisargayurdaya** (with Lagnayurdaya/Haranas/Sauramana); *BPHS* Ch. 3 v.71–74 **natal-Sun Pranapada**; *BPHS* Ch. 45 **9-state Deeptadi Avastha** with transparent dual-state (`Deepta + Vikala`, `Pramudita + Vikala`, `Dukhita`); distinct **Dhana Yoga (`H1–H11`, `H2–H11`, `H5–H11`)** labels + Parivartana co-lord caveat; exact directional **Ashtakoota Gana** matrix; **10 UI fixes & upgrades** (D-60 `B`/`M` badges, `Gandanta`/`Mrityu Bhaga`/`Ch→H#` flags in Planetary Positions, companion **Key Challenges & Cautions** Overview strip, Midnight dark-mode WCAG contrast vars, sub-form state preservation for `trDate`/`vpYear`/partner match, click-outside/Escape tooltip dismissal, full 184-city browse-all, live Ayanamsa sync in `#coordSummary`, responsive `.tbl-wrap` across all tables, clean 2-col tablet chart grid & header Engine pill).
- **v2.0.0**: Full verbatim verification audit across all 7 classical PDFs (*BPHS* Vols. 1–2, *PVR Narasimha Rao*, *Phaladeepika*, *Brihat Jataka*, *B.V. Raman* Vols. 1–2) fixing 12 subtle rule discrepancies: exact *BPHS* Ch. 27 v.7 **Digbala** (actual IC/MC cusps), *PVR* Table 72 **Hadda Lords** (Gemini Venus/Jupiter), *PVR* Table 73 **Triraasi Night Lords** (`Sg/Cp/Aq/Pi`), *PVR* Ch. 28.4 **Panchavargeeya Bala** exact weights + **Harsha Bala** (Ch. 28.3), *PVR* Table 74 **Sahams** (`Mitra`, `Putra` night reversal, `Rajya`), *PVR* Ch. 30.3 **Mudda Dasa** natal Moon Nakshatra balance fraction, *PVR* Table 40 **Narayana Dasa** backward Dual-sign Vishnu progression (all 36 sequences verified), *PVR* Ch. 21.2 **Drigdasa** (`9th -> 10th -> 11th` zodiacal 3×4 groups with per-anchor parity), *PVR* Ch. 23.2 **Shoola Dasa** (always forward zodiacal), *Phaladeepika* Ch. 23/26 **Rahu Latta (`8th`) & Rahu/Ketu Gochara (`H3,6,10,11`)**, and *BPHS* Ch. 43 **Pindayurdaya max-single-Harana + strongest-in-house Vyayadi rule**.
- **v1.9.0**: Added **`"swisseph-wasm": "^1.1.0"`** integration via `package.json`, adaptive Node.js bridge (`swisseph_bridge/compute.mjs`, `inspect_api.mjs`, `browser_client.example.mjs`), Python bridge (`vedic_astro/swisseph_bridge.py`), `ephemeris_backend` (`auto` / `swisseph_wasm` / `builtin`) & `external_ephemeris` injection in `VedicHoroscope`, `GET /api/ephemeris/status`, `POST /api/chart/external`, Web UI Ephemeris Engine selector & honest active-engine badge, and CLI flags (`--ephemeris`, `--ephemeris-status`, `--external-ephemeris`).
- **v1.8.0**: Verbatim book-logic audit fixes & **Genuine Unfiltered Astrologer Engine** (`vedic_astro/candid_analysis.py`): fixed **Kalachakra Dasa** to include all 4 exact *PVR* Tables 44–47 sub-groups (`Savya-1`, `Savya-2`, `Apasavya-1`, `Apasavya-2`); fixed **Bhava Bala** to exact *BPHS* Ch. 27 v.26–31 (Cancer grouped with Scorpio, continuous longitudinal Digbala, occupancy & rising bonuses); fixed **Shattrimshatsama Dasa** applicability & added the remaining 3 *BPHS* Ch. 46 conditional Dasas (**Dwadashottari 112y**, **Panchottari 105y**, **Shashtihayani 60y** — all 8 complete); added **Pranapada** *BPHS* Ch. 3 v.74 verdict; added unfiltered **Badhaka/Badhakesh**, **Mrityu Bhaga**, **Gandanta**, **22nd Drekkana (Khara) & 64th Navamsa**, **Balarishta / Dina-Mrityu / Dina-Roga & Arishta Bhanga**, **Phaladeepika Ch. 18 Conjunctions**, **6-Pillar Unfiltered Life Diagnosis (Pros + Hard Truths)**, **BPHS Ch. 3–4 / Phaladeepika Ch. 1–2, 14 Sign & Planet Encyclopedias**, expandable **Chara Antardasas**, `cli.py --candid`, and `/api/candid`.
- **v1.7.0**: Completed all remaining classical textbook modules & achieved `160/160` AstroSage Shodashvarga parity: Schlyter/Meeus mutual Jupiter–Saturn perturbations (`~1'` accuracy); exact *BPHS* Ch. 27 *Chesta Kendra*; configurable school toggles (`Ashtakavarga: Parasara vs Phaladeepika/AstroSage`, `Chara Dasa: Parasara vs K.N. Rao`, `Shadbala Drig: BPHS vs Standard`, `Bhava Chalit: Sripati vs Equal`); new modules for **Bhava Chalit & Bhava Bala**, **Ishta/Kashta Phala**, **Vaiseshikamsa (Varga Bheda)**, **Lajjitadi Avasthas**, **Gochara Transits + Vedha + Kaksha + Latta + Tara Bala + 100-Yr Sade Sati Timeline**, **Tajaka Varshaphal** (Solar Return, Muntha, Varsheshwara, Panchavargeeya Bala, 10 Sahams, Tajaka Yogas, Mudda & Patyayini Dasas), **Narayana / Kalachakra / Sudasa / Drigdasa / Shoola / Conditional Nakshatra Dasas + Sudarshana Chakra 3-ring SVG**, **36-Point Ashtakoota Marriage Matching + Avakhada & Tara Chakra**, **144 Bhava-Lord-in-House Effects**, **Classical Remedies (Upaya) & Karakamsa/Ishta Devata**, **Daily Muhurta (Rahu Kalam, Abhijit, Choghadiya)**, **Birth-Time Rectification Sensitivity**, **Pranapada/Indu/Varnada Lagnas & all 5 Kalavelas**, **Kalsarpa + full Nabhasa/BPHS Ch.36 Yogas**, and **Amsayurdaya/Naisargayurdaya**.
- **v1.6.0**: Fixed the root cause of stale old-theme rendering on port `8080` (upgraded to `ThreadingHTTPServer`, disabled Windows `SO_REUSEADDR` double-binding via `SO_EXCLUSIVEADDRUSE`, added `/api/health` + `/api/shutdown` + automatic replacement of stale older Vedic Astrology servers holding port `8080`); replaced clipped CSS table-header tooltips with a viewport-clamped floating tooltip; added shared `parse_birth_datetime()` fixing `H:MM:SS` & fractional seconds in CLI/Web; upgraded `search_cities()` to tokenized multi-word matching; added strict URL parameter validation (`style`, `ayanamsa`, `gender`); fixed trailing slash on out-of-range Dasas; added active tab persistence & live coordinate summary updates; upgraded `Nathonnatha Bala` to use true local solar noon and proportional SVG font scaling on 270px Varga charts.
- **v1.5.0**: Added full beginner-friendly Guidance System (`vedic_astro/guidance.py`: personalized 4-step chart walkthrough, per-tab 10-second explainers, hover tooltips on all technical columns/badges, toggleable Guide Mode, dedicated **Learn & Glossary** tab with 12-House cheat sheet & 43-term searchable glossary, plus `cli.py --guide`); launched new **Celestial Indigo & Gold** default theme (with instant **Midnight Dark** & **Classic Parchment** switcher and theme-matched SVG charts) serving directly on **port 8080**.
- **v1.4.0**: Completed end-to-end textbook validation across PVR Charts 1, 3, 11, and 17 (exact Arudha Padas, Chara Karakas, and Mercury BAV/Trikona Sodhana parity); added Phaladeepika Ch. 6–7 Yogas (`Lagna Adhi`, `Amala/Vasumati from Moon`, `Mahabhagya`, `Sakata` with Kendra cancellation, `Parvata`, `Lakshmi`, `Gouri`, and mutual-Kendra `Neechabhanga`), BPHS Vol. 2 Ch. 46 co-lord modality tie-breaker (`Dual > Fixed > Movable`), and 2nd-cycle Chara Dasa (`12 - n` years up to 120y).
- **v1.3.0**: Full classical verification against all 5 authoritative texts (BPHS Vols. 1–2, P.V.R. Narasimha Rao, Phaladeepika, Brihat Jataka, B.V. Raman Vols. 1–2): corrected 4 BAV cells + added Lagna BAV (`49`), Parasari Trikona Sodhana, full BPHS Ch. 26–27 Shadbala (continuous Nathonnatha, Tribhaga + Jupiter 60, Abda/Masa, declination Ayana `2x` Sun, Ch. 26/27 Drig Bala + Graha Yuddha), all 9 BPHS Ch. 45 Deeptadi Avasthas (`Kopa` + `Vikala`), strict BPHS Ch. 7 Vimsopaka Bala, dynamic Movable-Lagna functional nature, Ketu anti-zodiacal + 3rd-house Vipareeta Argala, B.V. Raman Kuja Dosha exceptions, complete 108-year Ashtottari Dasa, and full Brihat Jataka Ch. 7 Pindayurdaya + Lagnayurdaya + 4 Haranas.
- **v1.2.0**: Refined Web UI with hybrid 184-city picker, quick-pick pills, responsive SVGs, SAV heatmap, and no-cache headers.
- **v1.1.1**: Fixed 13 core calculation, boundary, and UI bugs.
- **v1.1.0**: Integrated 184-city `WORLD_CITIES` database + Dishant default chart + `zoneinfo` DST.
