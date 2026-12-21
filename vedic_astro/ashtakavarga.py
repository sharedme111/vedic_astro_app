"""
Ashtakavarga System (BPHS Ch. 66-72, Phaladeepika Ch. 23, P.V.R. Narasimha Rao Ch. 12).
Computes:
  - Bhinna Ashtakavarga (BAV) for Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn
  - Sarvashtakavarga / Samudaya Ashtakavarga (SAV, invariant sum = 337)
  - Trikona Sodhana (Trinal Reduction)
  - Ekadhipatya Sodhana (Co-owned Reduction) -> Sodhita Ashtakavarga
  - Rasi Pinda, Graha Pinda & Sodhya Pinda
"""

from .constants import SIGNS, PLANETS_7

# Exact Parasari benefic houses (1-indexed from each contributor) for each planet's BAV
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
        "Moon":      (1, 3, 6, 7, 10, 11),
        "Mars":      (2, 3, 5, 6, 9, 10, 11),
        "Mercury":   (1, 3, 4, 5, 7, 8, 10, 11),
        "Jupiter":   (1, 4, 7, 8, 10, 11, 12),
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
        "Mars":      (3, 5, 6, 9, 11, 12),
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

# Rasi Multipliers (BPHS Ch. 71): Aries..Pisces
RASI_MULTIPLIERS = [7, 10, 8, 4, 10, 5, 7, 8, 9, 5, 11, 12]

# Graha Multipliers (BPHS Ch. 71)
GRAHA_MULTIPLIERS = {
    "Sun": 5, "Moon": 5, "Mars": 8, "Mercury": 5,
    "Jupiter": 10, "Venus": 7, "Saturn": 5,
}


def trikona_sodhana(rekhas: list) -> list:
    """Apply Trikona Sodhana (Trinal Reduction) across the 4 trinal groups."""
    out = list(rekhas)
    for start in range(4):
        idxs = (start, start + 4, start + 8)
        vals = [out[i] for i in idxs]
        zeros = vals.count(0)
        if zeros >= 2:
            if zeros == 2:
                for i in idxs:
                    out[i] = 0
            continue
        m = min(vals)
        for i in idxs:
            out[i] -= m
    return out


def ekadhipatya_sodhana(rekhas: list, occupied_signs: set) -> list:
    """Apply Ekadhipatya Sodhana (Co-owned Sign Reduction) for dual-ruled signs."""
    out = list(rekhas)
    dual_pairs = [(0, 7), (1, 6), (2, 5), (8, 11), (9, 10)]  # Ma, Ve, Me, Ju, Sa
    for s1, s2 in dual_pairs:
        v1, v2 = out[s1], out[s2]
        if v1 == 0 or v2 == 0:
            continue
        o1 = s1 in occupied_signs
        o2 = s2 in occupied_signs
        if o1 and o2:
            continue  # Both occupied -> no reduction
        elif (not o1) and (not o2):
            if v1 == v2:
                out[s1] = 0
                out[s2] = 0
            else:
                m = min(v1, v2)
                out[s1] = m
                out[s2] = m
        else:
            # One occupied, one unoccupied
            occ, unocc = (s1, s2) if o1 else (s2, s1)
            if out[unocc] < out[occ]:
                out[unocc] = 0
            elif out[unocc] > out[occ]:
                out[unocc] = out[occ]
            else:
                out[unocc] = 0
    return out


def compute_ashtakavarga(asc_sign: int, planets: dict) -> dict:
    """
    Compute BAV for all 7 planets, SAV (by sign and by house), Trikona/Ekadhipatya
    reductions, and Sodhya Pinda.
    """
    pos = {p: planets[p]["sign_index"] for p in PLANETS_7}
    pos["Ascendant"] = asc_sign
    occupied_7 = set(planets[p]["sign_index"] for p in PLANETS_7)

    bav = {}
    sodhita = {}
    pindas = {}
    sav_by_sign = [0] * 12

    for target in PLANETS_7:
        counts = [0] * 12
        for contrib, houses in BAV_RULES[target].items():
            c_sign = pos[contrib]
            for h in houses:
                s_idx = (c_sign + h - 1) % 12
                counts[s_idx] += 1
        bav[target] = counts
        for i in range(12):
            sav_by_sign[i] += counts[i]

        # Reductions & Pindas
        tri = trikona_sodhana(counts)
        eka = ekadhipatya_sodhana(tri, occupied_7)
        sodhita[target] = eka

        rasi_pinda = sum(eka[i] * RASI_MULTIPLIERS[i] for i in range(12))
        graha_pinda = sum(eka[planets[p]["sign_index"]] * GRAHA_MULTIPLIERS[p] for p in PLANETS_7)
        pindas[target] = {
            "rasi_pinda": rasi_pinda,
            "graha_pinda": graha_pinda,
            "sodhya_pinda": rasi_pinda + graha_pinda,
        }

    sav_by_house = {h: sav_by_sign[(asc_sign + h - 1) % 12] for h in range(1, 13)}

    return {
        "bav": bav,
        "sav_by_sign": sav_by_sign,
        "sav_by_house": sav_by_house,
        "sav_total": sum(sav_by_sign),
        "sodhita_bav": sodhita,
        "pindas": pindas,
    }
