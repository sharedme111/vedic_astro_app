"""
Ashtakavarga System (BPHS Vol. 2 Ch. 66-72, Phaladeepika Ch. 23, P.V.R. Narasimha Rao Ch. 12).
Supports both 'parasara' (BPHS/PVR) and 'phaladeepika'/'astrosage' (Phaladeepika/Raman) schools,
Prastharashtakavarga (8x12 contributor matrix), Kaksha lords, Lagna BAV (49), SAV (337),
Trikona/Ekadhipatya reductions, and Sodhya Pinda.
"""

from .constants import SIGNS, PLANETS_7

BAV_RULES = {
    "Sun": {
        "Sun":       (1, 2, 4, 7, 8, 9, 10, 11),
        "Moon":      (3, 6, 10, 11),
        "Mars":      (1, 2, 4, 7, 8, 9, 10, 11),
        "Mercury":   (3, 5, 6, 9, 10, 11, 12),
        "Jupiter":   (5, 6, 9, 11),
        "Venus":     (6, 7, 12),
        "Saturn":    (1, 2, 4, 7, 8, 9, 10, 11),
        "Ascendant": (3, 4, 6, 10, 11, 12),
    },
    "Moon": {
        "Sun":       (3, 6, 7, 8, 10, 11),
        "Moon":      (1, 3, 6, 7, 9, 10, 11),
        "Mars":      (2, 3, 5, 6, 10, 11),
        "Mercury":   (1, 3, 4, 5, 7, 8, 10, 11),
        "Jupiter":   (1, 2, 4, 7, 8, 10, 11),
        "Venus":     (3, 4, 5, 7, 9, 10, 11),
        "Saturn":    (3, 5, 6, 11),
        "Ascendant": (3, 6, 10, 11),
    },
    "Mars": {
        "Sun":       (3, 5, 6, 10, 11),
        "Moon":      (3, 6, 11),
        "Mars":      (1, 2, 4, 7, 8, 10, 11),
        "Mercury":   (3, 5, 6, 11),
        "Jupiter":   (6, 10, 11, 12),
        "Venus":     (6, 8, 11, 12),
        "Saturn":    (1, 4, 7, 8, 9, 10, 11),
        "Ascendant": (1, 3, 6, 10, 11),
    },
    "Mercury": {
        "Sun":       (5, 6, 9, 11, 12),
        "Moon":      (2, 4, 6, 8, 10, 11),
        "Mars":      (1, 2, 4, 7, 8, 9, 10, 11),
        "Mercury":   (1, 3, 5, 6, 9, 10, 11, 12),
        "Jupiter":   (6, 8, 11, 12),
        "Venus":     (1, 2, 3, 4, 5, 8, 9, 11),
        "Saturn":    (1, 2, 4, 7, 8, 9, 10, 11),
        "Ascendant": (1, 2, 4, 6, 8, 10, 11),
    },
    "Jupiter": {
        "Sun":       (1, 2, 3, 4, 7, 8, 9, 10, 11),
        "Moon":      (2, 5, 7, 9, 11),
        "Mars":      (1, 2, 4, 7, 8, 10, 11),
        "Mercury":   (1, 2, 4, 5, 6, 9, 10, 11),
        "Jupiter":   (1, 2, 3, 4, 7, 8, 10, 11),
        "Venus":     (2, 5, 6, 9, 10, 11),
        "Saturn":    (3, 5, 6, 12),
        "Ascendant": (1, 2, 4, 5, 6, 7, 9, 10, 11),
    },
    "Venus": {
        "Sun":       (8, 11, 12),
        "Moon":      (1, 2, 3, 4, 5, 8, 9, 11, 12),
        "Mars":      (3, 4, 6, 9, 11, 12),
        "Mercury":   (3, 5, 6, 9, 11),
        "Jupiter":   (5, 8, 9, 10, 11),
        "Venus":     (1, 2, 3, 4, 5, 8, 9, 10, 11),
        "Saturn":    (3, 4, 5, 8, 9, 10, 11),
        "Ascendant": (1, 2, 3, 4, 5, 8, 9, 11),
    },
    "Saturn": {
        "Sun":       (1, 2, 4, 7, 8, 10, 11),
        "Moon":      (3, 6, 11),
        "Mars":      (3, 5, 6, 10, 11, 12),
        "Mercury":   (6, 8, 9, 10, 11, 12),
        "Jupiter":   (5, 6, 11, 12),
        "Venus":     (6, 11, 12),
        "Saturn":    (3, 5, 6, 11),
        "Ascendant": (1, 3, 4, 6, 10, 11),
    },
}

BAV_RULES_PHALADEEPIKA = {p: dict(r) for p, r in BAV_RULES.items()}
BAV_RULES_PHALADEEPIKA["Moon"]["Moon"] = (1, 3, 6, 7, 10, 11)
BAV_RULES_PHALADEEPIKA["Moon"]["Mars"] = (2, 3, 5, 6, 9, 10, 11)
BAV_RULES_PHALADEEPIKA["Moon"]["Jupiter"] = (1, 4, 7, 8, 10, 11, 12)
BAV_RULES_PHALADEEPIKA["Venus"]["Mars"] = (3, 5, 6, 9, 11, 12)

KAKSHA_LORDS = ["Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon", "Ascendant"]

LAGNA_BAV_RULES = {
    "Sun":       (3, 4, 6, 10, 11, 12),
    "Moon":      (3, 6, 10, 11, 12),
    "Mars":      (1, 3, 6, 10, 11),
    "Mercury":   (1, 2, 4, 6, 8, 10, 11),
    "Jupiter":   (1, 2, 4, 5, 6, 7, 9, 10, 11),
    "Venus":     (1, 2, 3, 4, 5, 8, 9),
    "Saturn":    (1, 3, 4, 6, 10, 11),
    "Ascendant": (3, 6, 10, 11),
}

RASI_MULTIPLIERS = [7, 10, 8, 4, 10, 5, 7, 8, 9, 5, 11, 12]
GRAHA_MULTIPLIERS = {"Sun": 5, "Moon": 5, "Mars": 8, "Mercury": 5, "Jupiter": 10, "Venus": 7, "Saturn": 5}


def trikona_sodhana(rekhas: list) -> list:
    out = list(rekhas)
    for start in range(4):
        idxs = (start, start + 4, start + 8)
        vals = [out[i] for i in idxs]
        if 0 in vals:
            continue
        m = min(vals)
        for i in idxs:
            out[i] -= m
    return out


def ekadhipatya_sodhana(rekhas: list, occupied_signs: set) -> list:
    out = list(rekhas)
    dual_pairs = [(0, 7), (1, 6), (2, 5), (8, 11), (9, 10)]
    for s1, s2 in dual_pairs:
        v1, v2 = out[s1], out[s2]
        if v1 == 0 or v2 == 0:
            continue
        o1, o2 = s1 in occupied_signs, s2 in occupied_signs
        if o1 and o2:
            continue
        elif (not o1) and (not o2):
            if v1 == v2:
                out[s1] = out[s2] = 0
            else:
                out[s1] = out[s2] = min(v1, v2)
        else:
            occ, unocc = (s1, s2) if o1 else (s2, s1)
            if out[unocc] < out[occ]:
                out[unocc] = 0
            elif out[unocc] > out[occ]:
                out[unocc] = out[occ]
            else:
                out[unocc] = 0
    return out


def kaksha_lord_for_degree(deg_in_sign: float) -> str:
    idx = min(7, max(0, int((deg_in_sign % 30.0) / 3.75)))
    return KAKSHA_LORDS[idx]


def compute_ashtakavarga(asc_sign: int, planets: dict, school: str = "parasara") -> dict:
    sch = (school or "parasara").strip().lower()
    rules_map = BAV_RULES_PHALADEEPIKA if sch in ("phaladeepika", "astrosage", "raman") else BAV_RULES
    school_label = "phaladeepika" if rules_map is BAV_RULES_PHALADEEPIKA else "parasara"

    pos = {p: planets[p]["sign_index"] for p in PLANETS_7}
    pos["Ascendant"] = asc_sign
    occupied_7 = set(planets[p]["sign_index"] for p in PLANETS_7)

    bav, prasthara, trikona_bav, sodhita, pindas = {}, {}, {}, {}, {}
    sav_by_sign = [0] * 12

    for target in PLANETS_7:
        counts = [0] * 12
        matrix = {}
        for contrib in KAKSHA_LORDS:
            row = [0] * 12
            c_sign = pos[contrib]
            for h in rules_map[target][contrib]:
                s_idx = (c_sign + h - 1) % 12
                row[s_idx] = 1
                counts[s_idx] += 1
            matrix[contrib] = row
        bav[target] = counts
        prasthara[target] = matrix
        for i in range(12):
            sav_by_sign[i] += counts[i]

        tri = trikona_sodhana(counts)
        eka = ekadhipatya_sodhana(tri, occupied_7)
        trikona_bav[target] = tri
        sodhita[target] = eka

        rasi_pinda = sum(eka[i] * RASI_MULTIPLIERS[i] for i in range(12))
        graha_pinda = sum(eka[planets[p]["sign_index"]] * GRAHA_MULTIPLIERS[p] for p in PLANETS_7)
        pindas[target] = {
            "rasi_pinda": rasi_pinda,
            "graha_pinda": graha_pinda,
            "sodhya_pinda": rasi_pinda + graha_pinda,
        }

    lagna_bav = [0] * 12
    for contrib, houses in LAGNA_BAV_RULES.items():
        c_sign = pos[contrib]
        for h in houses:
            lagna_bav[(c_sign + h - 1) % 12] += 1

    sav_by_house = {h: sav_by_sign[(asc_sign + h - 1) % 12] for h in range(1, 13)}

    return {
        "school": school_label,
        "bav": bav,
        "prasthara": prasthara,
        "lagna_bav": lagna_bav,
        "lagna_bav_total": sum(lagna_bav),
        "sav_by_sign": sav_by_sign,
        "sav_by_house": sav_by_house,
        "sav_total": sum(sav_by_sign),
        "trikona_bav": trikona_bav,
        "sodhita_bav": sodhita,
        "pindas": pindas,
    }

def compute_shodhya_pinda_triggers_bphs70(ashtakavarga: dict, planets: dict) -> dict:
    """
    Shodhya / Yoga Pinda Saturn Transit Triggers (BPHS Vol. 2 Ch. 70 v.6-11, pp. 882-884):
      - Multiply the BAV rekhas in the key significator house from a planet by that planet's Yoga Pinda:
          * Sun -> 9th from Sun (Father)
          * Moon -> 4th from Moon (Mother)
          * Mars -> 3rd from Mars (Co-born)
          * Mercury -> 4th from Mercury (Livelihood / Friends)
          * Jupiter -> 5th from Jupiter (Children)
          * Venus -> 7th from Venus (Spouse)
          * Saturn -> 8th from Saturn (Longevity)
      - Product % 27 (1..27) -> sensitive Nakshatra & its 5th/9th trine Nakshatras (+9, +18 mod 27).
      - Product % 12 (1..12) -> sensitive Rasi & its 5th/9th trine Rasis (+4, +8 mod 12).
    """
    from .constants import NAKSHATRAS
    targets = [
        ("Sun", 9, "Father"),
        ("Moon", 4, "Mother"),
        ("Mars", 3, "Co-born"),
        ("Mercury", 4, "Friends / Livelihood"),
        ("Jupiter", 5, "Progeny"),
        ("Venus", 7, "Spouse"),
        ("Saturn", 8, "Longevity"),
    ]
    out = {}
    for pl, house_off, domain in targets:
        p_s = planets[pl]["sign_index"]
        ref_s = (p_s + house_off - 1) % 12
        rekhas = ashtakavarga["bav"][pl][ref_s]
        yp = ashtakavarga["pindas"][pl]["sodhya_pinda"]
        prod = rekhas * yp
        if prod == 0:
            out[pl] = {"domain": domain, "ref_sign": SIGNS[ref_s], "rekhas": rekhas, "yoga_pinda": yp, "product": 0, "nakshatras": [], "rasis": []}
            continue
        nk1 = (prod % 27) or 27  # 1..27
        nk_trines = [NAKSHATRAS[(nk1 - 1 + k * 9) % 27][0] for k in range(3)]
        rs1 = (prod % 12) or 12  # 1..12
        rs_trines = [SIGNS[(rs1 - 1 + k * 4) % 12] for k in range(3)]
        out[pl] = {
            "domain": domain,
            "ref_sign": SIGNS[ref_s],
            "rekhas": rekhas,
            "yoga_pinda": yp,
            "product": prod,
            "sensitive_nakshatra": nk_trines[0],
            "nakshatra_trines": nk_trines,
            "sensitive_rasi": rs_trines[0],
            "rasi_trines": rs_trines,
            "source": "BPHS Vol. 2 Ch. 70 v.6-11",
        }
    return out


def compute_ashtakavarga_longevity_bphs71(ashtakavarga: dict) -> dict:
    """
    Ashtakavarga Rekha-to-Longevity Table (BPHS Vol. 2 Ch. 71 v.1-4, pp. 895-896):
      0->2d, 1->14d, 2->1d, 3->0.5d, 4->7d, 5->2y, 6->4y, 7->6y, 8->8y.
      Half of the sum across all 7 planets + Ascendant BAV yields the Ashtakavarga span.
    """
    yrs_tbl = {0: 0.0, 1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0, 5: 2.0, 6: 4.0, 7: 6.0, 8: 8.0}
    days_tbl = {0: 2.0, 1: 14.0, 2: 1.0, 3: 0.5, 4: 7.0, 5: 0.0, 6: 0.0, 7: 0.0, 8: 0.0}
    by_chart = {}
    grand_years = 0.0
    for key, arr in list(ashtakavarga["bav"].items()) + [("Ascendant", ashtakavarga["lagna_bav"])]:
        gross_y = sum(yrs_tbl.get(r, 0.0) for r in arr)
        gross_d = sum(days_tbl.get(r, 0.0) for r in arr)
        net_y = (gross_y + gross_d / 360.0) / 2.0
        by_chart[key] = {"gross_years": gross_y, "gross_days": gross_d, "net_years": round(net_y, 4)}
        grand_years += net_y
    return {
        "by_chart": by_chart,
        "total_years": round(grand_years, 2),
        "source": "BPHS Vol. 2 Ch. 71 v.1-4",
    }


def evaluate_samudaya_ashtakavarga_bphs72(asc_sign: int, planets: dict, ashtakavarga: dict) -> dict:
    """
    Aggregational (Samudaya) Ashtakavarga Rules (BPHS Vol. 2 Ch. 72 v.3-31, pp. 897-904):
      - v.7-8 Wealth Pattern: SAV(H11) > SAV(H10) AND SAV(H12) < SAV(H11) AND SAV(H1) strong (>=30 or highest).
      - v.9-10 Three Life-Stage Sections: Childhood (H1-4), Youth (H5-8), Old Age (H9-12) by benefic vs malefic count.
      - v.11-29 Solar-Month SAV Alerts: signs <25 (caution), >=30 (auspicious), >=40 (highly prosperous).
    """
    sav_h = ashtakavarga["sav_by_house"]
    sav_s = ashtakavarga["sav_by_sign"]
    wealth_pattern = (sav_h[11] > sav_h[10]) and (sav_h[12] < sav_h[11]) and (sav_h[1] >= 30)
    lagna_is_highest = (sav_h[1] == max(sav_h.values()))

    nat_bens = {"Jupiter", "Venus", "Mercury", "Moon"}
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    p_h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in planets}
    stages = {}
    for lbl, hr in (("childhood_h1_4", (1, 2, 3, 4)), ("youth_h5_8", (5, 6, 7, 8)), ("old_age_h9_12", (9, 10, 11, 12))):
        nb = sum(1 for p in nat_bens if p in p_h and p_h[p] in hr)
        nm = sum(1 for p in nat_mals if p in p_h and p_h[p] in hr)
        verdict = "Happy / Supportive (more benefics)" if nb > nm else ("Strained / Effortful (more malefics)" if nm > nb else "Mixed (balanced)")
        stages[lbl] = {"benefics": nb, "malefics": nm, "verdict": verdict}

    caution_months = [{"sign": SIGNS[i], "bindus": sav_s[i]} for i in range(12) if sav_s[i] < 25]
    prosperous_months = [{"sign": SIGNS[i], "bindus": sav_s[i], "tier": "Peak (>=40)" if sav_s[i] >= 40 else "Strong (30-39)"} for i in range(12) if sav_s[i] >= 30]

    return {
        "wealth_pattern_v7_8": wealth_pattern,
        "lagna_highest_sav": lagna_is_highest,
        "life_stages_v9_10": stages,
        "caution_solar_months_under_25": caution_months,
        "prosperous_solar_months_30_plus": prosperous_months,
        "source": "BPHS Vol. 2 Ch. 72 v.3-31",
    }
