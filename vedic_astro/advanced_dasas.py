"""
Advanced Parasari & Jaimini Dasa Systems & Sudarshana Chakra:
  - Narayana Dasa (PVR Ch. 18)
  - Kalachakra Dasa (BPHS Vol. 2 Ch. 46 / PVR Ch. 24)
  - Sudasa (PVR Ch. 20)
  - Drigdasa (PVR Ch. 21)
  - Shoola Dasa (PVR Ch. 23)
  - Sudarshana Chakra (BPHS Vol. 2 Ch. 74 / PVR Ch. 31) + 3-ring SVG renderer
"""

import datetime
import html
import math
from .constants import SIGNS, SIGN_SHORT, PLANET_SHORT, PLANETS_9, PLANET_EXALTATION, PLANET_DEBILITATION
from .ephemeris import norm360
from .special_points import stronger_co_lord
from .strengths import rasi_drishti_signs

ODD_FOOTED = {0, 1, 2, 6, 7, 8}
KCD_YEARS = [7, 16, 9, 21, 5, 9, 16, 7, 10, 4, 4, 10]
# Exact 4-group Kalachakra Dasa sequences verbatim from PVR Tables 44-47 (pp. 291-292)
_KCD_SAVYA_1 = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8],      # Pada 1 (100y)
    [9, 10, 11, 7, 6, 5, 3, 4, 2],    # Pada 2 (85y)
    [1, 0, 11, 10, 9, 8, 0, 1, 2],    # Pada 3 (83y)
    [3, 4, 5, 6, 7, 8, 9, 10, 11],    # Pada 4 (86y)
]
_KCD_SAVYA_2 = [
    [7, 6, 5, 3, 4, 2, 1, 0, 11],     # Pada 1 (100y)
    [10, 9, 8, 0, 1, 2, 3, 4, 5],     # Pada 2 (85y)
    [6, 7, 8, 9, 10, 11, 7, 6, 5],    # Pada 3 (83y)
    [3, 4, 2, 1, 0, 11, 10, 9, 8],    # Pada 4 (86y)
]
_KCD_APASAVYA_1 = [
    [8, 9, 10, 11, 0, 1, 2, 4, 3],    # Pada 1 (86y)
    [5, 6, 7, 11, 10, 9, 8, 7, 6],    # Pada 2 (83y)
    [5, 4, 3, 2, 1, 0, 8, 9, 10],     # Pada 3 (85y)
    [11, 0, 1, 2, 4, 3, 5, 6, 7],     # Pada 4 (100y)
]
_KCD_APASAVYA_2 = [
    [11, 10, 9, 8, 7, 6, 5, 4, 3],    # Pada 1 (86y)
    [2, 1, 0, 8, 9, 10, 11, 0, 1],    # Pada 2 (83y)
    [2, 4, 3, 5, 6, 7, 11, 10, 9],    # Pada 3 (85y)
    [8, 7, 6, 5, 4, 3, 2, 1, 0],      # Pada 4 (100y)
]
_SAVYA_1_NAKS = {0, 2, 6, 8, 12, 14, 18, 20, 24, 26}   # BPHS Vol. 2 Ch. 46 v.57-58 (10 Savya-1 stars incl. Revati)
_SAVYA_2_NAKS = {1, 7, 13, 19, 25}                      # BPHS Vol. 2 Ch. 46 v.65 (5 Savya-2 stars)
_APASAVYA_1_NAKS = {3, 9, 15, 21}                       # Table 46
_APASAVYA_2_NAKS = {4, 5, 10, 11, 16, 17, 22, 23}       # Table 47


def _add_years(dt: datetime.datetime, years: float, year_days: float = 365.2425) -> datetime.datetime:
    return dt + datetime.timedelta(days=years * year_days)


def _stronger_sign(s1: int, s2: int, planets: dict) -> int:
    c1 = sum(1 for p in PLANETS_9 if planets[p]["sign_index"] == s1)
    c2 = sum(1 for p in PLANETS_9 if planets[p]["sign_index"] == s2)
    if c1 != c2:
        return s1 if c1 > c2 else s2
    e1 = any(PLANET_EXALTATION.get(p, (-1, 0))[0] == s1 and planets[p]["sign_index"] == s1 for p in PLANETS_9)
    e2 = any(PLANET_EXALTATION.get(p, (-1, 0))[0] == s2 and planets[p]["sign_index"] == s2 for p in PLANETS_9)
    if e1 != e2:
        return s1 if e1 else s2
    if (s1 % 3) != (s2 % 3):
        return s1 if (s1 % 3) > (s2 % 3) else s2
    return s1


def _rasi_dasa_years(s: int, planets: dict) -> tuple:
    lord = stronger_co_lord(s, planets)
    ls = planets[lord]["sign_index"]
    yrs = 12 if ls == s else ((ls - s) % 12 if s in ODD_FOOTED else (s - ls) % 12)
    if PLANET_EXALTATION.get(lord, (-1, 0))[0] == ls:
        yrs = min(12, yrs + 1)
    elif PLANET_DEBILITATION.get(lord, (-1, 0))[0] == ls:
        yrs = max(1, yrs - 1)
    return lord, yrs


def _rasi_antardasas(
    dasa_sign: int,
    yrs: float,
    start_dt: datetime.datetime,
    planets: dict,
    year_days: float = 365.2425,
    narayana_mode: bool = False,
) -> list:
    """
    Compute 12 equal Antardasas (each yrs/12 years = yrs months) for a Rasi Dasa period:
      - Narayana Dasa (PVR Ch. 18.3): starts from the sign occupied by the lord of the
        stronger of (dasa_sign, 7th from dasa_sign); direction follows stronger sign's parity.
      - Drigdasa (PVR Ch. 21): starts from dasa_sign; direction follows dasa_sign's parity.
    """
    if yrs <= 0:
        return []
    if narayana_mode:
        strong_s = _stronger_sign(dasa_sign, (dasa_sign + 6) % 12, planets)
        strong_lord = stronger_co_lord(strong_s, planets)
        ad_start_sign = planets[strong_lord]["sign_index"]
        ad_step = 1 if strong_s in ODD_FOOTED else -1
    else:
        ad_start_sign = dasa_sign
        ad_step = 1 if dasa_sign in ODD_FOOTED else -1

    ad_days = (yrs / 12.0) * year_days
    cur = start_dt
    ads = []
    for k in range(12):
        ad_s = (ad_start_sign + k * ad_step) % 12
        ad_en = cur + datetime.timedelta(days=ad_days)
        ads.append({
            "sign": SIGNS[ad_s],
            "sign_index": ad_s,
            "start": cur.strftime("%Y-%m-%d"),
            "end": ad_en.strftime("%Y-%m-%d"),
        })
        cur = ad_en
    return ads


def compute_narayana_dasa(birth_dt: datetime.datetime, asc_sign: int, planets: dict, year_days: float = 365.2425) -> dict:
    """
    Compute full 2-cycle (144-year) Narayana Dasa with Antardasas verbatim per PVR Ch. 18 (Table 40):
      - Cycle 1 (`periods`): 12 signs with computed lengths (1..12y).
      - Cycle 2 (`second_cycle`): same sequence with complementary lengths (12 - cycle1_years),
        skipping signs that already ran 12 years in Cycle 1.
    """
    seed = _stronger_sign(asc_sign, (asc_sign + 6) % 12, planets)
    step_dir = 1 if ((seed + 8) % 12) in ODD_FOOTED else -1
    sat_in, ketu_in = (planets["Saturn"]["sign_index"] == seed), (planets["Ketu"]["sign_index"] == seed)
    if sat_in and not ketu_in:
        step_dir = 1
        prog_type = "Regular (Saturn Exception)"
        seq = [(seed + i) % 12 for i in range(12)]
    else:
        if ketu_in and not sat_in:
            step_dir = -step_dir
        mod = seed % 3
        if mod == 0:
            prog_type, seq = "Brahma (Regular)", [(seed + i * step_dir) % 12 for i in range(12)]
        elif mod == 1:
            prog_type, seq = "Shiva (Every 6th)", [(seed + i * 5 * step_dir) % 12 for i in range(12)]
        else:
            prog_type = "Vishnu (Trinal)"
            anchor_step = -3 if step_dir == 1 else 3
            trine_step = 4 if step_dir == 1 else -4
            seq = [
                (seed + q * anchor_step + t * trine_step) % 12
                for q in range(4) for t in range(3)
            ]

    cursor, periods = birth_dt, []
    for s in seq:
        lord, yrs = _rasi_dasa_years(s, planets)
        en = _add_years(cursor, yrs, year_days)
        periods.append({
            "sign": SIGNS[s], "sign_index": s, "lord": lord, "years": yrs, "cycle": 1,
            "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d"),
            "antardasas": _rasi_antardasas(s, yrs, cursor, planets, year_days, narayana_mode=True),
        })
        cursor = en

    # Cycle 2 (PVR Ch. 18.2.2: 12 - cycle1_years so Cycle 1 + Cycle 2 = 144 years)
    second_cycle = []
    for p1 in periods:
        yrs2 = 12 - p1["years"]
        if yrs2 <= 0:
            continue
        s = p1["sign_index"]
        en = _add_years(cursor, yrs2, year_days)
        second_cycle.append({
            "sign": p1["sign"], "sign_index": s, "lord": p1["lord"], "years": yrs2, "cycle": 2,
            "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d"),
            "antardasas": _rasi_antardasas(s, yrs2, cursor, planets, year_days, narayana_mode=True),
        })
        cursor = en

    return {
        "system": "Narayana Dasa (Rasi)",
        "seed": SIGNS[seed],
        "progression": prog_type,
        "direction": "Forward" if step_dir == 1 else "Backward",
        "periods": periods,
        "second_cycle": second_cycle,
    }


def compute_kalachakra_dasa(birth_dt: datetime.datetime, moon_lon: float, year_days: float = 365.2425) -> dict:
    nak_span = 360.0 / 27.0
    pada_span = nak_span / 4.0
    lon = norm360(moon_lon)
    nak_idx = min(26, max(0, int(lon // nak_span)))
    pada_idx = min(3, max(0, int((lon - nak_idx * nak_span) // pada_span)))
    pada_frac = max(0.0, min(1.0 - 1e-12, (lon - (nak_idx * nak_span + pada_idx * pada_span)) / pada_span))
    if nak_idx in _SAVYA_1_NAKS:
        is_savya, sub_group, seq = True, "Savya-1 (Clockwise)", _KCD_SAVYA_1[pada_idx]
    elif nak_idx in _SAVYA_2_NAKS:
        is_savya, sub_group, seq = True, "Savya-2 (Clockwise)", _KCD_SAVYA_2[pada_idx]
    elif nak_idx in _APASAVYA_1_NAKS:
        is_savya, sub_group, seq = False, "Apasavya-1 (Anti-Clockwise)", _KCD_APASAVYA_1[pada_idx]
    else:
        is_savya, sub_group, seq = False, "Apasavya-2 (Anti-Clockwise)", _KCD_APASAVYA_2[pada_idx]
    paramayush = sum(KCD_YEARS[s] for s in seq)
    cursor = _add_years(birth_dt, -(paramayush * pada_frac), year_days)
    periods, prev_s = [], None
    for s in seq:
        yrs = KCD_YEARS[s]
        en = _add_years(cursor, yrs, year_days)
        gati = "Normal"
        if prev_s is not None:
            if (prev_s, s) in ((11, 7), (7, 11), (8, 0), (0, 8)):
                gati = "Simhavalokana (Lion)"
            elif (prev_s, s) in ((5, 3), (3, 5), (4, 2), (2, 4)):
                gati = "Manduki (Frog)"
            elif is_savya and ((s - prev_s) % 12) == 11:
                gati = "Markati (Monkey)"
        if en > birth_dt:
            k_ads = []
            ad_cur = cursor
            s_pos = seq.index(s) if s in seq else 0
            for j in range(9):
                ad_s = seq[(s_pos + j) % 9]
                ad_yrs = yrs * (KCD_YEARS[ad_s] / float(paramayush))
                ad_en = _add_years(ad_cur, ad_yrs, year_days)
                if ad_en > birth_dt and ad_cur < en:
                    k_ads.append({
                        "sign": SIGNS[ad_s],
                        "start": max(ad_cur, birth_dt).strftime("%Y-%m-%d"),
                        "end": min(ad_en, en).strftime("%Y-%m-%d"),
                    })
                ad_cur = ad_en
            periods.append({
                "sign": SIGNS[s], "sign_index": s, "years": yrs, "gati": gati,
                "start": max(cursor, birth_dt).strftime("%Y-%m-%d"),
                "end": en.strftime("%Y-%m-%d"),
                "antardasas": k_ads,
            })
        cursor, prev_s = en, s
    return {
        "system": "Kalachakra Dasa",
        "group": sub_group,
        "paramayush": paramayush,
        "deha": SIGNS[seq[0]] if is_savya else SIGNS[seq[-1]],
        "jeeva": SIGNS[seq[-1]] if is_savya else SIGNS[seq[0]],
        "periods": periods,
    }


def compute_sudasa(birth_dt: datetime.datetime, sree_lagna_lon: float, planets: dict, year_days: float = 365.2425) -> dict:
    sl_sign = int(norm360(sree_lagna_lon) // 30.0)
    rem = (30.0 - (norm360(sree_lagna_lon) % 30.0)) / 30.0
    step = 1 if (sl_sign % 2 == 0) else -1
    seq = [(sl_sign + step * (base + k)) % 12 for base in (0, 1, 2) for k in (0, 3, 6, 9)]
    cursor, periods = birth_dt, []
    for i, s in enumerate(seq):
        lord, fy = _rasi_dasa_years(s, planets)
        yrs = round(fy * rem, 2) if i == 0 else fy
        en = _add_years(cursor, yrs, year_days)
        periods.append({"sign": SIGNS[s], "sign_index": s, "lord": lord, "years": yrs, "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d")})
        cursor = en
    return {"system": "Sudasa (Sree Lagna Wealth Dasa)", "sree_lagna": SIGNS[sl_sign], "periods": periods}


def compute_drigdasa(birth_dt: datetime.datetime, asc_sign: int, planets: dict, year_days: float = 365.2425) -> dict:
    """
    Compute full 2-cycle (144-year) Drigdasa with Antardasas verbatim per PVR Ch. 21.2 (pp. 267-270)
    & BPHS Vol. 2 Ch. 46 v.185-186:
      - Anchors ALWAYS advance zodiacally: 9th house, 10th house, 11th house (3 groups x 4 = 12 periods).
      - Cycle 2 (`second_cycle`) repeats with complementary (12 - cycle1_years) durations.
    """
    seed = (asc_sign + 8) % 12
    seq = []
    for off in (0, 1, 2):  # 9th, 10th, 11th houses
        anc = (seed + off) % 12
        anc_step = 1 if anc in ODD_FOOTED else -1
        asps = sorted(rasi_drishti_signs(anc), key=lambda x: ((x - anc) % 12) if anc_step == 1 else ((anc - x) % 12))
        seq.append(anc)
        seq.extend(asps)

    cursor, periods = birth_dt, []
    for s in seq:
        lord, yrs = _rasi_dasa_years(s, planets)
        en = _add_years(cursor, yrs, year_days)
        periods.append({
            "sign": SIGNS[s], "sign_index": s, "lord": lord, "years": yrs, "cycle": 1,
            "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d"),
            "antardasas": _rasi_antardasas(s, yrs, cursor, planets, year_days, narayana_mode=False),
        })
        cursor = en

    second_cycle = []
    for p1 in periods:
        yrs2 = 12 - p1["years"]
        if yrs2 <= 0:
            continue
        s = p1["sign_index"]
        en = _add_years(cursor, yrs2, year_days)
        second_cycle.append({
            "sign": p1["sign"], "sign_index": s, "lord": p1["lord"], "years": yrs2, "cycle": 2,
            "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d"),
            "antardasas": _rasi_antardasas(s, yrs2, cursor, planets, year_days, narayana_mode=False),
        })
        cursor = en

    return {
        "system": "Drigdasa (Spiritual Evolution)",
        "seed": SIGNS[seed],
        "periods": periods,
        "second_cycle": second_cycle,
    }


def compute_shoola_dasa(birth_dt: datetime.datetime, asc_sign: int, planets: dict, year_days: float = 365.2425) -> dict:
    """Compute Shoola Dasa verbatim per PVR Ch. 23.2 (p. 281): stronger of 1st/7th, ALWAYS regular forward order, 9y each."""
    seed = _stronger_sign(asc_sign, (asc_sign + 6) % 12, planets)
    cursor, periods = birth_dt, []
    for i in range(12):
        s = (seed + i) % 12
        en = _add_years(cursor, 9.0, year_days)
        periods.append({"sign": SIGNS[s], "sign_index": s, "years": 9, "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d")})
        cursor = en
    return {"system": "Shoola Dasa (108-Year Ayur Dasa)", "seed": SIGNS[seed], "periods": periods}


def compute_sudarshana_chakra(birth_dt: datetime.datetime, asc_sign: int, planets: dict, target_dt: datetime.datetime = None) -> dict:
    if target_dt is None:
        target_dt = datetime.datetime.now()
    age_f = max(0.0, (target_dt - birth_dt).total_seconds() / 86400.0) / 365.2425
    yr_n = int(age_f) + 1
    mo_f = (age_f - int(age_f)) * 12.0
    mo_n = min(12, int(mo_f) + 1)
    dy_n = min(12, int((mo_f - int(mo_f)) * 12.0) + 1)

    def _p(base):
        ys = (base + yr_n - 1) % 12
        ms = (ys + mo_n - 1) % 12
        ds = (ms + dy_n - 1) % 12
        return {"year_sign": SIGNS[ys], "month_sign": SIGNS[ms], "day_sign": SIGNS[ds]}

    return {
        "target_date": target_dt.strftime("%Y-%m-%d"),
        "running_year_of_life": yr_n, "running_month_in_year": mo_n,
        "from_lagna": _p(asc_sign),
        "from_moon": _p(planets["Moon"]["sign_index"]),
        "from_sun": _p(planets["Sun"]["sign_index"]),
    }


def render_sudarshana_svg(asc_sign: int, planets: dict, size: int = 380, theme: str = "celestial") -> str:
    moon_s, sun_s = planets["Moon"]["sign_index"], planets["Sun"]["sign_index"]
    dark = (theme == "midnight")
    bg = "#0f172a" if dark else "#fcfcff"
    stroke = "#f59e0b" if dark else "#4338ca"
    rf = ["#172036", "#131c31", "#0f172a"] if dark else ["#eef2ff", "#f8faff", "#ffffff"]
    txt_col = "#f1f5f9" if dark else "#1e1b4b"
    sign_col = "#fbbf24" if dark else "#b45309"
    cx = cy = size / 2.0
    r0, r1, r2, r3 = size * 0.14, size * 0.26, size * 0.37, size * 0.48
    by_sign = {i: [] for i in range(12)}
    for p in PLANETS_9:
        tag = PLANET_SHORT[p]
        if planets[p].get("retrograde") and p not in ("Sun", "Moon"):
            tag += "(R)"
        by_sign[planets[p]["sign_index"]].append(tag)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}" style="width:100%;max-width:{size}px;height:auto;display:block;margin:0 auto;font-family:system-ui,-apple-system,sans-serif;">',
        f'<circle cx="{cx}" cy="{cy}" r="{r3}" fill="{rf[2]}" stroke="{stroke}" stroke-width="2"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{r2}" fill="{rf[1]}" stroke="{stroke}" stroke-width="1.3"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{r1}" fill="{rf[0]}" stroke="{stroke}" stroke-width="1.3"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{r0}" fill="{bg}" stroke="{stroke}" stroke-width="1.5"/>',
    ]
    for h in range(12):
        ang = math.radians(-105.0 - h * 30.0)
        parts.append(f'<line x1="{cx + r0*math.cos(ang):.1f}" y1="{cy + r0*math.sin(ang):.1f}" x2="{cx + r3*math.cos(ang):.1f}" y2="{cy + r3*math.sin(ang):.1f}" stroke="{stroke}" stroke-width="1" opacity="0.7"/>')
        ma = math.radians(-90.0 - h * 30.0)
        for rad_mid, base_s in (((r0+r1)/2, asc_sign), ((r1+r2)/2, moon_s), ((r2+r3)/2, sun_s)):
            s_idx = (base_s + h) % 12
            px, py = cx + rad_mid * math.cos(ma), cy + rad_mid * math.sin(ma)
            pl_str = " ".join(by_sign[s_idx][:3])
            parts.append(f'<text x="{px:.1f}" y="{py - 3:.1f}" text-anchor="middle" font-size="8.5" font-weight="700" fill="{sign_col}">{SIGN_SHORT[s_idx]}</text>')
            if pl_str:
                parts.append(f'<text x="{px:.1f}" y="{py + 7:.1f}" text-anchor="middle" font-size="8" font-weight="600" fill="{txt_col}">{html.escape(pl_str)}</text>')
    parts.append(f'<text x="{cx}" y="{cy - 4}" text-anchor="middle" font-size="10.5" font-weight="800" fill="{txt_col}">Sudarshana</text>')
    parts.append(f'<text x="{cx}" y="{cy + 9}" text-anchor="middle" font-size="8" fill="{sign_col}">Lag / Mo / Su</text>')
    parts.append("</svg>")
    return "\n".join(parts)
