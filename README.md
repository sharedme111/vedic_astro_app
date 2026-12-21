# Vedic Astrology (Jyotish) Python App — Built From Scratch

A complete, **zero-dependency pure-Python** Vedic Astrology (Jyotish) engine, CLI, and interactive Web App built from scratch using classical principles from:
- *Brihat Parasara Hora Sastra (BPHS)* (R. Santhanam translation, Vols. 1 & 2)
- *Vedic Astrology: An Integrated Approach* (P.V.R. Narasimha Rao)
- *Phaladeepika* (Mantreswara)
- *Brihat Jataka* (Varahamihira)
- *How to Judge a Horoscope* (Dr. B.V. Raman, Vols. 1 & 2)

No C compiler, no `pyswisseph`, and no third-party `pip` packages are required — runs on Python 3.9+ standard library out of the box!

## Highlights
- **181-City World Database (`vedic_astro/cities.py`)**: Full `WORLD_CITIES` list with `[0] = Morbi, Gujarat, India`, `[1] = Ahmedabad, Gujarat, India`, alias lookup (`Bombay`, `Karol Bagh`, `Baroda`, `Kashi`, etc.), and automatic historical DST resolution via Python `zoneinfo` + optional manual `tzOverride`.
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
