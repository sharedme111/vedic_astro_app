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


## Version History
- **v1.8.0**: Verbatim book-logic audit fixes & **Genuine Unfiltered Astrologer Engine** (`vedic_astro/candid_analysis.py`): fixed **Kalachakra Dasa** to include all 4 exact *PVR* Tables 44–47 sub-groups (`Savya-1`, `Savya-2`, `Apasavya-1`, `Apasavya-2`); fixed **Bhava Bala** to exact *BPHS* Ch. 27 v.26–31 (Cancer grouped with Scorpio, continuous longitudinal Digbala, occupancy & rising bonuses); fixed **Shattrimshatsama Dasa** applicability & added the remaining 3 *BPHS* Ch. 46 conditional Dasas (**Dwadashottari 112y**, **Panchottari 105y**, **Shashtihayani 60y** — all 8 complete); added **Pranapada** *BPHS* Ch. 3 v.74 verdict; added unfiltered **Badhaka/Badhakesh**, **Mrityu Bhaga**, **Gandanta**, **22nd Drekkana (Khara) & 64th Navamsa**, **Balarishta / Dina-Mrityu / Dina-Roga & Arishta Bhanga**, **Phaladeepika Ch. 18 Conjunctions**, **6-Pillar Unfiltered Life Diagnosis (Pros + Hard Truths)**, **BPHS Ch. 3–4 / Phaladeepika Ch. 1–2, 14 Sign & Planet Encyclopedias**, expandable **Chara Antardasas**, `cli.py --candid`, and `/api/candid`.
- **v1.7.0**: Completed all remaining classical textbook modules & achieved `160/160` AstroSage Shodashvarga parity: Schlyter/Meeus mutual Jupiter–Saturn perturbations (`~1'` accuracy); exact *BPHS* Ch. 27 *Chesta Kendra*; configurable school toggles (`Ashtakavarga: Parasara vs Phaladeepika/AstroSage`, `Chara Dasa: Parasara vs K.N. Rao`, `Shadbala Drig: BPHS vs Standard`, `Bhava Chalit: Sripati vs Equal`); new modules for **Bhava Chalit & Bhava Bala**, **Ishta/Kashta Phala**, **Vaiseshikamsa (Varga Bheda)**, **Lajjitadi Avasthas**, **Gochara Transits + Vedha + Kaksha + Latta + Tara Bala + 100-Yr Sade Sati Timeline**, **Tajaka Varshaphal** (Solar Return, Muntha, Varsheshwara, Panchavargeeya Bala, 10 Sahams, Tajaka Yogas, Mudda & Patyayini Dasas), **Narayana / Kalachakra / Sudasa / Drigdasa / Shoola / Conditional Nakshatra Dasas + Sudarshana Chakra 3-ring SVG**, **36-Point Ashtakoota Marriage Matching + Avakhada & Tara Chakra**, **144 Bhava-Lord-in-House Effects**, **Classical Remedies (Upaya) & Karakamsa/Ishta Devata**, **Daily Muhurta (Rahu Kalam, Abhijit, Choghadiya)**, **Birth-Time Rectification Sensitivity**, **Pranapada/Indu/Varnada Lagnas & all 5 Kalavelas**, **Kalsarpa + full Nabhasa/BPHS Ch.36 Yogas**, and **Amsayurdaya/Naisargayurdaya**.
- **v1.6.0**: Fixed the root cause of stale old-theme rendering on port `8080` (upgraded to `ThreadingHTTPServer`, disabled Windows `SO_REUSEADDR` double-binding via `SO_EXCLUSIVEADDRUSE`, added `/api/health` + `/api/shutdown` + automatic replacement of stale older Vedic Astrology servers holding port `8080`); replaced clipped CSS table-header tooltips with a viewport-clamped floating tooltip; added shared `parse_birth_datetime()` fixing `H:MM:SS` & fractional seconds in CLI/Web; upgraded `search_cities()` to tokenized multi-word matching; added strict URL parameter validation (`style`, `ayanamsa`, `gender`); fixed trailing slash on out-of-range Dasas; added active tab persistence & live coordinate summary updates; upgraded `Nathonnatha Bala` to use true local solar noon and proportional SVG font scaling on 270px Varga charts.
- **v1.5.0**: Added full beginner-friendly Guidance System (`vedic_astro/guidance.py`: personalized 4-step chart walkthrough, per-tab 10-second explainers, hover tooltips on all technical columns/badges, toggleable Guide Mode, dedicated **Learn & Glossary** tab with 12-House cheat sheet & 43-term searchable glossary, plus `cli.py --guide`); launched new **Celestial Indigo & Gold** default theme (with instant **Midnight Dark** & **Classic Parchment** switcher and theme-matched SVG charts) serving directly on **port 8080**.
- **v1.4.0**: Completed end-to-end textbook validation across PVR Charts 1, 3, 11, and 17 (exact Arudha Padas, Chara Karakas, and Mercury BAV/Trikona Sodhana parity); added Phaladeepika Ch. 6–7 Yogas (`Lagna Adhi`, `Amala/Vasumati from Moon`, `Mahabhagya`, `Sakata` with Kendra cancellation, `Parvata`, `Lakshmi`, `Gouri`, and mutual-Kendra `Neechabhanga`), BPHS Vol. 2 Ch. 46 co-lord modality tie-breaker (`Dual > Fixed > Movable`), and 2nd-cycle Chara Dasa (`12 - n` years up to 120y).
- **v1.3.0**: Full classical verification against all 5 authoritative texts (BPHS Vols. 1–2, P.V.R. Narasimha Rao, Phaladeepika, Brihat Jataka, B.V. Raman Vols. 1–2): corrected 4 BAV cells + added Lagna BAV (`49`), Parasari Trikona Sodhana, full BPHS Ch. 26–27 Shadbala (continuous Nathonnatha, Tribhaga + Jupiter 60, Abda/Masa, declination Ayana `2x` Sun, Ch. 26/27 Drig Bala + Graha Yuddha), all 9 BPHS Ch. 45 Deeptadi Avasthas (`Kopa` + `Vikala`), strict BPHS Ch. 7 Vimsopaka Bala, dynamic Movable-Lagna functional nature, Ketu anti-zodiacal + 3rd-house Vipareeta Argala, B.V. Raman Kuja Dosha exceptions, complete 108-year Ashtottari Dasa, and full Brihat Jataka Ch. 7 Pindayurdaya + Lagnayurdaya + 4 Haranas.
- **v1.2.0**: Refined Web UI with hybrid 184-city picker, quick-pick pills, responsive SVGs, SAV heatmap, and no-cache headers.
- **v1.1.1**: Fixed 13 core calculation, boundary, and UI bugs.
- **v1.1.0**: Integrated 184-city `WORLD_CITIES` database + Dishant default chart + `zoneinfo` DST.
