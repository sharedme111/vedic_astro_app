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
