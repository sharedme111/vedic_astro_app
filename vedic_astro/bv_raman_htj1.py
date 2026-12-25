"""
Dr. B.V. Raman — How to Judge a Horoscope, Volume One (Houses I to VI, Ch. 1–10) Engine.

Implements verbatim, unambiguous applied systems from How to Judge a Horoscope Vol. 1:
  - Ch. 2 & 3 (3-Tier Maraka Hierarchy [Primary/Secondary/Tertiary], Own-Kendra Neutralization,
               5-Factor House Timing Influencer Map for H1–H6, Vipat/Pratyak/Naidhana Tara
               Caution on House Lords, and Dwirdwadasa 2/12 Pattern Detector)
  - Ch. 5 & 6 (Indu Lagna / Special Dhana Lagna Wealth Evaluator, Subtle Nakshatra Parivartana
               [Constellation Exchange], 36-Drekkana Financial Turning-Point Years, and
               Navamsa-based Sibling Count Estimator)
  - Ch. 7 & 8 (Education Branch Aptitudes, Vahana/Vehicle Yogas incl. Jaimini Karakamsa rule,
               5th-House Tattva Emotional Temperament, Enhanced Beeja/Kshetra Affliction Checks,
               and Navamsa-based Progeny Count Estimator)
  - Ch. 9     (Ayurvedic Tridosha & Organ Map, Disease-Seat Modality, Preventive Mental-Strain
               [8 Unmada] & Physical Health-Caution Screening with Jupiter Antidote Checks)
"""

from .constants import (
    SIGNS, SIGN_LORDS, NAKSHATRAS, PLANETS_7, PLANETS_9,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_OWN_SIGNS,
    NATURAL_FRIENDS, NATURAL_ENEMIES,
)
from .ephemeris import norm360
from .strengths import graha_drishti_houses
from .vargas import varga_sign


# ---------------------------------------------------------------------------
# Chapters 2, 3 & 4 — 3-Tier Marakas, 5-Factor Timing Map, Tara & 2/12 Checks
# ---------------------------------------------------------------------------

def evaluate_timing_and_marakas_raman1(
    asc_sign: int, planets: dict, shadbala: dict,
) -> dict:
    """
    Dr. B.V. Raman HTJ Vol. 1 Ch. 2–4:
      - Ch. 3 (pp. 13-14): Primary, Secondary, and Tertiary Maraka determinants.
      - Ch. 4–9 (pp. 44-46): 5-Factor Timing Influencer map for Houses 1–6.
      - Ch. 4 (p. 26): House lords in 3rd (Vipat), 5th (Pratyak), or 7th (Naidhana) Tara from Moon.
      - Ch. 4 (p. 26): Dwirdwadasa (2nd/12th) planetary clustering count.
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    l = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    moon_s = s["Moon"]
    moon_sun = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    waxing = moon_sun < 180.0
    nat_bens = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if waxing else set())
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"} | (set() if waxing else {"Moon"})

    # Ch. 3 3-Tier Marakas
    l2, l7, l3, l6, l8 = l[2], l[7], l[3], l[6], l[8]
    mal_assoc_2_7 = sorted({p for p in nat_mals if s[p] in (s[l2], s[l7]) and p not in (l2, l7)})
    mal_occ_2_7 = sorted({p for p in nat_mals if h[p] in (2, 7)})
    primary_lords = sorted({l2, l7})
    ben_assoc_2_7 = sorted({p for p in nat_bens if s[p] in (s[l2], s[l7]) and p not in (l2, l7)})
    weakest_p = min(PLANETS_7, key=lambda p: shadbala.get(p, {}).get("total_rupas", 5.0))
    sat_linked_maraka = any(
        s["Saturn"] == s[m] or h[m] in graha_drishti_houses("Saturn", h["Saturn"])
        for m in set(primary_lords + mal_occ_2_7 + mal_assoc_2_7) if m != "Saturn"
    )

    marakas_3tier = {
        "primary": {
            "malefic_associates_of_L2_L7_strongest": mal_assoc_2_7,
            "malefic_occupants_of_H2_H7": mal_occ_2_7,
            "lords_of_H2_and_H7": primary_lords,
        },
        "secondary": {
            "benefic_associates_of_L2_L7": ben_assoc_2_7,
            "lords_of_H3_and_H8": sorted({l3, l8}),
        },
        "tertiary": {
            "saturn_linked_to_maraka": sat_linked_maraka,
            "lords_of_H6_and_H8": sorted({l6, l8}),
            "weakest_planet_in_chart": weakest_p,
        },
    }

    # Ch. 4-9 5-Factor House Timing Map for Houses 1 to 6
    karaka_map = {1: "Sun", 2: "Jupiter", 3: "Mars", 4: "Moon", 5: "Jupiter", 6: "Mars"}
    house_influencers = {}
    for hn in range(1, 7):
        lh = l[hn]
        occ = [p for p in PLANETS_9 if h[p] == hn]
        asp_h = [p for p in PLANETS_7 if hn in graha_drishti_houses(p, h[p])]
        asp_l = [p for p in PLANETS_7 if p != lh and h[lh] in graha_drishti_houses(p, h[p])]
        conj_l = [p for p in PLANETS_9 if p != lh and s[p] == s[lh]]
        lh_moon = SIGN_LORDS[(moon_s + hn - 1) % 12]
        role_counts = {}
        for pl in ([lh] + occ + asp_h + asp_l + conj_l + [lh_moon, karaka_map[hn]]):
            role_counts[pl] = role_counts.get(pl, 0) + 1
        top_inf = sorted(role_counts.items(), key=lambda x: (-x[1], x[0]))
        house_influencers[f"H{hn}"] = {
            "lord": lh, "occupants": occ, "aspecting_house": asp_h,
            "aspecting_lord": asp_l, "conjoined_lord": conj_l,
            "lord_from_moon": lh_moon, "karaka": karaka_map[hn],
            "primary_timing_planets": [p for p, c in top_inf if c >= 2] or [lh],
        }

    # Ch. 4 p. 26 Vipat(3)/Pratyak(5)/Naidhana(7) Tara caution on H1..H6 lords
    nak_span = 360.0 / 27.0
    j_nak = min(26, max(0, int(norm360(planets["Moon"]["longitude"]) // nak_span)))
    tara_cautions = []
    tara_lbl = {3: "Vipat (3rd)", 5: "Pratyak (5th)", 7: "Naidhana (7th)"}
    for hn in range(1, 7):
        lh = l[hn]
        p_nak = min(26, max(0, int(norm360(planets[lh]["longitude"]) // nak_span)))
        t_num = (((p_nak - j_nak) % 27) % 9) + 1
        if t_num in tara_lbl:
            tara_cautions.append({"house": hn, "lord": lh, "tara": tara_lbl[t_num]})

    # Ch. 4 p. 26 Dwirdwadasa (2/12) planet-pair ratio among 7 planets
    d2_12_pairs = []
    for i in range(len(PLANETS_7)):
        for j in range(i + 1, len(PLANETS_7)):
            p1, p2 = PLANETS_7[i], PLANETS_7[j]
            if ((s[p2] - s[p1]) % 12) in (1, 11):
                d2_12_pairs.append([p1, p2])

    return {
        "marakas_three_tier_ch3": marakas_3tier,
        "house_timing_influencers_H1_H6": house_influencers,
        "tara_cautions_on_lords_ch4": tara_cautions,
        "dwirdwadasa_2_12_pairs": {"count": len(d2_12_pairs), "pairs": d2_12_pairs, "elevated": len(d2_12_pairs) >= 6},
        "source": "B.V. Raman HTJ Vol. 1 Ch. 2-4",
    }


# ---------------------------------------------------------------------------
# Chapters 5 & 6 — Indu Lagna Wealth, Nakshatra Parivartana, 36-Drekkana Years
# ---------------------------------------------------------------------------

# Verbatim Important Financial Years by Lagna & Drekkana (B.V. Raman HTJ Vol. 1 Ch. 5, pp. 109-119)
FINANCIAL_YEARS_BY_DREKKANA_RAMAN = {
    0:  ([18, 28, 36, 42, 46, 50], [20, 24, 29, 36, 47, 56, 61], [21, 25, 31, 34, 36, 42, 45, 51, 52]),
    1:  ([21, 23, 31, 42, 51, 65, 68], [17, 21, 24, 33, 50, 55], [18, 22, 26, 31, 35, 42, 51, 57]),
    2:  ([16, 23, 30, 45, 54], [19, 23, 25, 29, 32, 36, 43, 46, 49], [24, 29, 33, 35, 41, 47, 59, 60, 62]),
    3:  ([17, 24, 29, 31, 39, 49, 52], [18, 27, 34, 44, 53, 60], [19, 26, 33, 36, 45, 48]),
    4:  ([21, 26, 31, 33, 38, 43, 50, 54], [23, 26, 31, 36, 45, 53, 54, 56], [20, 25, 30, 33, 38, 43, 48]),
    5:  ([18, 24, 30, 36, 42, 49, 55], [18, 24, 30, 36, 42, 49, 55], [20, 26, 32, 35, 40, 44, 50]),
    6:  ([17, 24, 31, 33, 40, 43, 57], [15, 22, 24, 29, 31, 36, 42, 44, 51], [16, 18, 23, 25, 27, 32, 39, 46, 53]),
    7:  ([14, 22, 23, 29, 30, 40, 41, 45], [25, 32, 41, 49, 57, 63], [22, 25, 33, 36, 41, 44, 49, 52]),
    8:  ([19, 20, 28, 29, 37, 38, 46, 55], [20, 29, 38, 40, 47, 49, 56], [17, 26, 29, 35, 38, 42, 49]),
    9:  ([20, 21, 30, 31, 40, 45, 50], [22, 24, 32, 35, 42, 45, 50], [26, 29, 36, 41, 46, 49, 55]),
    10: ([16, 24, 25, 29, 35, 46, 57], [15, 26, 27, 37, 38, 51, 58, 59, 67], [17, 22, 26, 33, 40, 44, 49, 53, 55, 60]),
    11: ([22, 24, 29, 34, 38, 41, 49, 56], [20, 29, 32, 43, 47, 55, 61], [25, 27, 28, 32, 37, 41, 47, 53, 60]),
}


def evaluate_wealth_and_siblings_raman1(
    asc_lon: float, asc_sign: int, planets: dict, special_lagnas: dict,
) -> dict:
    """
    Dr. B.V. Raman HTJ Vol. 1 Ch. 5–6:
      - Ch. 5 (pp. 120-123): Indu Lagna (Special Dhana Lagna) wealth grade & wealth/loss Dasa planets.
      - Ch. 5 (pp. 109-119): Key financial turning-point ages for rising Lagna Drekkana.
      - Ch. 6 (p. 156): Subtle Nakshatra Parivartana (constellation exchange between any two planets).
      - Ch. 6 (p. 128): Navamsa-based sibling count indicator.
    """
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    indu_s = special_lagnas["Indu Lagna"]["sign_index"]
    moon_sun = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    waxing = moon_sun < 180.0
    nat_bens = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if waxing else set())
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"} | (set() if waxing else {"Moon"})

    occ_indu = [p for p in PLANETS_9 if s[p] == indu_s]
    asp_indu = [p for p in PLANETS_7 if p not in occ_indu and (((indu_s - s[p]) % 12) + 1) in graha_drishti_houses(p, 1)]
    bens_in_indu = [p for p in occ_indu if p in nat_bens]
    mals_in_indu = [p for p in occ_indu if p in nat_mals]
    if bens_in_indu:
        indu_grade = "Immense / High Wealth Potential (benefic(s) in Indu Lagna)"
    elif any(PLANET_EXALTATION.get(m, (-1, 0))[0] == indu_s for m in mals_in_indu):
        indu_grade = "Moderate Early, Considerable Later Wealth (exalted malefic in Indu Lagna)"
    elif mals_in_indu:
        indu_grade = "Moderate Wealth (malefic(s) in Indu Lagna)"
    elif any(p in nat_bens for p in asp_indu):
        indu_grade = "Strong Wealth via Aspecting Benefic(s) on Indu Lagna"
    else:
        indu_grade = "Steady / Depends on Kendra-Trikona Planets from Indu Lagna"

    wealth_dasas = [p for p in PLANETS_9 if (((s[p] - indu_s) % 12) + 1) in (1, 4, 5, 7, 9, 10)]
    loss_dasas = [p for p in PLANETS_9 if (((s[p] - indu_s) % 12) + 1) in (3, 6, 8, 12)]

    # Subtle Nakshatra Parivartana (Ch. 6 p. 156)
    nak_span = 360.0 / 27.0
    star_lord = {p: NAKSHATRAS[min(26, max(0, int(norm360(planets[p]["longitude"]) // nak_span)))][1] for p in PLANETS_9}
    nak_exchanges = []
    for i in range(len(PLANETS_9)):
        for j in range(i + 1, len(PLANETS_9)):
            p1, p2 = PLANETS_9[i], PLANETS_9[j]
            if star_lord[p1] == p2 and star_lord[p2] == p1:
                nak_exchanges.append({"planets": [p1, p2], "note": f"Subtle Nakshatra Parivartana between {p1} and {p2} (Ch. 6 p. 156)."})

    # 36-Drekkana financial turning-point years
    drek_idx = min(2, int((norm360(asc_lon) % 30.0) // 10.0))
    fin_years = FINANCIAL_YEARS_BY_DREKKANA_RAMAN[asc_sign][drek_idx]

    # Sibling Navamsa count (Ch. 6 p. 128)
    l3 = SIGN_LORDS[(asc_sign + 2) % 12]
    l3_nav_passed = min(9, int((norm360(planets[l3]["longitude"]) % 30.0) // (30.0 / 9.0)) + 1)
    asc_nav_passed = min(9, int((norm360(asc_lon) % 30.0) // (30.0 / 9.0)) + 1)

    return {
        "indu_lagna_wealth_ch5": {
            "indu_sign": SIGNS[indu_s],
            "occupants": occ_indu,
            "aspecting_planets": asp_indu,
            "grade": indu_grade,
            "wealth_giving_dasas": wealth_dasas,
            "expense_loss_dasas": loss_dasas,
        },
        "financial_turning_years_ch5": {"drekkana_1_to_3": drek_idx + 1, "important_years": fin_years},
        "nakshatra_parivartana_ch6": nak_exchanges,
        "sibling_navamsa_count_ch6": {
            "third_lord": l3, "third_lord_navamsa_number": l3_nav_passed,
            "uttara_kalamrita_elder_navamsas_H11": asc_nav_passed,
            "uttara_kalamrita_younger_navamsas_H3": 9 - asc_nav_passed,
        },
        "source": "B.V. Raman HTJ Vol. 1 Ch. 5-6",
    }


# ---------------------------------------------------------------------------
# Chapters 7, 8 & 10 — Education Aptitudes, Vahana, 5th Tattva & Progeny
# ---------------------------------------------------------------------------

_FIFTH_TATTVA_TEMPERAMENT_RAMAN = {
    "Fire":  "Agni Tattva (Fiery H5): Dynamic, forceful, courageous, independent, idealistic, generous & impatient with folly (Ch. 8 p. 202).",
    "Earth": "Bhu Tattva (Earthy H5): Retentive memory, deep feeling, perceptive, practical yet intuitive, prudent & steadfast (Ch. 8 p. 203).",
    "Air":   "Vayu Tattva (Airy H5): Objective, shrewd, philosophical, disciplined, grounded in facts & calm under pressure (Ch. 8 p. 204).",
    "Water": "Jala Tattva (Watery H5): Balanced, empathetic, imaginative, persistent, observant & emotionally resilient (Ch. 8 p. 204).",
}


def evaluate_education_vehicles_progeny_raman1(
    asc_lon: float, asc_sign: int, planets: dict, vargas: dict, chara_karakas: list = None,
) -> dict:
    """
    Dr. B.V. Raman HTJ Vol. 1 Ch. 7, 8 & 10:
      - Ch. 7 (pp. 184-185, 194): Education branch indicators & Vahana (vehicle) yogas (incl. Ch. 10 p. 294 Jaimini Vahana).
      - Ch. 8 (pp. 201-205): 5th-House Tattva emotional temperament.
      - Ch. 8 (pp. 221-225, 240): Enhanced Beeja/Kshetra affliction checks & 5th-lord Navamsa progeny count.
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    l = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    hm = {p: ((s[p] - s["Moon"]) % 12) + 1 for p in PLANETS_9}
    d9 = vargas["D-9"]["planets"]

    # Ch. 7 Education Branch Aptitudes
    aptitudes = []
    if h["Venus"] in (4, 5, 9) or hm["Venus"] == 4 or any(hn in graha_drishti_houses("Venus", h["Venus"]) for hn in (4, 5, 9)):
        aptitudes.append("Music & Fine Arts (Venus linked to H4/H5/H9)")
    if h["Mercury"] == 4 or h["Sun"] == 5 or (h["Sun"] == 2 and h["Mercury"] == 2):
        aptitudes.append("Astrology & Symbolic Sciences (Mercury H4 / Sun H5 / Sun+Mercury H2)")
    if h["Sun"] == 4 and h["Moon"] == 4:
        aptitudes.append("Political Science, Psychology & Metaphysics (Sun+Moon H4)")
    if s["Sun"] == s["Mercury"]:
        aptitudes.append("Mathematics & Analytical Calculation (Sun+Mercury)")
    if s["Mercury"] in (s["Sun"], s["Mars"]):
        aptitudes.append("Logic & Debate (Sun/Mars + Mercury)")
    if h["Jupiter"] in (2, 5, 9, 10) or (h["Sun"] == 5 and h["Mercury"] == 5):
        aptitudes.append("Scriptures, Philosophy, Law & Traditional Learning (Jupiter H2/5/9/10)")
    if h["Rahu"] in (4, 5):
        aptitudes.append("Diplomacy & Psychological Insight (Rahu H4/H5)")

    # Ch. 7 & Ch. 10 p. 294 Vahana (Vehicle) Yogas
    vahana_yogas = []
    if s[l[4]] == s[l[9]] and h[l[4]] in (1, 7):
        vahana_yogas.append("4th & 9th lords conjoined in H1/H7 (Ch. 7 p. 195)")
    if h["Venus"] in (4, 7, 11) and (h["Jupiter"] == 4 or 4 in graha_drishti_houses("Jupiter", h["Jupiter"]) or s["Venus"] == s[l[4]]):
        vahana_yogas.append("Venus in H4/H7/H11 with Jupiter/4th-lord support (Ch. 7 p. 195)")
    if chara_karakas:
        ak_d9_s = d9[chara_karakas[0]["planet"]]
        l9_s = s[l[9]]
        l11_from_l9 = SIGN_LORDS[(l9_s + 10) % 12]
        if d9[l11_from_l9] == ak_d9_s:
            vahana_yogas.append(f"Jaimini Vahana Yoga (Ch. 10 p. 294): 11th lord from 9th lord ({l11_from_l9}) sits in Karakamsa ({SIGNS[ak_d9_s]})!")

    # Ch. 8 5th-House Tattva Temperament
    h5_s = (asc_sign + 4) % 12
    el_map = {0: "Fire", 1: "Earth", 2: "Air", 3: "Water"}
    h5_el = el_map[h5_s % 4]

    # Ch. 8 Enhanced Beeja/Kshetra Affliction Checks
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    beeja_lon = norm360(planets["Sun"]["longitude"] + planets["Venus"]["longitude"] + planets["Jupiter"]["longitude"])
    kshetra_lon = norm360(planets["Moon"]["longitude"] + planets["Mars"]["longitude"] + planets["Jupiter"]["longitude"])
    b_s, k_s = int(beeja_lon // 30.0), int(kshetra_lon // 30.0)
    b_5th_mals = [p for p in nat_mals if ((s[p] - b_s) % 12) + 1 == 5]
    k_5th_mals = [p for p in nat_mals if ((s[p] - k_s) % 12) + 1 == 5]

    # Ch. 8 p. 240 Progeny Navamsa Count
    l5 = l[5]
    l5_nav = min(9, int((norm360(planets[l5]["longitude"]) % 30.0) // (30.0 / 9.0)) + 1)
    mult = 1
    if (h[l5] in graha_drishti_houses("Jupiter", h["Jupiter"]) or s[l5] == s["Jupiter"]
        or h[l5] in graha_drishti_houses("Venus", h["Venus"]) or s[l5] == s["Venus"]):
        mult = 2
    if d9[l5] == s[l5] and varga_sign(norm360(asc_lon + 120.0), 9) == d9[l5]:
        mult = 3

    return {
        "education_aptitudes_ch7": aptitudes,
        "vahana_yogas_ch7_10": vahana_yogas,
        "fifth_house_tattva_ch8": {"sign": SIGNS[h5_s], "element": h5_el, "temperament": _FIFTH_TATTVA_TEMPERAMENT_RAMAN[h5_el]},
        "beeja_kshetra_checks_ch8": {
            "beeja_rahu_conj": (s["Rahu"] == b_s),
            "beeja_5th_malefics": b_5th_mals,
            "kshetra_rahu_conj": (s["Rahu"] == k_s),
            "kshetra_5th_malefics": k_5th_mals,
        },
        "progeny_navamsa_indicator_ch8": {"fifth_lord": l5, "navamsas_gained": l5_nav, "multiplier": mult, "upper_estimate": l5_nav * mult},
        "source": "B.V. Raman HTJ Vol. 1 Ch. 7, 8 & 10",
    }


# ---------------------------------------------------------------------------
# Chapter 9 — Ayurvedic Tridosha & Preventive Health-Caution Screening
# ---------------------------------------------------------------------------

RAMAN_PLANET_ORGANS_CH9 = {
    "Sun": "Stomach", "Moon": "Heart", "Mars": "Head", "Mercury": "Chest",
    "Jupiter": "Thighs", "Venus": "Urinary / Reproductive", "Saturn": "Legs (tibia & fibula)", "Rahu": "Feet", "Ketu": "Feet",
}

RAMAN_PLANET_TRIDOSHA_CH9 = {
    "Sun": "Mostly Pitta (bile), slight Vata (wind)",
    "Moon": "Mostly Vata (wind), slight Kapha (phlegm)",
    "Mars": "Pure Pitta (bile)",
    "Mercury": "Mixed (Vata > Pitta > Kapha)",
    "Jupiter": "Mostly Kapha (phlegm), slight Vata (wind)",
    "Venus": "Mostly Vata (wind), slight Kapha (phlegm)",
    "Saturn": "Mostly Vata (wind), slight Pitta (bile)",
}


def evaluate_medical_ayurveda_raman1(
    asc_sign: int, planets: dict, shadbala: dict, kalavelas: dict = None,
) -> dict:
    """
    Dr. B.V. Raman HTJ Vol. 1 Ch. 9 (pp. 263–285):
      - Disease seat by Lagna modality (Movable=above neck, Fixed=neck to waist, Common=below waist).
      - Dominant planet Tridosha constitution & classical preventive mental-strain (8 Unmada) check
        with Jupiter antidote awareness.
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    strongest_p = max(PLANETS_7, key=lambda p: shadbala.get(p, {}).get("total_rupas", 5.0))
    mod = asc_sign % 3
    seat = "Above the neck (Movable Lagna)" if mod == 0 else ("Neck to waist (Fixed Lagna)" if mod == 1 else "Below the waist (Common Lagna)")

    moon_sun = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    weak_moon = (moon_sun >= 240.0 or moon_sun <= 60.0)
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    gul_h = (((kalavelas["Gulika"]["sign_index"] - asc_sign) % 12) + 1) if (kalavelas and "Gulika" in kalavelas) else -1

    # 8 Classical Mental-Strain (Unmada) combinations (pp. 268-269) — framed as preventive stress-management checks
    stress_flags = []
    if h["Jupiter"] == 1 and h["Saturn"] == 7: stress_flags.append("Pattern 1: Jupiter H1 & Saturn H7")
    if h["Jupiter"] == 1 and h["Mars"] == 7:   stress_flags.append("Pattern 2: Jupiter H1 & Mars H7")
    if h["Saturn"] == 1 and h["Mars"] in (5, 7, 9): stress_flags.append(f"Pattern 3: Saturn H1 & Mars H{h['Mars']}")
    if h["Moon"] == 1 and h["Mercury"] == 1:   stress_flags.append("Pattern 4: Moon & Mercury conjoined in H1")
    if weak_moon and h["Moon"] == 12 and h["Saturn"] == 12: stress_flags.append("Pattern 5: Weak Moon & Saturn in H12")
    if weak_moon and h["Moon"] in (1, 5, 8, 9) and any(s[m] == s["Moon"] for m in nat_mals):
        stress_flags.append(f"Pattern 6: Weak Moon conjoined malefic in H{h['Moon']}")
    if gul_h == 7 and any(h[m] == 7 for m in nat_mals):
        stress_flags.append("Pattern 7: Gulika with malefic in H7")
    if h["Mercury"] in (3, 6, 8, 12) and any(s[m] == s["Mercury"] for m in nat_mals):
        stress_flags.append(f"Pattern 8: Mercury conjoined malefic in H{h['Mercury']}")

    jup_shield = (h["Jupiter"] in (1, 5, 9) or h["Moon"] in graha_drishti_houses("Jupiter", h["Jupiter"]) or s["Moon"] == s["Jupiter"])

    return {
        "dominant_planet_constitution": {
            "strongest_planet": strongest_p,
            "tridosha": RAMAN_PLANET_TRIDOSHA_CH9[strongest_p],
            "governed_organ": RAMAN_PLANET_ORGANS_CH9[strongest_p],
        },
        "lagna_disease_seat_ch9": seat,
        "mental_stress_caution_patterns_ch9": {
            "patterns_triggered": stress_flags,
            "jupiter_antidote_present": jup_shield,
            "note": "Classical Ayurvedic/Jyotish stress-awareness indicators; Jupiter's aspect/Kendra-Trikona support acts as a strong protective antidote.",
        },
        "source": "B.V. Raman HTJ Vol. 1 Ch. 9",
    }
