"""
P.V.R. Narasimha Rao — Vedic Astrology: An Integrated Approach (Parts 2 & 3, Chapters 16–26) Engine.

Implements verbatim, unambiguous systems and worked-example algorithms from:
  - Ch. 16.4 & 16.7 (Vimsottari Variations: Kshema 4th, Utpanna 5th, Adhana 8th, Lagna Vimsottari
                     + birthtime sensitivity m*n/4 days + Rath's Tripod of Life)
  - Ch. 18.5        (Varga Narayana Dasa for any divisional chart D-n, allowing 0y debilitated Cycle 1 -> 12y Cycle 2)
  - Ch. 19          (Lagna Kendradi Rasi Dasa with Saturn/Ketu exceptions)
  - Ch. 22          (Niryaana Shoola Dasa: stronger of 2nd/8th, odd/even direction, Saturn/Ketu exceptions,
                     Sthira 7/8/9y spans, Narayana-style Antardasas & Trishoola/8th-in-D9 flags)
  - Ch. 23.5        (Relative Shoola Dasas: Pitri, Matri, Bhratri, Putra, Dara Shoola + Sthira Karaka trines)
  - Ch. 26.2        (Murthi Nirnaya: Swarna/Rajata/Taamra/Loha forms by Moon house at ingress)
  - Ch. 26.4.2      (11 Special Nakshatras / Taras: Janma..Maanasa)
  - Ch. 26.5        (Nakshatra-based Aspects for all 7 planets)
  - Ch. 26.6        (Transit Constellations & Body Parts — Tables 65–69)
  - Ch. 26.8        (Complete 9x9 Sarvatobhadra Chakra with 28 Nakshatras incl. Abhijit & 3-line directional Vedha
                     + Karma/Dhana special Tithi calculation)
"""

import datetime
from .constants import (
    SIGNS, SIGN_LORDS, NAKSHATRAS, VIMSHOTTARI_ORDER, PLANETS_7, PLANETS_9,
    PLANET_EXALTATION, PLANET_DEBILITATION,
)
from .ephemeris import norm360
from .pvr_analysis import stronger_co_lord_pvr15, stronger_rasi_pvr15

ODD_FOOTED = {0, 1, 2, 6, 7, 8}


def _add_years(dt: datetime.datetime, years: float, year_days: float = 365.2425) -> datetime.datetime:
    return dt + datetime.timedelta(days=years * year_days)


def _sthira_years(s_idx: int) -> int:
    m = s_idx % 3
    return 7 if m == 0 else (8 if m == 1 else 9)


def _narayana_years_pvr18(s: int, planets: dict) -> tuple:
    """Exact PVR Ch. 18.2.2 & Ex. 71 (p. 247) Dasa length (allows 0y in Cycle 1 -> 12y in Cycle 2)."""
    lord = stronger_co_lord_pvr15(s, planets)
    ls = planets[lord]["sign_index"]
    if ls == s:
        yrs = 12
    else:
        yrs = ((ls - s) % 12) if (s in ODD_FOOTED) else ((s - ls) % 12)
    if PLANET_EXALTATION.get(lord, (-1, 0))[0] == ls:
        yrs = min(12, yrs + 1)
    elif PLANET_DEBILITATION.get(lord, (-1, 0))[0] == ls:
        yrs = max(0, yrs - 1)
    return lord, yrs


def _narayana_antardasas_pvr18(
    dasa_sign: int, yrs: float, start_dt: datetime.datetime, planets: dict, year_days: float = 365.2425,
) -> list:
    """Exact PVR Ch. 18.3 (p. 238) Antardasa sequence with Saturn/Ketu exceptions on antardasa seed."""
    if yrs <= 0:
        return []
    ad_seed = stronger_rasi_pvr15(dasa_sign, (dasa_sign + 6) % 12, planets)
    ad_lord = stronger_co_lord_pvr15(ad_seed, planets)
    start_s = planets[ad_lord]["sign_index"]
    step = 1 if (start_s % 2 == 0) else -1
    sat_in = (planets["Saturn"]["sign_index"] == ad_seed)
    ketu_in = (planets["Ketu"]["sign_index"] == ad_seed)
    if sat_in and not ketu_in:
        step = 1
    elif ketu_in and not sat_in:
        step = -step
    sub_y = yrs / 12.0
    cur, out = start_dt, []
    for k in range(12):
        s_i = (start_s + step * k) % 12
        en = _add_years(cur, sub_y, year_days)
        out.append({"sign": SIGNS[s_i], "sign_index": s_i, "start": cur.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d")})
        cur = en
    return out


# ---------------------------------------------------------------------------
# Chapter 16.4 & 16.7 — Vimsottari Variations (Kshema/Utpanna/Adhana/Lagna)
# ---------------------------------------------------------------------------

def compute_vimshottari_variations_pvr16(
    birth_dt: datetime.datetime, moon_lon: float, asc_lon: float, year_days: float = 365.2425,
) -> dict:
    """
    Compute all 4 PVR Ch. 16.4 Vimsottari Dasa variations:
      - Kshema (4th star from Moon — Ayur/longevity)
      - Utpanna (5th star from Moon — Phalita/general)
      - Adhana (8th star from Moon — Ayur/longevity)
      - Lagna Vimsottari (from natal Ascendant longitude)
    Plus Ch. 16.7 birthtime sensitivity (`m * n / 4` days per `m` min error).
    """
    nak_span = 360.0 / 27.0
    vim_map = dict(VIMSHOTTARI_ORDER)
    vim_seq = [x[0] for x in VIMSHOTTARI_ORDER]

    def _build_from(nak_idx: int, rem_frac: float, label: str) -> dict:
        star_name, start_lord = NAKSHATRAS[nak_idx][0], NAKSHATRAS[nak_idx][1]
        idx0 = vim_seq.index(start_lord)
        first_full = vim_map[start_lord]
        bal_yrs = first_full * rem_frac
        cur = birth_dt
        mds = []
        for i in range(9):
            pl = vim_seq[(idx0 + i) % 9]
            dur = bal_yrs if i == 0 else vim_map[pl]
            en = _add_years(cur, dur, year_days)
            mds.append({"lord": pl, "years": round(dur, 4), "start": cur.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d")})
            cur = en
        return {
            "variation": label,
            "starting_star": star_name,
            "first_lord": start_lord,
            "balance_years": round(bal_yrs, 4),
            "error_days_per_1min_birthtime": round(first_full / 4.0, 2),
            "mahadasas": mds,
        }

    m_lon = norm360(moon_lon)
    m_nak = min(26, max(0, int(m_lon // nak_span)))
    m_rem = max(0.0, min(1.0, 1.0 - (m_lon - m_nak * nak_span) / nak_span))

    a_lon = norm360(asc_lon)
    a_nak = min(26, max(0, int(a_lon // nak_span)))
    a_rem = max(0.0, min(1.0, 1.0 - (a_lon - a_nak * nak_span) / nak_span))

    return {
        "kshema_4th_star":   _build_from((m_nak + 3) % 27, m_rem, "Kshema (4th Star from Moon — Longevity)"),
        "utpanna_5th_star":  _build_from((m_nak + 4) % 27, m_rem, "Utpanna (5th Star from Moon — General)"),
        "adhana_8th_star":   _build_from((m_nak + 7) % 27, m_rem, "Adhana (8th Star from Moon — Longevity)"),
        "lagna_vimshottari": _build_from(a_nak, a_rem, "Lagna Vimsottari (from Ascendant)"),
        "tripod_of_life_note": "Rath's Tripod of Life (PVR Ch. 16.5.3): judge Mahadasa from Sun, Antardasa from Moon, Pratyantardasa from Lagna.",
        "source": "PVR Ch. 16.4, 16.5.3 & 16.7",
    }


# ---------------------------------------------------------------------------
# Chapter 18.5 — Varga Narayana Dasa (for D-4, D-7, D-9, D-10, D-12, D-24, etc.)
# ---------------------------------------------------------------------------

def compute_varga_narayana_dasa_pvr18(
    birth_dt: datetime.datetime,
    rasi_asc_sign: int,
    rasi_planets: dict,
    varga_planets: dict,
    varga_div: int,
    year_days: float = 365.2425,
) -> dict:
    """
    Exact Varga Narayana Dasa (PVR Ch. 18.5, pp. 244-249):
      1. Seed house in Rasi = ((varga_div - 1) % 12) + 1 (e.g., D-4->H4, D-9->H9, D-10->H10, D-24->H12).
      2. Find stronger lord of that house in the Rasi chart.
      3. Treat the sign occupied by that lord in D-<varga_div> as effective Lagna.
      4. Compute Narayana Dasa (Cycle 1 & Cycle 2) using the D-<varga_div> planetary positions.
    """
    seed_house = ((varga_div - 1) % 12) + 1
    rasi_house_s = (rasi_asc_sign + seed_house - 1) % 12
    seed_lord = stronger_co_lord_pvr15(rasi_house_s, rasi_planets)
    eff_lagna = varga_planets[seed_lord]

    # Build lightweight divisional planet dicts preserving exact Rasi degree-in-sign for tie-breakers
    v_pl = {
        p: {
            "sign_index": varga_planets[p],
            "longitude": varga_planets[p] * 30.0 + (rasi_planets[p]["longitude"] % 30.0),
            "degree_in_sign": rasi_planets[p]["longitude"] % 30.0,
        }
        for p in PLANETS_9
    }

    seed = stronger_rasi_pvr15(eff_lagna, (eff_lagna + 6) % 12, v_pl)
    step_dir = 1 if ((seed + 8) % 12) in ODD_FOOTED else -1
    sat_in = (v_pl["Saturn"]["sign_index"] == seed)
    ketu_in = (v_pl["Ketu"]["sign_index"] == seed)
    if sat_in and not ketu_in:
        step_dir = 1
        seq = [(seed + i) % 12 for i in range(12)]
    else:
        if ketu_in and not sat_in:
            step_dir = -step_dir
        mod = seed % 3
        if mod == 0:
            seq = [(seed + i * step_dir) % 12 for i in range(12)]
        elif mod == 1:
            seq = [(seed + i * 5 * step_dir) % 12 for i in range(12)]
        else:
            anc_step = -3 if step_dir == 1 else 3
            tri_step = 4 if step_dir == 1 else -4
            seq = [(seed + q * anc_step + t * tri_step) % 12 for q in range(4) for t in range(3)]

    cur, periods = birth_dt, []
    for s_i in seq:
        ld, yrs = _narayana_years_pvr18(s_i, v_pl)
        en = _add_years(cur, yrs, year_days)
        periods.append({
            "sign": SIGNS[s_i], "sign_index": s_i, "lord": ld, "years": yrs, "cycle": 1,
            "start": cur.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d"),
            "antardasas": _narayana_antardasas_pvr18(s_i, yrs, cur, v_pl, year_days),
        })
        cur = en

    second_cycle = []
    for p1 in periods:
        yrs2 = 12 - p1["years"]
        if yrs2 <= 0:
            continue
        en = _add_years(cur, yrs2, year_days)
        second_cycle.append({
            "sign": p1["sign"], "sign_index": p1["sign_index"], "lord": p1["lord"], "years": yrs2, "cycle": 2,
            "start": cur.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d"),
        })
        cur = en

    return {
        "system": f"D-{varga_div} Varga Narayana Dasa (PVR Ch. 18.5)",
        "seed_house_in_rasi": seed_house,
        "seed_lord": seed_lord,
        "effective_lagna": SIGNS[eff_lagna],
        "dasa_seed": SIGNS[seed],
        "periods": periods,
        "second_cycle": second_cycle,
    }


# ---------------------------------------------------------------------------
# Chapter 19 — Lagna Kendradi Rasi Dasa
# ---------------------------------------------------------------------------

def compute_lagna_kendradi_rasi_dasa_pvr19(
    birth_dt: datetime.datetime, asc_sign: int, planets: dict, year_days: float = 365.2425,
) -> dict:
    """
    Exact Lagna Kendradi Rasi Dasa (PVR Ch. 19.2, pp. 259-262):
      - Seed = stronger of Lagna & 7th house.
      - Direction = Forward if seed is odd, Backward if even (with Saturn=Forward, Ketu=Reversed exceptions).
      - Order = Kendras (1,4,7,10), then Panapharas (2,5,8,11), then Apoklimas (3,6,9,12).
      - Durations = Narayana Dasa years.
    """
    seed = stronger_rasi_pvr15(asc_sign, (asc_sign + 6) % 12, planets)
    step = 1 if (seed % 2 == 0) else -1
    sat_in = (planets["Saturn"]["sign_index"] == seed)
    ketu_in = (planets["Ketu"]["sign_index"] == seed)
    if sat_in and not ketu_in:
        step = 1
    elif ketu_in and not sat_in:
        step = -step
    seq = [(seed + step * (base + 3 * k)) % 12 for base in (0, 1, 2) for k in range(4)]
    cur, periods = birth_dt, []
    for s_i in seq:
        ld, yrs = _narayana_years_pvr18(s_i, planets)
        en = _add_years(cur, yrs, year_days)
        periods.append({
            "sign": SIGNS[s_i], "sign_index": s_i, "lord": ld, "years": yrs,
            "start": cur.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d"),
        })
        cur = en
    return {
        "system": "Lagna Kendradi Rasi Dasa (PVR Ch. 19)",
        "seed": SIGNS[seed],
        "direction": "Forward" if step == 1 else "Backward",
        "periods": periods,
    }


# ---------------------------------------------------------------------------
# Chapters 22 & 23.5 — Niryaana Shoola Dasa & Relative Shoola Dasas
# ---------------------------------------------------------------------------

def compute_niryaana_shoola_dasa_pvr22(
    birth_dt: datetime.datetime, asc_sign: int, planets: dict,
    trishoola_rasis: list = None, year_days: float = 365.2425,
) -> dict:
    """
    Exact Niryaana Shoola Dasa (PVR Ch. 22, pp. 273-278):
      - Seed = stronger of 2nd and 8th houses.
      - Odd seed -> Forward, Even seed -> Backward (with Saturn=Forward, Ketu=Reversed exceptions per Ex. 87-88!).
      - Durations = Sthira spans (Movable 7y, Fixed 8y, Dual 9y; total 96y).
      - Antardasas = Narayana-style (12 equal parts = yrs months each).
    """
    h2_s = (asc_sign + 1) % 12
    h8_s = (asc_sign + 7) % 12
    seed = stronger_rasi_pvr15(h2_s, h8_s, planets)
    step = 1 if (seed % 2 == 0) else -1
    sat_in = (planets["Saturn"]["sign_index"] == seed)
    ketu_in = (planets["Ketu"]["sign_index"] == seed)
    if sat_in and not ketu_in:
        step = 1
    elif ketu_in and not sat_in:
        step = -step

    tri_set = set(trishoola_rasis or [])
    cur, periods = birth_dt, []
    for i in range(12):
        s_i = (seed + step * i) % 12
        yrs = _sthira_years(s_i)
        en = _add_years(cur, yrs, year_days)
        periods.append({
            "sign": SIGNS[s_i], "sign_index": s_i, "years": yrs,
            "is_trishoola": (SIGNS[s_i] in tri_set),
            "start": cur.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d"),
            "antardasas": _narayana_antardasas_pvr18(s_i, yrs, cur, planets, year_days),
        })
        cur = en
    return {
        "system": "Niryaana Shoola Dasa (PVR Ch. 22)",
        "seed": SIGNS[seed],
        "direction": "Forward" if step == 1 else "Backward",
        "periods": periods,
    }


def compute_relative_shoola_dasas_pvr23(
    birth_dt: datetime.datetime, asc_sign: int, planets: dict, year_days: float = 365.2425,
) -> dict:
    """
    Relative Shoola Dasas (PVR Ch. 23.5, pp. 285-286):
      - Pitri Shoola (Father: stronger of H9/H3), Matri Shoola (Mother: H4/H10),
        Bhratri Shoola (Siblings: H3/H9), Putra Shoola (Children: H5/H11), Dara Shoola (Spouse: H7/H1).
      - Always regular zodiacal order, 9 years per sign.
    """
    specs = [
        ("pitri_shoola_father",   9, 3),
        ("matri_shoola_mother",   4, 10),
        ("bhratri_shoola_siblings", 3, 9),
        ("putra_shoola_children", 5, 11),
        ("dara_shoola_spouse",    7, 1),
    ]
    out = {}
    for key, h_a, h_b in specs:
        sa = (asc_sign + h_a - 1) % 12
        sb = (asc_sign + h_b - 1) % 12
        seed = stronger_rasi_pvr15(sa, sb, planets)
        cur, periods = birth_dt, []
        for i in range(12):
            s_i = (seed + i) % 12
            en = _add_years(cur, 9.0, year_days)
            periods.append({"sign": SIGNS[s_i], "years": 9, "start": cur.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d")})
            cur = en
        out[key] = {"seed": SIGNS[seed], "periods": periods}
    return out


# ---------------------------------------------------------------------------
# Chapter 26.2, 26.4.2, 26.5, 26.6, 26.8 — Advanced Nakshatra Transits & SBC
# ---------------------------------------------------------------------------

def compute_murthi_nirnaya_pvr26(natal_moon_sign: int, ingress_moon_sign: int) -> dict:
    """Murthi Nirnaya (PVR Ch. 26.2 Table 62, p. 346): Swarna/Rajata/Taamra/Loha."""
    h = ((ingress_moon_sign - natal_moon_sign) % 12) + 1
    if h in (1, 6, 11):   m, mean, eff = "Swarna (Gold)",   "Golden form", "Highly favorable"
    elif h in (2, 5, 9):  m, mean, eff = "Rajata (Silver)", "Silver form", "Favorable"
    elif h in (3, 7, 10): m, mean, eff = "Taamra (Copper)", "Copper form", "Unfavorable"
    else:                 m, mean, eff = "Loha (Iron)",     "Iron form",   "Highly unfavorable"
    return {"moon_house_at_ingress": h, "murthi": m, "meaning": mean, "result": eff, "source": "PVR Ch. 26.2 Table 62"}


_SPECIAL_TARAS_PVR26 = [
    (1,  "Janma",       "General well-being"),
    (4,  "Jaati",       "Community / peers in same profession"),
    (7,  "Naidhana",    "Death / severe suffering"),
    (10, "Karma",       "Profession and workplace"),
    (12, "Desa",        "Country / homeland"),
    (13, "Abhisheka",   "Coronation / power and authority (Rajya)"),
    (16, "Sanghaatika", "Group / social activities"),
    (18, "Saamudaayika","Crowd / collective activities"),
    (19, "Aadhaana",    "Epoch / conception / family well-being"),
    (22, "Vainaasika",  "Destruction (PVR Ch. 26.4.2)"),
    (25, "Maanasa",     "Mind and mental state"),
]


def compute_special_taras_pvr26(natal_moon_lon: float, transit_planets: dict = None) -> dict:
    """All 11 Special Nakshatras / Taras (PVR Ch. 26.4.2, pp. 349-350) + optional transit hits."""
    nak_span = 360.0 / 27.0
    j_idx = min(26, max(0, int(norm360(natal_moon_lon) // nak_span)))
    t_naks = {}
    if transit_planets:
        for p, tp in transit_planets.items():
            t_naks[p] = min(26, max(0, int(norm360(tp["longitude"]) // nak_span)))

    specials = {}
    for off, name, meaning in _SPECIAL_TARAS_PVR26:
        idx = (j_idx + off - 1) % 27
        occ = [p for p, ni in t_naks.items() if ni == idx]
        specials[name] = {
            "offset_from_janma": off,
            "nakshatra_index": idx,
            "nakshatra": NAKSHATRAS[idx][0],
            "meaning": meaning,
            "transiting_planets": occ,
        }
    return {"janma_nakshatra": NAKSHATRAS[j_idx][0], "special_taras": specials, "source": "PVR Ch. 26.4.2"}


_NAK_ASPECT_OFFSETS_PVR26 = {
    "Sun": (14, 15), "Moon": (14, 15), "Mars": (1, 3, 7, 8, 15),
    "Mercury": (1, 15), "Venus": (1, 15), "Jupiter": (10, 15, 19), "Saturn": (3, 5, 15, 19),
}


def compute_nakshatra_aspects_pvr26(transit_planets: dict, natal_moon_lon: float = None) -> dict:
    """Nakshatra-based Aspects (PVR Ch. 26.5, p. 351) for Sun..Saturn."""
    nak_span = 360.0 / 27.0
    j_idx = min(26, max(0, int(norm360(natal_moon_lon) // nak_span))) if natal_moon_lon is not None else None
    spec_by_off = {off: name for off, name, _ in _SPECIAL_TARAS_PVR26}
    out = {}
    for p, offs in _NAK_ASPECT_OFFSETS_PVR26.items():
        if p not in transit_planets:
            continue
        p_ni = min(26, max(0, int(norm360(transit_planets[p]["longitude"]) // nak_span)))
        aspected = []
        for off in offs:
            t_ni = (p_ni + off - 1) % 27
            item = {"nakshatra": NAKSHATRAS[t_ni][0], "offset": off}
            if j_idx is not None:
                from_j = ((t_ni - j_idx) % 27) + 1
                item["from_janma"] = from_j
                if from_j in spec_by_off:
                    item["special_tara"] = spec_by_off[from_j]
            aspected.append(item)
        out[p] = {"occupied": NAKSHATRAS[p_ni][0], "aspected_nakshatras": aspected}
    return out


_BODY_PART_TABLES_PVR26 = {
    "Sun": [
        ((1,), "Mouth/Face", "Destruction"), ((2,3,4,5), "Head", "Influx of wealth"),
        ((6,7,8,9), "Chest", "Victory"), ((10,11,12,13), "Right hand", "Wealth"),
        ((14,15,16,17,18,19), "Two feet", "Poverty"), ((20,21,22,23), "Left hand", "Physical ailments"),
        ((24,25), "Eyes", "Gains"), ((26,27), "Private parts", "Death/crisis"),
    ],
    "Moon": [
        ((1,2), "Face", "Great fear"), ((3,4,5,6), "Head", "Well-being"),
        ((7,8), "Back", "Victory over enemies"), ((9,10), "Eyes", "Comforts and peace"),
        ((11,12,13,14,15), "Heart", "Money"), ((16,17,18), "Left hand", "Quarrels"),
        ((19,20,21,22,23,24), "Two feet", "Going abroad"), ((25,26,27), "Right hand", "Financial gains"),
    ],
    "Mars": [
        ((1,2), "Mouth/Face", "Death/crisis"), ((3,4,5,6,7,8), "Two feet", "Separation"),
        ((9,10,11), "Chest", "Victory"), ((12,13,14,15), "Left hand", "Poverty"),
        ((16,17), "Head", "Gains"), ((18,19,20,21), "Face", "Great fear"),
        ((22,23,24,25), "Right hand", "Well-being"), ((26,27), "Eyes", "Going abroad"),
    ],
    "Benefics": [  # Mercury, Jupiter, Venus
        ((1,2,3), "Head", "Grief"), ((4,5,6), "Face", "Gains"),
        ((7,8,9,10,11,12), "Two hands", "Amassing of wealth"), ((13,14,15,16,17), "Stomach", "Destruction"),
        ((18,19,20), "Private parts", "Misfortune"), ((21,22,23,24,25,26,27), "Two feet", "Honor and fame"),
    ],
    "Malefics": [  # Saturn, Rahu, Ketu
        ((1,), "Face", "Grief"), ((2,3,4,5), "Right hand", "Comforts"),
        ((6,7,8), "Right leg", "Travels"), ((9,10,11), "Left leg", "Destruction"),
        ((12,13,14,15), "Left hand", "Gains"), ((16,17,18,19,20), "Stomach", "Pleasures"),
        ((21,22,23), "Head", "Comforts"), ((24,25), "Eyes", "Comforts"),
        ((26,27), "Back", "Death/crisis"),
    ],
}


def compute_transit_body_parts_pvr26(natal_moon_lon: float, transit_planets: dict) -> dict:
    """Transit Constellations & Body Parts (PVR Ch. 26.6 Tables 65–69, pp. 352-354)."""
    nak_span = 360.0 / 27.0
    j_idx = min(26, max(0, int(norm360(natal_moon_lon) // nak_span)))
    out = {}
    for p in PLANETS_9:
        if p not in transit_planets:
            continue
        t_idx = min(26, max(0, int(norm360(transit_planets[p]["longitude"]) // nak_span)))
        dist = ((t_idx - j_idx) % 27) + 1
        tbl_key = p if p in ("Sun", "Moon", "Mars") else ("Benefics" if p in ("Mercury", "Jupiter", "Venus") else "Malefics")
        body_part, result = "Unknown", ""
        for rng, bp, res in _BODY_PART_TABLES_PVR26[tbl_key]:
            if dist in rng:
                body_part, result = bp, res
                break
        out[p] = {"nakshatra_from_janma": dist, "body_part": body_part, "standard_result": result}
    return out


# ---------------------------------------------------------------------------
# Chapter 26.8 — Complete 9x9 Sarvatobhadra Chakra (Figure 3, pp. 357-362)
# ---------------------------------------------------------------------------

# Exact 9x9 grid (row 0 = North, row 8 = South, col 0 = West, col 8 = East) verbatim from PVR Fig. 3 p. 357
_SBC_GRID = [
    ["V:ee",    "N:Dhanishtha", "N:Shatabhisha", "N:Purva Bhadrapada", "N:Uttara Bhadrapada", "N:Revati",  "N:Ashwini", "N:Bharani", "V:a"],
    ["N:Shravana", "V:rii",     "C:g",           "C:s",                "C:d",                 "C:ch",      "C:l",       "V:u",       "N:Krittika"],
    ["N:Abhijit",  "C:kh",      "V:ai",          "R:Aquarius",         "R:Pisces",            "R:Aries",   "V:a2",      "C:v",       "N:Rohini"],
    ["N:Uttara Ashadha", "C:j", "R:Capricorn",   "V:ah",               "T:Rikta|Fri",         "V:o",       "R:Taurus",  "C:k",       "N:Mrigashira"],
    ["N:Purva Ashadha",  "C:bh","R:Sagittarius", "T:Jaya|Thu",         "T:Poorna|Sat",        "T:Nanda|Sun/Tue", "R:Gemini", "C:h",   "N:Ardra"],
    ["N:Mula",     "C:y",       "R:Scorpio",     "V:am",               "T:Bhadra|Mon/Wed",    "V:au",      "R:Cancer",  "C:d_alv",   "N:Punarvasu"],
    ["N:Jyeshtha", "C:n",       "V:e",           "R:Libra",            "R:Virgo",             "R:Leo",     "V:luu",     "C:m",       "N:Pushya"],
    ["N:Anuradha", "V:ri",      "C:t",           "C:r",                "C:p",                 "C:t_alv",   "C:m2",      "V:uu",      "N:Ashlesha"],
    ["V:i",     "N:Vishakha",   "N:Swati",       "N:Chitra",           "N:Hasta",             "N:Uttara Phalguni", "N:Purva Phalguni", "N:Magha", "V:aa"],
]

_SBC_NAK_POS = {}
for _r in range(9):
    for _c in range(9):
        if _SBC_GRID[_r][_c].startswith("N:"):
            _SBC_NAK_POS[_SBC_GRID[_r][_c][2:]] = (_r, _c)


def _lon_to_sbc_nakshatra(lon: float) -> str:
    """Map sidereal longitude to 28-nakshatra SBC star (Abhijit = 4th pada of Uttara Ashadha: 276°40'–280°00')."""
    l = norm360(lon)
    if (276.0 + 2.0 / 3.0) <= l < 280.0:
        return "Abhijit"
    idx = min(26, max(0, int(l // (360.0 / 27.0))))
    return NAKSHATRAS[idx][0]


def sbc_vedha_from_nakshatra_pvr26(nak_name: str) -> dict:
    """
    Compute the exact 3-line Sarvatobhadra Chakra Vedha rays from any of the 28 Nakshatras
    (PVR Ch. 26.8, pp. 357-359): 1 straight orthogonal ray + 2 inward diagonal rays.
    """
    if nak_name not in _SBC_NAK_POS:
        return {"nakshatra": nak_name, "vedha_cells": [], "vedha_nakshatras": [], "vedha_rasis": [], "vedha_tithis": []}
    r0, c0 = _SBC_NAK_POS[nak_name]
    if r0 == 0:    # North border -> straight South + SW + SE
        dirs = [(1, 0), (1, -1), (1, 1)]
    elif r0 == 8:  # South border -> straight North + NW + NE
        dirs = [(-1, 0), (-1, -1), (-1, 1)]
    elif c0 == 0:  # West border -> straight East + NE + SE
        dirs = [(0, 1), (-1, 1), (1, 1)]
    else:          # East border (c0 == 8) -> straight West + NW + SW
        dirs = [(0, -1), (-1, -1), (1, -1)]

    cells = []
    for dr, dc in dirs:
        r, c = r0 + dr, c0 + dc
        while 0 <= r < 9 and 0 <= c < 9:
            cells.append(_SBC_GRID[r][c])
            r += dr
            c += dc

    return {
        "nakshatra": nak_name,
        "vedha_cells": cells,
        "vedha_nakshatras": [x[2:] for x in cells if x.startswith("N:")],
        "vedha_rasis": [x[2:] for x in cells if x.startswith("R:")],
        "vedha_tithis": [x[2:] for x in cells if x.startswith("T:")],
    }


def compute_sarvatobhadra_chakra_pvr26(
    natal_asc_sign: int, natal_planets: dict, panchanga: dict, transit_planets: dict = None,
) -> dict:
    """
    Sarvatobhadra Chakra natal reference map + transit Vedha hit summary (PVR Ch. 26.8, pp. 357-362),
    including Karma Tithi (10x Moon-Sun) & Dhana Tithi (2x Moon-Sun).
    """
    sun_lon = natal_planets["Sun"]["longitude"]
    moon_lon = natal_planets["Moon"]["longitude"]
    diff_ms = norm360(moon_lon - sun_lon)

    def _tithi_group(t_num: int) -> str:
        rem = ((t_num - 1) % 5) + 1
        return {1: "Nanda", 2: "Bhadra", 3: "Jaya", 4: "Rikta", 5: "Poorna"}[rem]

    janma_tithi = panchanga["tithi"]["number"]
    karma_tithi = min(30, int(norm360(diff_ms * 10.0) // 12.0) + 1)
    dhana_tithi = min(30, int(norm360(diff_ms * 2.0) // 12.0) + 1)

    natal_refs = {
        "janma_nakshatra": _lon_to_sbc_nakshatra(moon_lon),
        "lagna_rasi": SIGNS[natal_asc_sign],
        "janma_vara": panchanga["vara"]["name"],
        "janma_tithi": {"number": janma_tithi, "group": _tithi_group(janma_tithi)},
        "karma_tithi": {"number": karma_tithi, "group": _tithi_group(karma_tithi)},
        "dhana_tithi": {"number": dhana_tithi, "group": _tithi_group(dhana_tithi)},
    }

    transit_vedhas = {}
    if transit_planets:
        for p, tp in transit_planets.items():
            sn = _lon_to_sbc_nakshatra(tp["longitude"])
            v = sbc_vedha_from_nakshatra_pvr26(sn)
            hits = []
            if natal_refs["janma_nakshatra"] in v["vedha_nakshatras"]:
                hits.append("Janma Nakshatra")
            if natal_refs["lagna_rasi"] in v["vedha_rasis"]:
                hits.append("Lagna Rasi")
            if any(natal_refs["janma_tithi"]["group"] in t for t in v["vedha_tithis"]):
                hits.append(f"Janma Tithi ({natal_refs['janma_tithi']['group']})")
            transit_vedhas[p] = {"transit_sbc_nakshatra": sn, "vedha_hits_on_natal": hits, **v}

    return {"natal_references": natal_refs, "transit_vedhas": transit_vedhas, "source": "PVR Ch. 26.8"}
