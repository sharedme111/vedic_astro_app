"""
Longevity (Ayurdaya) & Maraka Analysis.
Based on BPHS Ch. 43-44, Brihat Jataka Ch. 7, P.V.R. Narasimha Rao Ch. 25,
and B.V. Raman (How to Judge a Horoscope Vols. 1 & 2).
"""

from .constants import SIGNS, SIGN_LORDS, SIGN_MODALITIES, PLANETS_7, PLANET_EXALTATION, PLANET_DEBILITATION
from .ephemeris import norm180


def _pair_category(mod1: str, mod2: str) -> str:
    """Method of Three Pairs (BPHS / Jaimini / PVR Narasimha Rao Ch. 25)."""
    pair = {mod1, mod2}
    if mod1 == mod2:
        if mod1 == "Movable": return "Long"
        if mod1 == "Fixed":   return "Short"
        return "Medium"
    if pair == {"Movable", "Fixed"}: return "Medium"
    if pair == {"Movable", "Dual"}:  return "Short"
    return "Long"  # Fixed + Dual


def compute_longevity_and_marakas(asc_sign: int, planets: dict, special_lagnas: dict) -> dict:
    """
    1. Method of Three Pairs (Lagna Lord & 8th Lord; Moon & Saturn; Lagna & Hora Lagna)
       -> Alpayu (Short: 0-36), Madhyayu (Medium: 36-72), Purnayu (Long: 72-108).
    2. Maraka (death-inflicting) planets (2nd & 7th lords and occupants).
    3. Classical Pindayurdaya (Brihat Jataka Ch. 7) baseline years.
    """
    l1 = SIGN_LORDS[asc_sign]
    l8 = SIGN_LORDS[(asc_sign + 7) % 12]

    m_p1 = _pair_category(SIGN_MODALITIES[planets[l1]["sign_index"]], SIGN_MODALITIES[planets[l8]["sign_index"]])
    m_p2 = _pair_category(SIGN_MODALITIES[planets["Moon"]["sign_index"]], SIGN_MODALITIES[planets["Saturn"]["sign_index"]])
    hl_sign = special_lagnas["Hora Lagna"]["sign_index"]
    m_p3 = _pair_category(SIGN_MODALITIES[asc_sign], SIGN_MODALITIES[hl_sign])

    votes = [m_p1, m_p2, m_p3]
    if votes.count("Long") >= 2:
        span, yrs_range = "Purnayu (Long Life)", "72 - 108 years"
    elif votes.count("Medium") >= 2:
        span, yrs_range = "Madhyayu (Medium Life)", "36 - 72 years"
    elif votes.count("Short") >= 2:
        span, yrs_range = "Alpayu (Short Life)", "0 - 36 years"
    else:
        # All three different -> take Pair 3 (Lagna & Hora Lagna) per Jaimini/Rao
        mapping = {"Long": ("Purnayu (Long Life)", "72 - 108 years"), "Medium": ("Madhyayu (Medium Life)", "36 - 72 years"), "Short": ("Alpayu (Short Life)", "0 - 36 years")}
        span, yrs_range = mapping[m_p3]

    # Maraka planets (2nd & 7th house lords & occupants)
    l2 = SIGN_LORDS[(asc_sign + 1) % 12]
    l7 = SIGN_LORDS[(asc_sign + 6) % 12]
    occ_2 = [p for p in PLANETS_7 if ((planets[p]["sign_index"] - asc_sign) % 12) + 1 == 2]
    occ_7 = [p for p in PLANETS_7 if ((planets[p]["sign_index"] - asc_sign) % 12) + 1 == 7]
    marakas = sorted(set([l2, l7] + occ_2 + occ_7))

    # Pindayurdaya (Brihat Jataka Ch. 7 v.1): max years at deep exaltation -> half at deep debilitation
    max_pinda = {"Sun": 19, "Moon": 25, "Mars": 15, "Mercury": 12, "Jupiter": 15, "Venus": 21, "Saturn": 20}
    pinda_breakdown = {}
    pinda_total = 0.0
    for p in PLANETS_7:
        ex_s, ex_d = PLANET_EXALTATION[p]
        ex_lon = ex_s * 30.0 + ex_d
        dist_from_ex = abs(norm180(planets[p]["longitude"] - ex_lon))  # 0..180
        # Full at exaltation (0), half at debilitation (180)
        factor = 1.0 - (dist_from_ex / 360.0)
        yrs = max_pinda[p] * factor
        # Simple Chakrapatha Harana (reduction for planets in visible/invisible western houses 7-12)
        h_num = ((planets[p]["sign_index"] - asc_sign) % 12) + 1
        if h_num == 12: yrs *= 0.5
        elif h_num == 11: yrs *= 0.75
        pinda_breakdown[p] = round(yrs, 2)
        pinda_total += yrs

    return {
        "three_pairs": {
            "pair_1_lagna_8th_lords": {"planets": [l1, l8], "indication": m_p1},
            "pair_2_moon_saturn":     {"planets": ["Moon", "Saturn"], "indication": m_p2},
            "pair_3_lagna_hora":      {"points": ["Ascendant", "Hora Lagna"], "indication": m_p3},
            "compartment": span,
            "range": yrs_range,
        },
        "marakas": {
            "lord_2nd": l2,
            "lord_7th": l7,
            "occupants_2nd": occ_2,
            "occupants_7th": occ_7,
            "all_marakas": marakas,
        },
        "pindayurdaya_estimate": {
            "total_years": round(pinda_total, 2),
            "by_planet": pinda_breakdown,
        },
    }
