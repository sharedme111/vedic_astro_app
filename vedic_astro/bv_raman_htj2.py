"""
Dr. B.V. Raman & Gayatri Devi Vasudev — How to Judge a Horoscope, Volume Two
(Houses VII to XII, Chapters XI–XVII) Engine.

Implements verbatim, unambiguous applied systems from How to Judge a Horoscope Vol. 2:
  - Ch. XI   (Quantitative Kuja/Malefic Dosha Unit Scoring Table [p. 64] with exact classical
              sign/conjunction exceptions & 25% matching rule; 7-Tier Marriage-Timing Dasa/Bhukti
              Selector & Jupiter Transit Points [L1+L7, Moon+L7]; Delay/Dual-Marriage/Mars-Venus checks)
  - Ch. XII  (All 7 Chidra Grahas incl. 64th Navamsa from Moon lord [p. 111]; Chart 35 Quantitative
              Maraka Power Unit Table across Rasi/Navamsa Lagna & Moon [pp. 115-118]; Mandi D-9/D-12/D-3
              transit caution signs & 36-Decanate 22nd Drekkana health-awareness guide)
  - Ch. XIII (Homeland vs. Foreign Residence Rule [12th from L1]; Foreign Travel Purpose Classifier;
              Paradesa & Jalapathana Natal Sahams [pp. 217, 229-235] & Pilgrimage Yogas)
  - Ch. XIV  (3-Case Vocational Determinant Selector from strongest of Lagna/Moon/Sun [p. 246];
              6 Broad Career Categories; H10 Element/Modality Career Style & Jaimini Karakamsa Careers)
  - Ch. XV–XVI (5-Factor House Timing Map for H7–H12 completing all 12 houses; Gain Sources & H11
                Tara Caution; Sayana Sukha / Expenditure Channels; Bhavartha Ratnakara 12th-House
                Karaka-Fortune Dictum [pp. 422-423]; and Moksha / Spiritual Liberation Yogas)
"""

from .constants import (
    SIGNS, SIGN_LORDS, NAKSHATRAS, PLANETS_7, PLANETS_9,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_OWN_SIGNS, PLANET_MOOLATRIKONA,
    NATURAL_FRIENDS, NATURAL_ENEMIES,
)
from .ephemeris import norm360, sign_dms_str
from .strengths import graha_drishti_houses, check_combustion
from .vargas import varga_sign


# ---------------------------------------------------------------------------
# Chapter XI — Quantitative Kuja/Malefic Dosha Unit Table & Marriage Timing
# ---------------------------------------------------------------------------

# Verbatim B.V. Raman HTJ Vol. 2 p. 64 Dosha Unit Table
_DOSHA_BASE_H78_RAMAN = {
    "Debility":   {"Mars": 100.0, "Saturn": 75.0,  "Rahu": 75.0,  "Ketu": 75.0,  "Sun": 50.0},
    "Inimical":   {"Mars": 90.0,  "Saturn": 67.5,  "Rahu": 67.5,  "Ketu": 67.5,  "Sun": 45.0},
    "Neutral":    {"Mars": 80.0,  "Saturn": 60.0,  "Rahu": 60.0,  "Ketu": 60.0,  "Sun": 40.0},
    "Friendly":   {"Mars": 70.0,  "Saturn": 52.5,  "Rahu": 52.5,  "Ketu": 52.5,  "Sun": 35.0},
    "Own":        {"Mars": 60.0,  "Saturn": 45.0,  "Rahu": 45.0,  "Ketu": 45.0,  "Sun": 30.0},
    "Exaltation": {"Mars": 50.0,  "Saturn": 37.5,  "Rahu": 37.5,  "Ketu": 37.5,  "Sun": 25.0},
}


def _dignity_tier_raman(p: str, sign_idx: int) -> str:
    if p in ("Rahu", "Ketu"):
        if PLANET_EXALTATION.get(p, (-1, 0))[0] == sign_idx: return "Exaltation"
        if PLANET_DEBILITATION.get(p, (-1, 0))[0] == sign_idx: return "Debility"
        lord = SIGN_LORDS[sign_idx]
        if lord in ("Mercury", "Venus", "Saturn"): return "Friendly"
        if lord in ("Sun", "Moon", "Jupiter"): return "Inimical"
        return "Neutral"
    if PLANET_EXALTATION[p][0] == sign_idx: return "Exaltation"
    if PLANET_DEBILITATION[p][0] == sign_idx: return "Debility"
    if sign_idx in PLANET_OWN_SIGNS.get(p, []): return "Own"
    lord = SIGN_LORDS[sign_idx]
    if lord in NATURAL_FRIENDS.get(p, set()): return "Friendly"
    if lord in NATURAL_ENEMIES.get(p, set()): return "Inimical"
    return "Neutral"


def compute_dosha_units_raman2(asc_sign: int, planets: dict) -> dict:
    """
    Compute Dr. B.V. Raman's quantitative Malefic/Kuja Dosha Units (HTJ Vol. 2 Ch. XI pp. 63–64)
    from Lagna, Moon, and Venus with exact classical Mars exemptions.
    """
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    mars_s = s["Mars"]
    mars_conj_cancel = (mars_s == s["Jupiter"] or mars_s == s["Moon"])
    mars_universal_exempt = (mars_s in (4, 10))  # Leo(4) & Aquarius(10)

    def _mars_exempt(hn: int, ms: int) -> bool:
        if mars_universal_exempt or mars_conj_cancel:
            return True
        if hn == 2 and ms in (2, 5): return True   # Gemini, Virgo
        if hn == 12 and ms in (1, 6): return True  # Taurus, Libra
        if hn == 4 and ms in (0, 7): return True   # Aries, Scorpio
        if hn == 7 and ms in (9, 3): return True   # Capricorn, Cancer
        if hn == 8 and ms in (8, 11): return True  # Sagittarius, Pisces
        return False

    refs = {"Lagna": asc_sign, "Moon": s["Moon"], "Venus": s["Venus"]}
    breakdown = {}
    grand_total = 0.0
    for rname, rs in refs.items():
        r_tot = 0.0
        items = []
        for p in ("Mars", "Saturn", "Rahu", "Ketu", "Sun"):
            hn = ((s[p] - rs) % 12) + 1
            if hn not in (2, 4, 7, 8, 12):
                continue
            if p == "Mars" and _mars_exempt(hn, mars_s):
                items.append({"planet": p, "house": hn, "units": 0.0, "note": "Exempt per Raman Ch. XI p. 63"})
                continue
            tier = _dignity_tier_raman(p, s[p])
            pts = _DOSHA_BASE_H78_RAMAN[tier][p] * (1.0 if hn in (7, 8) else 0.5)
            r_tot += pts
            items.append({"planet": p, "house": hn, "dignity": tier, "units": round(pts, 2)})
        breakdown[rname] = {"subtotal_units": round(r_tot, 2), "contributors": items}
        grand_total += r_tot

    return {
        "total_dosha_units": round(grand_total, 2),
        "lagna_dosha_units": breakdown["Lagna"]["subtotal_units"],
        "by_reference": breakdown,
        "source": "B.V. Raman HTJ Vol. 2 Ch. XI pp. 63-64",
    }


def compare_dosha_units_raman2(male_units: float, female_units: float) -> dict:
    """Apply B.V. Raman's exact p. 64 Dosha-matching rule: male may exceed female by up to 25%; female must not exceed male."""
    if male_units == 0 and female_units == 0:
        return {"compatible": True, "verdict": "Ideal (Zero Dosha in both charts)"}
    if female_units > male_units:
        return {"compatible": False, "verdict": f"Not Recommended (Female Dosha {female_units} exceeds Male {male_units})"}
    if female_units == 0:
        ok = (male_units <= 25.0)
        return {"compatible": ok, "verdict": "Passable (Mild Male Dosha)" if ok else f"Unbalanced (Male {male_units} vs Female 0)"}
    excess_pct = ((male_units - female_units) / female_units) * 100.0
    ok = (excess_pct <= 25.0 + 1e-9)
    return {
        "compatible": ok,
        "male_excess_pct": round(excess_pct, 2),
        "verdict": "Good / Passable Match (Within 25% Tolerance)" if ok else f"Unbalanced (Male exceeds Female by {excess_pct:.1f}% > 25%)",
    }


def evaluate_marriage_timing_raman2(asc_lon: float, asc_sign: int, planets: dict, vargas: dict) -> dict:
    """
    Dr. B.V. Raman HTJ Vol. 2 Ch. XI (pp. 18–19, 24, 57–58):
      - 7-Tier Marriage-Timing Dasa/Bhukti planet selector.
      - Marriage Jupiter Transit Trigger Points: (L1 + L7) and (Moon + L7).
      - Delay & Dual-Marriage flags + Mars-Venus conjunction steadiness check.
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    l = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    d9 = vargas["D-9"]["planets"]

    l1, l2, l7, l9, l10 = l[1], l[2], l[7], l[9], l[10]
    tier_planets = {
        "1_rasi_and_d9_lords_of_L7": sorted({SIGN_LORDS[s[l7]], SIGN_LORDS[d9[l7]]}),
        "2_kalatrakaraka_venus": ["Venus"],
        "3_moon": ["Moon"],
        "4_rasi_and_d9_lords_of_L2": sorted({SIGN_LORDS[s[l2]], SIGN_LORDS[d9[l2]]}),
        "5_tenth_lord": [l10],
        "6_ninth_lord": [l9],
        "7_L7_H7_occupants_and_aspectors": sorted(
            {l7} | {p for p in PLANETS_9 if h[p] == 7} | {p for p in PLANETS_7 if 7 in graha_drishti_houses(p, h[p])}
        ),
    }

    # Marriage Jupiter transit trigger points (p. 19)
    pt_l1_l7 = norm360(planets[l1]["longitude"] + planets[l7]["longitude"])
    pt_mo_l7 = norm360(planets["Moon"]["longitude"] + planets[l7]["longitude"])

    # Delay checks (p. 19)
    sat_asps = set(graha_drishti_houses("Saturn", h["Saturn"]))
    delay_flags = []
    if h["Saturn"] == 7 or 7 in sat_asps: delay_flags.append("Saturn occupies or aspects H7")
    if s["Saturn"] == s[l7] or h[l7] in sat_asps: delay_flags.append("Saturn conjoins or aspects 7th lord")
    if s["Saturn"] == s["Venus"] or h["Venus"] in sat_asps: delay_flags.append("Saturn conjoins or aspects Venus")
    if any(h[l[d]] == 7 or s[l[d]] in (s[l7], s["Venus"]) for d in (6, 8, 12)):
        delay_flags.append("Dusthana lord (6/8/12) linked to H7, 7th lord, or Venus")

    # Dual-marriage & Mars-Venus checks (pp. 8, 57-58)
    dual_sign_l7_ven = ((s[l7] % 3 == 2) and (s["Venus"] % 3 == 2))
    mars_ven_conj = (s["Mars"] == s["Venus"])
    mars_ven_jup_steady = bool(
        mars_ven_conj and (
            h["Venus"] in graha_drishti_houses("Jupiter", h["Jupiter"])
            or (((s["Jupiter"] - s["Venus"]) % 12) + 1) in (1, 4, 7, 10)
        )
    )

    return {
        "marriage_timing_tiers_ch11": tier_planets,
        "jupiter_transit_points_p19": {
            "L1_plus_L7": {"longitude": round(pt_l1_l7, 4), "sign": SIGNS[int(pt_l1_l7 // 30.0)], "formatted": sign_dms_str(pt_l1_l7)},
            "Moon_plus_L7": {"longitude": round(pt_mo_l7, 4), "sign": SIGNS[int(pt_mo_l7 // 30.0)], "formatted": sign_dms_str(pt_mo_l7)},
        },
        "delay_indicators": delay_flags,
        "dual_sign_L7_and_Venus": dual_sign_l7_ven,
        "mars_venus_conjunction": {"present": mars_ven_conj, "jupiter_steadying_support": mars_ven_jup_steady},
        "source": "B.V. Raman HTJ Vol. 2 Ch. XI",
    }


# ---------------------------------------------------------------------------
# Chapter XII — 7 Chidra Grahas & Chart 35 Maraka Power Unit Table
# ---------------------------------------------------------------------------

def compute_chidra_and_maraka_units_raman2(
    asc_lon: float, asc_sign: int, planets: dict, vargas: dict, kalavelas: dict = None,
) -> dict:
    """
    Dr. B.V. Raman HTJ Vol. 2 Ch. XII (pp. 111–118):
      - All 7 Chidra Grahas (incl. exact 64th Navamsa from Moon lord).
      - Quantitative Maraka Power Unit Scoring Table (Chart 35 method, pp. 115-117)
        across Rasi Lagna, Rasi Moon, Navamsa Lagna, and Navamsa Moon.
      - Mandi D-9 / D-12 / D-3 sensitive transit signs (p. 114).
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    l = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    l8 = l[8]

    # 22nd Drekkana lord from Lagna & 64th Navamsa lord from Moon (exact!)
    d22_s = varga_sign(norm360(asc_lon + 210.0), 3)
    d22_lord = SIGN_LORDS[d22_s]
    # 64th Navamsa from Moon = 4th sign from Moon's Navamsa sign! (since 64 = 1 + 63 = 1 + 5*12 + 3 -> +3 signs = 4th sign)
    mo_d9_s = vargas["D-9"]["planets"]["Moon"]
    nav64_s = (mo_d9_s + 3) % 12
    nav64_lord = SIGN_LORDS[nav64_s]

    bitter_enemies = [
        p for p in PLANETS_7
        if p != l8 and (p in NATURAL_ENEMIES.get(l8, set())) and (((s[p] - s[l8]) % 12) + 1) not in (2, 3, 4, 10, 11, 12)
    ]

    chidra_grahas = {
        "1_eighth_lord": l8,
        "2_eighth_occupants": [p for p in PLANETS_9 if h[p] == 8],
        "3_eighth_aspectors": [p for p in PLANETS_7 if 8 in graha_drishti_houses(p, h[p])],
        "4_22nd_drekkana_lord": d22_lord,
        "5_eighth_lord_associates": [p for p in PLANETS_9 if p != l8 and s[p] == s[l8]],
        "6_64th_navamsa_from_moon_lord": nav64_lord,
        "7_bitter_enemies_of_L8": bitter_enemies,
    }

    # Chart 35 Maraka Power Unit Scoring Table across 4 reference frames:
    # Rasi Lagna, Rasi Moon, Navamsa Lagna, Navamsa Moon (ownership/location/association with H2, H3, H7, H8)
    d9_pl = vargas["D-9"]["planets"]
    d9_asc = vargas["D-9"]["asc_sign"]
    frames = [
        ("Rasi Lagna",    asc_sign,     s),
        ("Rasi Moon",     s["Moon"],    s),
        ("Navamsa Lagna", d9_asc,       d9_pl),
        ("Navamsa Moon",  d9_pl["Moon"], d9_pl),
    ]
    maraka_units = {p: {"units": 0, "reasons": []} for p in PLANETS_9}
    for fname, ref_s, smap in frames:
        m_lords = {hn: SIGN_LORDS[(ref_s + hn - 1) % 12] for hn in (2, 3, 7, 8)}
        for hn, ld in m_lords.items():
            maraka_units[ld]["units"] += 1
            maraka_units[ld]["reasons"].append(f"H{hn} lord ({fname})")
        for p in PLANETS_9:
            ph = ((smap[p] - ref_s) % 12) + 1
            if ph in (2, 3, 7, 8):
                maraka_units[p]["units"] += 1
                maraka_units[p]["reasons"].append(f"In H{ph} ({fname})")
            # Association with H2/H7/H8/H3 lord in that frame
            for hn in (2, 7, 8):
                ld = m_lords[hn]
                if p != ld and smap[p] == smap[ld]:
                    maraka_units[p]["units"] += 1
                    maraka_units[p]["reasons"].append(f"With H{hn} lord {ld} ({fname})")
                    break  # count max 1 association per frame to avoid inflation

    ranked = sorted(
        [{"planet": p, "units": v["units"], "reasons": v["reasons"]} for p, v in maraka_units.items()],
        key=lambda x: (-x["units"], x["planet"]),
    )

    mandi_signs = {}
    if kalavelas and "Mandi" in kalavelas:
        mlon = kalavelas["Mandi"]["longitude"]
        mandi_signs = {
            "mandi_d9_jupiter_caution_sign": SIGNS[varga_sign(mlon, 9)],
            "mandi_d12_saturn_caution_sign": SIGNS[varga_sign(mlon, 12)],
            "mandi_d3_sun_caution_sign": SIGNS[varga_sign(mlon, 3)],
        }

    return {
        "seven_chidra_grahas_p111": chidra_grahas,
        "maraka_power_units_chart35_method": ranked,
        "mandi_varga_transit_signs_p114": mandi_signs,
        "source": "B.V. Raman HTJ Vol. 2 Ch. XII pp. 111-118",
    }


# ---------------------------------------------------------------------------
# Chapter XIII — Foreign Travel, Purpose Classifier & Paradesa/Jalapathana Sahams
# ---------------------------------------------------------------------------

def _saham_raman(a: float, b: float, c: float, asc_lon: float) -> float:
    """Dr. B.V. Raman Ch. XIII Saham formula: (a - b + c) + 30° if asc_lon is NOT in shorter arc between a and b."""
    val = norm360(a - b + c)
    arc_ab = norm360(b - a)
    if arc_ab <= 180.0:
        between = (norm360(asc_lon - a) <= arc_ab)
    else:
        between = (norm360(asc_lon - b) <= norm360(a - b))
    if not between:
        val = norm360(val + 30.0)
    return val


def evaluate_foreign_travel_and_father_raman2(
    asc_lon: float, asc_sign: int, planets: dict,
) -> dict:
    """
    Dr. B.V. Raman HTJ Vol. 2 Ch. XIII (pp. 217–236):
      - Homeland vs. Foreign Residence via 12th from Lagna lord (p. 218).
      - Foreign Travel Purpose Classifier (pp. 218–219).
      - Natal Paradesa Saham (9th cusp - 9th lord + Lagna lord, worked-chart convention pp. 229-235)
        and Jalapathana Saham (Cancer 15° - Saturn + Ascendant).
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    l = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    l1, l9, l12 = l[1], l[9], l[12]

    # 12th sign from Lagna lord (p. 218)
    s_12_from_l1 = (s[l1] + 11) % 12
    occ_12_l1 = [p for p in PLANETS_7 if s[p] == s_12_from_l1]
    key_p = occ_12_l1[0] if occ_12_l1 else SIGN_LORDS[s_12_from_l1]
    kp_dig = _dignity_tier_raman(key_p, s[key_p])
    if kp_dig in ("Inimical", "Debility"):
        residence_verdict = "Strong Foreign Residence / Relocation Indicator (12th from L1 weak/inimical — p. 218)"
    elif h[key_p] in (1, 4, 5, 7, 9, 10) and kp_dig in ("Exaltation", "Own", "Friendly"):
        residence_verdict = "Prosperous Foreign Travel & Opportunity (12th from L1 dignified in Kendra/Trikona — p. 218)"
    else:
        residence_verdict = "Primarily Homeland Prosperity with Occasional Foreign Travel (p. 218)"

    # Travel purpose indicators (pp. 218-219)
    l9_links = {p for p in PLANETS_9 if s[p] == s[l9] or h[p] == 9 or (p in PLANETS_7 and (9 in graha_drishti_houses(p, h[p]) or h[l9] in graha_drishti_houses(p, h[p])))}
    purposes = []
    if l[4] in l9_links or "Mercury" in l9_links: purposes.append("Higher Education / Research / Teaching (H4 / Mercury linked to H9)")
    if l[10] in l9_links: purposes.append("Career & Professional Advancement (H10 linked to H9)")
    if "Jupiter" in l9_links: purposes.append("Lecturing, Spiritual, Cultural or Visiting-Scholar Missions (Jupiter linked to H9)")
    if l[11] in l9_links: purposes.append("Business Expansion & Financial Gains (H11 linked to H9)")
    if l[7] in l9_links or "Sun" in l9_links: purposes.append("Diplomatic / Delegation or Marriage-Related Relocation (H7 / Sun / Venus)")
    if l[6] in l9_links: purposes.append("Employer-Sponsored Assignment or Medical Travel (H6 linked to H9)")

    # Natal Paradesa & Jalapathana Sahams (pp. 229-235)
    h9_cusp = norm360(asc_lon + 240.0)
    paradesa_lon = _saham_raman(h9_cusp, planets[l9]["longitude"], planets[l1]["longitude"], asc_lon)
    jalapathana_lon = _saham_raman(105.0, planets["Saturn"]["longitude"], asc_lon, asc_lon)

    return {
        "homeland_vs_abroad_p218": {
            "twelfth_from_L1_sign": SIGNS[s_12_from_l1],
            "determinant_planet": key_p, "dignity": kp_dig, "verdict": residence_verdict,
        },
        "foreign_travel_purposes_p218": purposes or ["General travel / pilgrimage (check Dasa of H9/H12/H7 lords)"],
        "paradesa_saham_p229": {
            "longitude": round(paradesa_lon, 4), "formatted": sign_dms_str(paradesa_lon),
            "sign": SIGNS[int(paradesa_lon // 30.0)], "lord": SIGN_LORDS[int(paradesa_lon // 30.0)],
        },
        "jalapathana_saham_p230": {
            "longitude": round(jalapathana_lon, 4), "formatted": sign_dms_str(jalapathana_lon),
            "sign": SIGNS[int(jalapathana_lon // 30.0)], "lord": SIGN_LORDS[int(jalapathana_lon // 30.0)],
        },
        "source": "B.V. Raman HTJ Vol. 2 Ch. XIII pp. 217-236",
    }


# ---------------------------------------------------------------------------
# Chapter XIV — 3-Case Vocational Determinant & Career Classification
# ---------------------------------------------------------------------------

_PLANET_CAREER_GROUP_RAMAN = {
    "Sun":     ("Economic / Authority", "Government, executive leadership, administration, politics, gold/jewellery, medicine"),
    "Moon":    ("Economic / Public Service", "Hospitality, travel, marine/liquids, nursing, dairy, public-facing roles"),
    "Mars":    ("Economic / Technical-Defense", "Engineering, metallurgy, defense/police, surgery, machinery, real estate"),
    "Mercury": ("Intellectual / Trades", "Writing, journalism, mathematics, auditing/accounting, commerce, teaching, astrology"),
    "Jupiter": ("Intellectual / Advisory", "Law, judiciary, academia, finance/banking, counseling, philosophy, publishing"),
    "Venus":   ("Aesthetic / Luxury", "Arts, cinema, music, design, fashion, hospitality, perfumery, luxury trades"),
    "Saturn":  ("Mechanical / Operations", "Industry, mining, construction, agriculture, labor leadership, law, disciplined crafts"),
}

_H10_ELEMENT_CAREER_RAMAN = {
    "Fire":  "Engineering, iron/steel, combustion/automotive, leadership & dynamic enterprise (p. 261).",
    "Earth": "Administration, economics, construction, mining, agriculture & real estate (p. 262).",
    "Air":   "Intellectual, philosophy, writing, research, law & scientific analysis (p. 262).",
    "Water": "Chemistry, biology, dairy, shipping, liquids, healing & hospitality (p. 262).",
}

_H10_MODALITY_STYLE_RAMAN = {
    "Movable": "Enterprising, pioneering, sales, marketing & high-initiative roles (p. 262).",
    "Fixed":   "Persevering, deep research & steady institutional leadership (p. 262).",
    "Common":  "Versatile blend of initiative and steady analytical execution (p. 262).",
}


def evaluate_profession_raman2(
    asc_lon: float, asc_sign: int, planets: dict, vargas: dict, shadbala: dict, chara_karakas: list = None,
) -> dict:
    """
    Dr. B.V. Raman HTJ Vol. 2 Ch. XIV (pp. 243–279):
      - Strongest anchor among {Lagna, Moon, Sun}.
      - 3-Case Vocational Determinant (p. 246): vacant H10, single occupant, or multiple occupants.
      - H10 Element & Modality career styles + Jaimini Karakamsa vocational clues.
    """
    s = {p: planets[p]["sign_index"] for p in PLANETS_7}
    d9 = vargas["D-9"]["planets"]
    str_s = {p: shadbala.get(p, {}).get("total_rupas", 5.0) for p in PLANETS_7}
    l1 = SIGN_LORDS[asc_sign]

    anchors = [("Lagna", asc_sign, str_s[l1]), ("Moon", s["Moon"], str_s["Moon"]), ("Sun", s["Sun"], str_s["Sun"])]
    best_anchor, anchor_s, _ = max(anchors, key=lambda x: x[2])

    h10_s = (anchor_s + 9) % 12
    l10 = SIGN_LORDS[h10_s]
    l10_d9_lord = SIGN_LORDS[d9[l10]]
    h10_d9_lord = SIGN_LORDS[varga_sign(norm360(asc_lon + 270.0), 9)]
    occ_h10 = [p for p in PLANETS_7 if s[p] == h10_s]

    if not occ_h10:
        case_lbl = "Case 1 (Vacant H10): max(10th lord, D-9 lord of H10)"
        primary = max([l10, h10_d9_lord], key=lambda p: str_s[p])
    elif len(occ_h10) == 1:
        case_lbl = "Case 2 (Single H10 Occupant): max(10th lord, occupant, D-9 lord of L10)"
        primary = max([l10, occ_h10[0], l10_d9_lord], key=lambda p: str_s[p])
    else:
        case_lbl = "Case 3 (Multiple H10 Occupants): strongest D-9 lord of conjoined H10 planets"
        d9_lords_occ = [SIGN_LORDS[d9[p]] for p in occ_h10]
        primary = max(d9_lords_occ, key=lambda p: str_s[p])

    el_map = {0: "Fire", 1: "Earth", 2: "Air", 3: "Water"}
    mod_map = {0: "Movable", 1: "Fixed", 2: "Common"}
    h10_el = el_map[h10_s % 4]
    h10_mod = mod_map[h10_s % 3]
    grp, desc = _PLANET_CAREER_GROUP_RAMAN[primary]

    # Jaimini Karakamsa career clue (pp. 278-279)
    kk_clue = ""
    if chara_karakas:
        ak = chara_karakas[0]["planet"]
        kk_s = d9[ak]
        kk_occ = [p for p in PLANETS_9 if d9[p] == kk_s]
        if "Jupiter" in kk_occ: kk_clue = "Jupiter in Karakamsa: religious learning, advisory, teaching or spiritual vocation."
        elif "Mars" in kk_occ: kk_clue = "Mars in Karakamsa: electrical, mechanical, defense or metallurgical vocation."
        elif "Sun" in kk_occ and "Rahu" in kk_occ: kk_clue = "Sun+Rahu in Karakamsa: chemistry, pharmacy or anesthetics."
        elif "Venus" in kk_occ or "Moon" in kk_occ: kk_clue = "Moon/Venus in Karakamsa: journalism, writing, poetry or creative arts."
        elif "Sun" in kk_occ: kk_clue = "Sun with AK/Karakamsa: statesmanship, diplomacy or government service."

    return {
        "strongest_reference_anchor": best_anchor,
        "tenth_sign_from_anchor": SIGNS[h10_s],
        "tenth_lord": l10,
        "tenth_lord_d9_lord": l10_d9_lord,
        "tenth_occupants": occ_h10,
        "determinant_case_p246": case_lbl,
        "primary_vocational_planet": primary,
        "career_category": grp,
        "vocational_profile": desc,
        "h10_element_style": _H10_ELEMENT_CAREER_RAMAN[h10_el],
        "h10_modality_style": _H10_MODALITY_STYLE_RAMAN[h10_mod],
        "karakamsa_career_clue_p278": kk_clue or "Refer to primary vocational determinant and 10th-lord Navamsa.",
        "source": "B.V. Raman HTJ Vol. 2 Ch. XIV pp. 243-279",
    }


# ---------------------------------------------------------------------------
# Chapters XV & XVI — H7–H12 Timing Map, Gains, Bhavartha Ratnakara H12 & Moksha
# ---------------------------------------------------------------------------

_GAIN_SOURCE_H11_RAMAN = {
    "Sun": "Inheritance, authority & government", "Moon": "Mother, liquids, sea products, farms & hospitality",
    "Mars": "Factories, lands, rentals, litigation & self-exertion", "Mercury": "Teaching, writing, commerce, friends & uncles",
    "Jupiter": "Knowledge, science, law, publishing & progeny", "Venus": "Arts, cinema, music, luxury & partnerships",
    "Saturn": "Industries, labor, real estate & agriculture",
}

_BHAVARTHA_RATNAKARA_H12_FORTUNE = {
    "Sun":     "Sun in H12 -> Fortunate in 9th-house (Father/Fortune) & 1st-house matters (Bhavartha Ratnakara, p. 422-423).",
    "Moon":    "Moon in H12 -> Fortunate in 4th-house (Mother/Home) matters (Bhavartha Ratnakara, p. 423).",
    "Mars":    "Mars in H12 -> Fortunate in 3rd-house (Siblings/Courage) matters (Bhavartha Ratnakara, p. 422).",
    "Jupiter": "Jupiter in H12 -> Fortunate in 2nd/5th/10th/11th-house (Wealth/Children/Career/Gains) matters (p. 422-423).",
    "Venus":   "Venus in H12 -> Fortunate in 7th-house (Marriage/Partner) matters (Bhavartha Ratnakara, p. 423).",
    "Saturn":  "Saturn in H12 -> Fortunate in 6th/8th/12th-house (Longevity/Victory/Moksha) matters (p. 422-423).",
}


def evaluate_gains_expenses_moksha_raman2(
    asc_sign: int, planets: dict, vargas: dict, chara_karakas: list = None,
) -> dict:
    """
    Dr. B.V. Raman HTJ Vol. 2 Ch. XV & XVI (pp. 362–435):
      - Completes 5-Factor House Timing Influencer Map for Houses 7–12.
      - Ch. XV Gain Sources & 11th-Lord Vipat/Pratyak/Naidhana Tara caution (p. 365).
      - Ch. XVI Bhavartha Ratnakara 12th-House Karaka-Fortune dictum (pp. 422–423).
      - Ch. XVI Moksha / Spiritual Liberation Yogas (pp. 421–422).
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    l = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    moon_s = s["Moon"]
    d9 = vargas["D-9"]["planets"]

    # Complete 5-Factor House Timing Map for Houses 7..12
    karaka_map = {7: "Venus", 8: "Saturn", 9: "Sun", 10: "Mercury", 11: "Jupiter", 12: "Saturn"}
    house_influencers = {}
    for hn in range(7, 13):
        lh = l[hn]
        occ = [p for p in PLANETS_9 if h[p] == hn]
        asp_h = [p for p in PLANETS_7 if hn in graha_drishti_houses(p, h[p])]
        asp_l = [p for p in PLANETS_7 if p != lh and h[lh] in graha_drishti_houses(p, h[p])]
        conj_l = [p for p in PLANETS_9 if p != lh and s[p] == s[lh]]
        lh_moon = SIGN_LORDS[(moon_s + hn - 1) % 12]
        rc = {}
        for pl in ([lh] + occ + asp_h + asp_l + conj_l + [lh_moon, karaka_map[hn]]):
            rc[pl] = rc.get(pl, 0) + 1
        top_inf = sorted(rc.items(), key=lambda x: (-x[1], x[0]))
        house_influencers[f"H{hn}"] = {
            "lord": lh, "occupants": occ, "aspecting_house": asp_h,
            "aspecting_lord": asp_l, "conjoined_lord": conj_l,
            "lord_from_moon": lh_moon, "karaka": karaka_map[hn],
            "primary_timing_planets": [p for p, c in top_inf if c >= 2] or [lh],
        }

    # Ch. XV Gain Sources & 11th-lord Tara caution
    h11_occ = [p for p in PLANETS_7 if h[p] == 11]
    gain_sources = [{p: _GAIN_SOURCE_H11_RAMAN[p]} for p in h11_occ]
    nak_span = 360.0 / 27.0
    j_nak = min(26, max(0, int(norm360(planets["Moon"]["longitude"]) // nak_span)))
    l11_nak = min(26, max(0, int(norm360(planets[l[11]]["longitude"]) // nak_span)))
    l11_tara = (((l11_nak - j_nak) % 27) % 9) + 1
    l11_tara_caution = l11_tara in (3, 5, 7)

    # Ch. XVI Bhavartha Ratnakara 12th-House Karaka-Fortune dictum (pp. 422-423)
    h12_karaka_fortunes = [
        _BHAVARTHA_RATNAKARA_H12_FORTUNE[p]
        for p in ("Sun", "Moon", "Mars", "Jupiter", "Venus", "Saturn") if h[p] == 12
    ]

    # Ch. XVI Moksha / Spiritual Liberation Yogas (pp. 421-422)
    moksha_yogas = []
    if chara_karakas:
        kk_s = d9[chara_karakas[0]["planet"]]
        if ((d9["Ketu"] - kk_s) % 12) + 1 == 12:
            moksha_yogas.append("Kaivalya Yoga (p. 422): Ketu in 12th from Karakamsa -> Final Emancipation.")
    if h["Jupiter"] == 12 and l[10] == "Jupiter":
        moksha_yogas.append("Celestial Attainment Yoga (p. 421): Jupiter as 10th lord in H12.")
    if s["Jupiter"] == 3 and d9["Jupiter"] == 8 and sum(1 for p in PLANETS_7 if h[p] in (1, 4, 7, 10)) >= 3:
        moksha_yogas.append("Brahmaloka Yoga (p. 422): Exalted Jupiter in Cancer with Sagittarius D-9 & 3+ Kendra planets.")
    if asc_sign == 2 and s["Mars"] == 11 and s["Mercury"] == 11:
        moksha_yogas.append("Gemini-Pisces Moksha Yoga (p. 422): Gemini Ascendant with Mars & Mercury in Pisces.")

    return {
        "house_timing_influencers_H7_H12": house_influencers,
        "eleventh_house_gain_sources_ch15": gain_sources,
        "eleventh_lord_adverse_tara_p365": l11_tara_caution,
        "bhavartha_ratnakara_h12_fortunes_p422": h12_karaka_fortunes,
        "moksha_spiritual_yogas_p422": moksha_yogas,
        "source": "B.V. Raman HTJ Vol. 2 Ch. XV & XVI",
    }
