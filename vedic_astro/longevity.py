"""
Longevity (Ayurdaya) & Maraka Analysis.
Based on BPHS Ch. 43-44, Brihat Jataka Ch. 7 (Pindayurdaya + Lagnayurdaya + all 4 Haranas),
P.V.R. Narasimha Rao Ch. 14.4 (Method of Three Pairs), and B.V. Raman Vols. 1 & 2.
"""

from .constants import (
    SIGNS, SIGN_LORDS, SIGN_MODALITIES, PLANETS_7,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_OWN_SIGNS, NATURAL_ENEMIES,
)
from .ephemeris import norm360, norm180
from .vargas import varga_sign
from .strengths import check_combustion


def _pair_category(mod1: str, mod2: str) -> str:
    """Method of Three Pairs (BPHS / Jaimini / PVR Ch. 14.4 Table 33)."""
    pair = {mod1, mod2}
    if mod1 == mod2:
        if mod1 == "Movable": return "Long"
        if mod1 == "Fixed":   return "Short"
        return "Medium"
    if pair == {"Movable", "Fixed"}: return "Medium"
    if pair == {"Movable", "Dual"}:  return "Short"
    return "Long"  # Fixed + Dual


def compute_longevity_and_marakas(
    asc_sign: int,
    planets: dict,
    special_lagnas: dict,
    asc_lon: float = None,
) -> dict:
    """
    1. Method of Three Pairs (Lagna Lord & 8th Lord; Moon & Saturn; Lagna & Hora Lagna)
       -> Alpayu (Short: 0-36), Madhyayu (Medium: 36-72), Purnayu (Long: 72-108).
    2. Maraka (death-inflicting) planets (2nd & 7th lords and occupants).
    3. Full Classical Pindayurdaya + Lagnayurdaya + 4 Haranas (Brihat Jataka Ch. 7 v.1-5):
       - Chakrapatha Harana (Houses 12..7: malefics 1, 1/2, 1/3, 1/4, 1/5, 1/6;
         benefics 1/2, 1/4, 1/6, 1/8, 1/10, 1/12)
       - Astangata Harana (-1/2 if combust, exempting Venus & Saturn)
       - Satrukshetra Harana (-1/3 if in natural enemy's sign, exempting Mars)
       - Krurodaya Harana (reduction if natural malefic occupies Lagna without a benefic)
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
        mapping = {
            "Long": ("Purnayu (Long Life)", "72 - 108 years"),
            "Medium": ("Madhyayu (Medium Life)", "36 - 72 years"),
            "Short": ("Alpayu (Short Life)", "0 - 36 years"),
        }
        span, yrs_range = mapping[m_p3]

    # Maraka planets (2nd & 7th house lords & occupants)
    l2 = SIGN_LORDS[(asc_sign + 1) % 12]
    l7 = SIGN_LORDS[(asc_sign + 6) % 12]
    occ_2 = [p for p in PLANETS_7 if ((planets[p]["sign_index"] - asc_sign) % 12) + 1 == 2]
    occ_7 = [p for p in PLANETS_7 if ((planets[p]["sign_index"] - asc_sign) % 12) + 1 == 7]
    marakas = sorted(set([l2, l7] + occ_2 + occ_7))

    # Full Pindayurdaya (Brihat Jataka Ch. 7 v.1-5)
    max_pinda = {"Sun": 19.0, "Moon": 25.0, "Mars": 15.0, "Mercury": 12.0, "Jupiter": 15.0, "Venus": 21.0, "Saturn": 20.0}
    moon_sun_diff = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    nat_benefics = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if moon_sun_diff < 180.0 else set())

    # Chakrapatha Harana loss fractions for visible western half (Houses 12..7)
    chakra_mal = {12: 1.0, 11: 1.0 / 2.0, 10: 1.0 / 3.0, 9: 1.0 / 4.0, 8: 1.0 / 5.0, 7: 1.0 / 6.0}
    chakra_ben = {12: 1.0 / 2.0, 11: 1.0 / 4.0, 10: 1.0 / 6.0, 9: 1.0 / 8.0, 8: 1.0 / 10.0, 7: 1.0 / 12.0}

    pinda_breakdown = {}
    haranas_applied = {}
    pinda_total = 0.0

    # Precompute strongest planet per visible house (H7..H12) for BPHS Ch. 43 Vyayadi Harana rule
    house_strongest = {}
    for h_vis in range(7, 13):
        occ = [q for q in PLANETS_7 if ((planets[q]["sign_index"] - asc_sign) % 12) + 1 == h_vis]
        if occ:
            house_strongest[h_vis] = min(
                occ,
                key=lambda q: abs(norm180(planets[q]["longitude"] - (PLANET_EXALTATION[q][0] * 30.0 + PLANET_EXALTATION[q][1]))),
            )

    for p in PLANETS_7:
        ex_s, ex_d = PLANET_EXALTATION[p]
        ex_lon = ex_s * 30.0 + ex_d
        dist_from_ex = abs(norm180(planets[p]["longitude"] - ex_lon))
        base_yrs = max_pinda[p] * (1.0 - (dist_from_ex / 360.0))
        candidate_losses = []

        # 1. Chakrapatha / Vyayadi Harana (Houses 7..12; only strongest planet in a multi-planet house)
        h_num = ((planets[p]["sign_index"] - asc_sign) % 12) + 1
        if h_num in chakra_mal and house_strongest.get(h_num) == p:
            loss = chakra_ben[h_num] if p in nat_benefics else chakra_mal[h_num]
            candidate_losses.append((loss, f"Chakrapatha H{h_num} (-{loss*100:.1f}%)"))

        # 2. Astangata Harana (combust -> -1/2, except Venus & Saturn per Brihat Jataka Ch. 7 v.4)
        if p not in ("Sun", "Venus", "Saturn") and check_combustion(p, planets)["combust"]:
            candidate_losses.append((0.5, "Astangata (-50%)"))

        # 3. Satrukshetra Harana (natural enemy sign -> -1/3, except Mars per Brihat Jataka Ch. 7 v.2)
        sign_lord = SIGN_LORDS[planets[p]["sign_index"]]
        if p != "Mars" and (not planets[p].get("retrograde", False)) and sign_lord in NATURAL_ENEMIES.get(p, set()):
            candidate_losses.append((1.0 / 3.0, "Satrukshetra (-33.3%)"))

        # BPHS Ch. 43 (p. 424): If a planet attracts multiple Haranas, ONLY THE LARGEST single reduction applies
        notes = []
        if candidate_losses:
            max_loss, max_label = max(candidate_losses, key=lambda x: x[0])
            yrs = base_yrs * (1.0 - max_loss)
            notes.append(max_label)
            if len(candidate_losses) > 1:
                notes.append("(BPHS Ch. 43: max single Harana applied)")
        else:
            yrs = base_yrs

        pinda_breakdown[p] = round(yrs, 2)
        if notes:
            haranas_applied[p] = notes
        pinda_total += yrs

    # 4. Lagnayurdaya (Brihat Jataka Ch. 7 v.1 notes: 1 year per completed sign of Lagna,
    #    or navamsa-elapsed years / 108 proportional; standard simplified: completed signs + degree fraction)
    eff_asc_lon = norm360(asc_lon) if asc_lon is not None else (asc_sign * 30.0 + 15.0)
    lagnayurdaya = eff_asc_lon / 30.0  # 0..12 years
    gross_total = pinda_total + lagnayurdaya

    # 5. Krurodaya Harana (Brihat Jataka Ch. 7 v.5): Malefic in Lagna without benefic aspect/conjunction
    #    reduces total by (navamsas elapsed in Lagna / 108) * total (capped conservatively)
    lagna_occupants = [p for p in PLANETS_7 if ((planets[p]["sign_index"] - asc_sign) % 12) + 1 == 1]
    mal_in_lagna = [p for p in lagna_occupants if p not in nat_benefics]
    ben_in_lagna = [p for p in lagna_occupants if p in nat_benefics]
    krurodaya_red = 0.0
    if mal_in_lagna and not ben_in_lagna:
        navamsas_elapsed = eff_asc_lon / (30.0 / 9.0)
        frac = min(0.5, navamsas_elapsed / 108.0)
        krurodaya_red = gross_total * frac
        gross_total -= krurodaya_red

    # 6. Amsayurdaya (Exact BPHS Vol. 1 Ch. 43 v.18-22, pp. 426-428)
    amsa_by_planet = {}
    amsa_total = 0.0
    for p in PLANETS_7:
        plon = norm360(planets[p]["longitude"])
        ps = planets[p]["sign_index"]
        raw_y = (plon / (30.0 / 9.0)) % 12.0

        own_signs = PLANET_OWN_SIGNS.get(p, [])
        d9_s = varga_sign(plon, 9)
        d3_s = varga_sign(plon, 3)
        if PLANET_EXALTATION[p][0] == ps or ps in own_signs:
            raw_y *= 3.0
        elif d9_s in own_signs or d3_s in own_signs or d9_s == ps:
            raw_y *= 2.0

        c_losses = []
        h_num = ((ps - asc_sign) % 12) + 1
        if h_num in chakra_mal and house_strongest.get(h_num) == p:
            c_losses.append(chakra_ben[h_num] if p in nat_benefics else chakra_mal[h_num])
        if p not in ("Sun", "Venus", "Saturn") and check_combustion(p, planets)["combust"]:
            c_losses.append(0.5)
        if PLANET_DEBILITATION[p][0] == ps:
            c_losses.append(0.5)
        sign_lord = SIGN_LORDS[ps]
        if p != "Mars" and (not planets[p].get("retrograde", False)) and sign_lord in NATURAL_ENEMIES.get(p, set()):
            c_losses.append(1.0 / 3.0)
        if c_losses:
            raw_y *= (1.0 - max(c_losses))

        amsa_by_planet[p] = round(raw_y, 2)
        amsa_total += raw_y
    amsa_lagna = (eff_asc_lon / (30.0 / 9.0)) % 12.0
    amsa_total += amsa_lagna

    # 7. Naisargayurdaya (BPHS Vol. 1 Ch. 43 v.16-17, p. 426: Lagnayurdaya + same Haranas as Pindayu)
    naisarga_max = {"Sun": 20.0, "Moon": 1.0, "Mars": 2.0, "Mercury": 9.0, "Jupiter": 18.0, "Venus": 20.0, "Saturn": 50.0}
    naisarga_total = lagnayurdaya - krurodaya_red
    for p in PLANETS_7:
        ex_s, ex_d = PLANET_EXALTATION[p]
        dist_ex = abs(norm180(planets[p]["longitude"] - (ex_s * 30.0 + ex_d)))
        ny = naisarga_max[p] * (1.0 - dist_ex / 360.0)
        n_losses = []
        h_num = ((planets[p]["sign_index"] - asc_sign) % 12) + 1
        if h_num in chakra_mal and house_strongest.get(h_num) == p:
            n_losses.append(chakra_ben[h_num] if p in nat_benefics else chakra_mal[h_num])
        if p not in ("Sun", "Venus", "Saturn") and check_combustion(p, planets)["combust"]:
            n_losses.append(0.5)
        sign_lord = SIGN_LORDS[planets[p]["sign_index"]]
        if p != "Mars" and (not planets[p].get("retrograde", False)) and sign_lord in NATURAL_ENEMIES.get(p, set()):
            n_losses.append(1.0 / 3.0)
        if n_losses:
            ny *= (1.0 - max(n_losses))
        naisarga_total += ny

    saura_factor = 0.9856034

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
            "total_years": round(gross_total, 2),
            "planets_years": round(pinda_total, 2),
            "lagnayurdaya_years": round(lagnayurdaya, 2),
            "krurodaya_reduction": round(krurodaya_red, 2),
            "by_planet": pinda_breakdown,
            "haranas_applied": haranas_applied,
        },
        "amsayurdaya_estimate": {"total_years": round(amsa_total, 2), "saura_years": round(amsa_total * saura_factor, 2), "lagna_years": round(amsa_lagna, 2), "by_planet": amsa_by_planet},
        "naisargayurdaya_estimate": {"total_years": round(naisarga_total, 2), "saura_years": round(naisarga_total * saura_factor, 2)},
    }
