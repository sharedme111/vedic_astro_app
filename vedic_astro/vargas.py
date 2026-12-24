"""
Divisional Charts (Shodashavarga D-1 to D-60) & Vimsopaka Bala (20-point strength).
Implements exact classical Parasari definitions from BPHS Ch. 6 & Ch. 7
and P.V.R. Narasimha Rao (Vedic Astrology: An Integrated Approach, Ch. 4).
"""

from .constants import (
    SIGNS, SIGN_LORDS, SHASHTIAMSA_DEITIES, PLANETS_7,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_MOOLATRIKONA,
    PLANET_OWN_SIGNS, NATURAL_FRIENDS, NATURAL_ENEMIES,
)
from .ephemeris import norm360


VARGA_DESCRIPTIONS = {
    "D-1":  ("Rasi", "Physical body, general life, overall destiny"),
    "D-2":  ("Hora", "Wealth, financial prosperity, resources"),
    "D-3":  ("Drekkana", "Siblings, courage, initiative, vitality"),
    "D-4":  ("Chaturthamsa", "Fixed assets, home, fortune, happiness"),
    "D-7":  ("Saptamsa", "Children, grandchildren, creative legacy"),
    "D-9":  ("Navamsa", "Spouse, marriage, dharma, inner strength of planets"),
    "D-10": ("Dasamsa", "Career, profession, achievements, public status"),
    "D-12": ("Dwadasamsa", "Parents, ancestry, lineage"),
    "D-16": ("Shodasamsa", "Vehicles, luxuries, comforts, mental happiness"),
    "D-20": ("Vimsamsa", "Spiritual progress, upasana, religious devotion"),
    "D-24": ("Chaturvimsamsa", "Education, academic learning, knowledge"),
    "D-27": ("Saptavimsamsa", "Physical strength, stamina, inherent vulnerabilities"),
    "D-30": ("Trimsamsa", "Evils, misfortunes, character flaws, karmic challenges"),
    "D-40": ("Khavedamsa", "Auspicious/inauspicious effects, maternal lineage"),
    "D-45": ("Akshavedamsa", "General character, conduct, paternal lineage"),
    "D-60": ("Shashtiamsa", "Past-life karma (Poorva Punya), root cause of everything"),
}

SHODASHAVARGA_KEYS = [
    "D-1", "D-2", "D-3", "D-4", "D-7", "D-9", "D-10", "D-12",
    "D-16", "D-20", "D-24", "D-27", "D-30", "D-40", "D-45", "D-60"
]


def varga_sign(longitude: float, div: int) -> int:
    """
    Compute 0-indexed sign (0=Aries..11=Pisces) in divisional chart D-<div >
    following standard Parasari rules (BPHS Ch. 6).
    """
    lon = norm360(longitude)
    s = int(lon // 30.0)        # 0..11
    deg = lon - s * 30.0        # [0, 30)
    is_odd = (s % 2 == 0)       # Aries(0), Gemini(2), Leo(4)... are odd signs (1,3,5...)
    mod = s % 3                 # 0=Movable, 1=Fixed, 2=Dual

    if div == 1:
        return s
    elif div == 2:
        # Traditional Parasari Hora: Odd signs: 0-15 Leo(4), 15-30 Cancer(3); Even: 0-15 Cancer(3), 15-30 Leo(4)
        part = 0 if deg < 15.0 else 1
        if is_odd:
            return 4 if part == 0 else 3
        else:
            return 3 if part == 0 else 4
    elif div == 3:
        # Parasari Drekkana: 1st (0-10) same, 2nd (10-20) 5th, 3rd (20-30) 9th
        part = min(2, int(deg // 10.0))
        return (s + part * 4) % 12
    elif div == 4:
        # Chaturthamsa: 0-7.5 same, 7.5-15 4th, 15-22.5 7th, 22.5-30 10th
        part = min(3, int(deg // 7.5))
        return (s + part * 3) % 12
    elif div == 7:
        # Saptamsa: Odd signs start from same sign; Even signs start from 7th sign
        part = min(6, int(deg / (30.0 / 7.0)))
        start = s if is_odd else (s + 6) % 12
        return (start + part) % 12
    elif div == 9:
        # Navamsa: Movable->same, Fixed->9th, Dual->5th (equivalently continuous from Aries!)
        part = min(8, int(deg / (30.0 / 9.0)))
        return (s * 9 + part) % 12
    elif div == 10:
        # Dasamsa: Odd signs start from same; Even signs start from 9th
        part = min(9, int(deg // 3.0))
        start = s if is_odd else (s + 8) % 12
        return (start + part) % 12
    elif div == 12:
        # Dwadasamsa: Starts from same sign
        part = min(11, int(deg // 2.5))
        return (s + part) % 12
    elif div == 16:
        # Shodasamsa: Movable->Aries(0), Fixed->Leo(4), Dual->Sagittarius(8)
        part = min(15, int(deg / (30.0 / 16.0)))
        start = (0, 4, 8)[mod]
        return (start + part) % 12
    elif div == 20:
        # Vimsamsa: Movable->Aries(0), Fixed->Sagittarius(8), Dual->Leo(4)
        part = min(19, int(deg / 1.5))
        start = (0, 8, 4)[mod]
        return (start + part) % 12
    elif div == 24:
        # Chaturvimsamsa (Siddhamsa): Odd->Leo(4), Even->Cancer(3)
        part = min(23, int(deg / 1.25))
        start = 4 if is_odd else 3
        return (start + part) % 12
    elif div == 27:
        # Saptavimsamsa (Bhamsa): Fire->Aries(0), Earth->Cancer(3), Air->Libra(6), Water->Capricorn(9)
        part = min(26, int(deg / (30.0 / 27.0)))
        start = (s % 4) * 3
        return (start + part) % 12
    elif div == 30:
        # Parasari Trimsamsa (BPHS Ch. 6 v.27-28):
        # Odd: 0-5 Aries(0), 5-10 Aquarius(10), 10-18 Sagittarius(8), 18-25 Gemini(2), 25-30 Libra(6)
        # Even: 0-5 Taurus(1), 5-12 Virgo(5), 12-20 Pisces(11), 20-25 Capricorn(9), 25-30 Scorpio(7)
        if is_odd:
            if deg < 5.0:   return 0
            if deg < 10.0:  return 10
            if deg < 18.0:  return 8
            if deg < 25.0:  return 2
            return 6
        else:
            if deg < 5.0:   return 1
            if deg < 12.0:  return 5
            if deg < 20.0:  return 11
            if deg < 25.0:  return 9
            return 7
    elif div == 40:
        # Khavedamsa: Odd->Aries(0), Even->Libra(6)
        part = min(39, int(deg / 0.75))
        start = 0 if is_odd else 6
        return (start + part) % 12
    elif div == 45:
        # Akshavedamsa: Movable->Aries(0), Fixed->Leo(4), Dual->Sagittarius(8)
        part = min(44, int(deg / (30.0 / 45.0)))
        start = (0, 4, 8)[mod]
        return (start + part) % 12
    elif div == 60:
        # Shashtiamsa: Count from same sign
        part = min(59, int(deg / 0.5))
        return (s + part) % 12
    else:
        raise ValueError(f"Unsupported divisional chart D-{div}")


def shashtiamsa_info(longitude: float) -> dict:
    """Return D-60 deity name and benefic/malefic nature (BPHS Ch. 6 v.34-41)."""
    lon = norm360(longitude)
    s = int(lon // 30.0)
    deg = lon - s * 30.0
    part = min(59, int(deg / 0.5))
    # Even signs reverse the list per BPHS Ch. 6
    idx = part if (s % 2 == 0) else (59 - part)
    name, is_ben = SHASHTIAMSA_DEITIES[idx]
    return {"part": part + 1, "deity": name, "nature": "Benefic" if is_ben else "Malefic"}


def compute_all_vargas(asc_lon: float, planets: dict) -> dict:
    """
    Compute all 16 Shodashavarga charts.
    Returns dict: {"D-1": {"name": ..., "purpose": ..., "asc_sign": ..., "planets": {p: sign_idx}, "houses": {p: house_1_12}}, ...}
    """
    divs = [1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60]
    charts = {}
    for d in divs:
        key = f"D-{d}"
        asc_s = varga_sign(asc_lon, d)
        p_signs = {}
        p_houses = {}
        for pname, pdata in planets.items():
            ps = varga_sign(pdata["longitude"], d)
            p_signs[pname] = ps
            p_houses[pname] = ((ps - asc_s) % 12) + 1
        charts[key] = {
            "division": d,
            "name": VARGA_DESCRIPTIONS[key][0],
            "purpose": VARGA_DESCRIPTIONS[key][1],
            "asc_sign": asc_s,
            "asc_sign_name": SIGNS[asc_s],
            "planets": p_signs,
            "houses": p_houses,
        }
    return charts


# Vimsopaka Bala weights (BPHS Ch. 7 v.11-16)
_VIMSOPAKA_WEIGHTS = {
    "shadvarga":      {"D-1": 6.0, "D-2": 2.0, "D-3": 4.0, "D-9": 5.0, "D-12": 2.0, "D-30": 1.0},
    "saptavarga":     {"D-1": 5.0, "D-2": 2.0, "D-3": 3.0, "D-7": 2.5, "D-9": 4.5, "D-12": 2.0, "D-30": 1.0},
    "dasavarga":      {"D-1": 3.0, "D-2": 1.5, "D-3": 1.5, "D-7": 1.5, "D-9": 1.5, "D-10": 1.5, "D-12": 1.5, "D-16": 1.5, "D-30": 1.5, "D-60": 5.0},
    "shodasavarga":   {"D-1": 3.5, "D-2": 1.0, "D-3": 1.0, "D-4": 0.5, "D-7": 0.5, "D-9": 3.0, "D-10": 0.5, "D-12": 0.5, "D-16": 2.0, "D-20": 0.5, "D-24": 0.5, "D-27": 0.5, "D-30": 1.0, "D-40": 0.5, "D-45": 0.5, "D-60": 4.0},
}


def _dignity_factor_vimsopaka(planet: str, sign_idx: int, planets: dict = None) -> float:
    """
    Fractional dignity weight out of 20 (BPHS Ch. 7 v.17-18):
      Own=20 (strict BPHS Ch. 7 v.24-25), Adhimitra=18, Mitra=15, Sama=10, Satru=7, Adhisatru=5.
    """
    # Per BPHS Vol. 1 Ch. 7 v.24-25: 20/20 applies strictly to own-sign Vargas;
    # all other signs (including exaltation) use the 5-fold compound relationship with the sign lord.
    if sign_idx in PLANET_OWN_SIGNS.get(planet, []):
        return 20.0 / 20.0
    lord = SIGN_LORDS[sign_idx]
    if lord == planet:
        return 20.0 / 20.0

    if lord in NATURAL_FRIENDS.get(planet, set()):
        nat = 1
    elif lord in NATURAL_ENEMIES.get(planet, set()):
        nat = -1
    else:
        nat = 0

    if planets and planet in planets and lord in planets:
        # Tatkalika (temporary) relationship from Rasi chart (2,3,4,10,11,12 = Friend)
        rel_h = ((planets[lord]["sign_index"] - planets[planet]["sign_index"]) % 12) + 1
        temp = 1 if rel_h in (2, 3, 4, 10, 11, 12) else -1
        comp = nat + temp
        if comp == 2:   return 18.0 / 20.0  # Adhimitra (Great Friend)
        if comp == 1:   return 15.0 / 20.0  # Mitra (Friend)
        if comp == 0:   return 10.0 / 20.0  # Sama (Neutral)
        if comp == -1:  return 7.0 / 20.0   # Satru (Enemy)
        return 5.0 / 20.0                   # Adhisatru (Great Enemy)

    if nat == 1:   return 15.0 / 20.0
    if nat == -1:  return 7.0 / 20.0
    return 10.0 / 20.0


def compute_vimsopaka_bala(vargas: dict, planets: dict = None) -> dict:
    """Compute Shadvarga, Saptavarga, Dasavarga, and Shodasavarga Vimsopaka Bala (out of 20) for all 9 planets."""
    out = {}
    for p in list(vargas["D-1"]["planets"].keys()):
        p_scores = {}
        for scheme, weights in _VIMSOPAKA_WEIGHTS.items():
            total = 0.0
            for vkey, w in weights.items():
                s_idx = vargas[vkey]["planets"][p]
                total += w * _dignity_factor_vimsopaka(p, s_idx, planets=planets)
            p_scores[scheme] = round(total, 2)
        # Vargottama check (D-1 sign == D-9 sign)
        p_scores["vargottama"] = (vargas["D-1"]["planets"][p] == vargas["D-9"]["planets"][p])
        out[p] = p_scores
    return out
