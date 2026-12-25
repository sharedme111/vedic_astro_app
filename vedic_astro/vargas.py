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
    "D-5":  ("Panchamsa", "Fame, authority, power, spiritual merit (PVR Ch. 6)"),
    "D-6":  ("Shashthamsa", "Health troubles, litigation, obstacles (PVR Ch. 6)"),
    "D-7":  ("Saptamsa", "Children, grandchildren, creative legacy"),
    "D-8":  ("Ashtamsa", "Sudden/unexpected troubles, longevity, litigation (PVR Ch. 6)"),
    "D-9":  ("Navamsa", "Spouse, marriage, dharma, inner strength of planets"),
    "D-10": ("Dasamsa", "Career, profession, achievements, public status"),
    "D-11": ("Rudramsa", "Death, destruction, gains & sudden shifts (PVR Ch. 6)"),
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
EXTENDED_VARGA_KEYS = [
    "D-1", "D-2", "D-3", "D-4", "D-5", "D-6", "D-7", "D-8", "D-9", "D-10",
    "D-11", "D-12", "D-16", "D-20", "D-24", "D-27", "D-30", "D-40", "D-45", "D-60"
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
    elif div == 5:
        # Panchamsa (PVR Ch. 6.2.5): Odd -> Ar(0), Aq(10), Sg(8), Ge(2), Li(6); Even -> Ta(1), Vi(5), Pi(11), Cp(9), Sc(7)
        part = min(4, int(deg // 6.0))
        return (0, 10, 8, 2, 6)[part] if is_odd else (1, 5, 11, 9, 7)[part]
    elif div == 6:
        # Shashthamsa (PVR Ch. 6.2.6): Odd from Ar(0), Even from Li(6)
        part = min(5, int(deg // 5.0))
        return ((0 if is_odd else 6) + part) % 12
    elif div == 8:
        # Ashtamsa (PVR Ch. 6.2.8): Movable -> Ar(0), Fixed -> Sg(8), Dual -> Le(4)
        part = min(7, int(deg // 3.75))
        start = 0 if mod == 0 else (8 if mod == 1 else 4)
        return (start + part) % 12
    elif div == 11:
        # Rudramsa (PVR Ch. 6.2.11): count Ar->s zodiacally, same anti-zodiacally from Ar -> (-s) % 12
        part = min(10, int(deg / (30.0 / 11.0)))
        return ((-s) % 12 + part) % 12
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
        p_scores["shodasavarga_grade"] = vimsopaka_grade(p_scores["shodasavarga"])
        p_scores["shadvarga_grade"] = vimsopaka_grade(p_scores["shadvarga"])
        out[p] = p_scores
    return out

# Presiding Deities of Divisional Charts (BPHS Vol. 1 Ch. 6 v.6-32, pp. 68-82)
_D3_DEITIES = ("Narada", "Agastya", "Durvasa")
_D4_DEITIES = ("Sanaka", "Sananda", "Kumara", "Sanatana")
_D7_DEITIES = ("Kshaara", "Ksheera", "Dadhi", "Ghritha", "Ikshu Rasa", "Madhya", "Suddha Jala")
_D9_GANAS = ("Deva", "Manushya", "Rakshasa")
_D10_DEITIES = ("Indra", "Agni", "Yama", "Rakshasa", "Varuna", "Vayu", "Kubera", "Isana", "Brahma", "Ananta")
_D12_DEITIES = ("Ganesa", "Aswini Kumara", "Yama", "Sarpa")
_D16_DEITIES = ("Brahma", "Vishnu", "Siva", "Sun")
_D20_DEITIES_ODD = (
    "Kaali", "Gauri", "Jaya", "Lakshmi", "Vijaya", "Vimala", "Sati", "Tara", "Jvala-Mukhi", "Sveta",
    "Lalita", "Bagala-mukhi", "Pratyangira", "Sachi", "Raudri", "Bhavani", "Varada", "Jaya", "Tripura", "Sumukhi",
)
_D20_DEITIES_EVEN = (
    "Daya", "Megha", "Chinnasi", "Pisachini", "Dhoomavati", "Matangi", "Bala", "Bhadra", "Aruna", "Anala",
    "Pingala", "Chuchchuka", "Ghora", "Vaarahi", "Vaishnavi", "Sita", "Bhuvanesvari", "Bhairavi", "Mangala", "Aparajita",
)
_D24_DEITIES = (
    "Skanda", "Parsudhara", "Anala", "Viswakarma", "Bhaga", "Mitra",
    "Maya", "Antaka", "Vrishadhwaja", "Govinda", "Madana", "Bhima",
)
_D30_DEITIES = ("Agni", "Vayu", "Indra", "Kubera", "Varuna")
_D40_DEITIES = (
    "Vishnu", "Chandra", "Marichi", "Tvashta", "Dhata", "Siva",
    "Ravi", "Yama", "Yaksha", "Gandharva", "Kala", "Varuna",
)


def varga_deity(longitude: float, div: int) -> str:
    """Return the classical presiding deity of a divisional placement (BPHS Vol. 1 Ch. 6 v.6-41)."""
    lon = norm360(longitude)
    s = int(lon // 30.0)
    d = lon % 30.0
    is_odd = (s % 2 == 0)
    mod = s % 3
    if div == 2:
        if is_odd:
            return "Devas (Sun Hora)" if d < 15.0 else "Pitris (Moon Hora)"
        return "Pitris (Moon Hora)" if d < 15.0 else "Devas (Sun Hora)"
    if div == 3:
        return _D3_DEITIES[min(2, int(d // 10.0))]
    if div == 4:
        return _D4_DEITIES[min(3, int(d // 7.5))]
    if div == 7:
        p = min(6, int(d / (30.0 / 7.0)))
        return _D7_DEITIES[p] if is_odd else _D7_DEITIES[6 - p]
    if div == 9:
        p = min(8, int(d / (30.0 / 9.0)))
        if mod == 0:
            return _D9_GANAS[p % 3]
        if mod == 1:
            return _D9_GANAS[(p + 1) % 3]
        return ("Rakshasa", "Manushya", "Deva")[p % 3]
    if div == 10:
        p = min(9, int(d // 3.0))
        return _D10_DEITIES[p] if is_odd else _D10_DEITIES[9 - p]
    if div == 12:
        return _D12_DEITIES[min(11, int(d // 2.5)) % 4]
    if div == 16:
        p = min(15, int(d / (30.0 / 16.0)))
        return _D16_DEITIES[p % 4] if is_odd else _D16_DEITIES[3 - (p % 4)]
    if div == 20:
        p = min(19, int(d // 1.5))
        return _D20_DEITIES_ODD[p] if is_odd else _D20_DEITIES_EVEN[p]
    if div == 24:
        p = min(23, int(d // 1.25)) % 12
        return _D24_DEITIES[p] if is_odd else _D24_DEITIES[11 - p]
    if div == 27:
        p = min(26, int(d / (30.0 / 27.0)))
        return NAKSHATRA_DEITIES[p] if is_odd else NAKSHATRA_DEITIES[26 - p]
    if div == 30:
        if is_odd:
            idx = 0 if d < 5 else (1 if d < 10 else (2 if d < 18 else (3 if d < 25 else 4)))
            return _D30_DEITIES[idx]
        idx = 4 if d < 5 else (3 if d < 12 else (2 if d < 20 else (1 if d < 25 else 0)))
        return _D30_DEITIES[idx]
    if div == 40:
        p = min(39, int(d // 0.75))
        return _D40_DEITIES[p % 12]
    if div == 45:
        p = min(44, int(d / (30.0 / 45.0))) % 3
        if mod == 0:
            return ("Brahma", "Siva", "Vishnu")[p]
        if mod == 1:
            return ("Siva", "Vishnu", "Brahma")[p]
        return ("Vishnu", "Brahma", "Siva")[p]
    if div == 60:
        return shashtiamsa_info(lon)["deity"]
    return SIGN_LORDS[s]


def vimsopaka_grade(score: float) -> dict:
    """8 Classical Vimsopaka Strength Grades (BPHS Vol. 1 Ch. 7 v.30-32 & Notes p. 101)."""
    s = float(score)
    if s >= 17.5: return {"grade": "Atipoorna", "effect_pct": "87.5-100%", "tier": "Wholly Favorable"}
    if s >= 15.0: return {"grade": "Poorna",    "effect_pct": "75.0-87.5%", "tier": "Wholly Favorable"}
    if s >= 12.5: return {"grade": "Atimadhya", "effect_pct": "62.5-75.0%", "tier": "Mediocre"}
    if s >= 10.0: return {"grade": "Madhya",    "effect_pct": "50.0-62.5%", "tier": "Mediocre"}
    if s >= 7.5:  return {"grade": "Swalpa",    "effect_pct": "37.5-50.0%", "tier": "Some Good"}
    if s >= 5.0:  return {"grade": "Atiswalpa", "effect_pct": "25.0-37.5%", "tier": "Some Good"}
    if s >= 2.5:  return {"grade": "Heena",     "effect_pct": "12.5-25.0%", "tier": "Inauspicious / Weak"}
    return {"grade": "Atiheena", "effect_pct": "0-12.5%", "tier": "Inauspicious / Weak"}


def compute_hora_strength_bphs7(planets: dict) -> dict:
    """Hora Positional Strength & Segment Yield (BPHS Vol. 1 Ch. 7 v.13-16, pp. 94-95)."""
    out = {}
    for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
        lon = norm360(planets[p]["longitude"])
        s = int(lon // 30.0)
        d = lon % 30.0
        is_odd = (s % 2 == 0)
        in_sun_hora = (d < 15.0) if is_odd else (d >= 15.0)
        hora_lord = "Sun" if in_sun_hora else "Moon"
        pos_in_hora = d % 15.0
        seg = "Full (1st third)" if pos_in_hora < 5.0 else ("Medium (2nd third)" if pos_in_hora < 10.0 else "Nil (3rd third)")
        if p == "Mercury":
            fav, peak = True, True
        elif p in ("Sun", "Mars", "Jupiter"):
            fav, peak = in_sun_hora, (in_sun_hora and is_odd)
        else:
            fav, peak = (not in_sun_hora), ((not in_sun_hora) and (not is_odd))
        out[p] = {"hora_lord": hora_lord, "favorable_hora": fav, "peak_hora": peak, "segment_effect": seg}
    return out


def compute_bhava_d60_d16_check(asc_sign: int, planets: dict, vargas: dict) -> list:
    """BPHS Vol. 1 Ch. 7 v.6-7 (pp. 91-92): D-60 diminishing vs D-16 Kalamsa flourishing."""
    nat_benefics = {"Jupiter", "Venus", "Mercury", "Moon"}
    out = []
    for h in range(1, 13):
        s_idx = (asc_sign + h - 1) % 12
        lord = SIGN_LORDS[s_idx]
        d60 = shashtiamsa_info(planets[lord]["longitude"])
        d16_s = vargas["D-16"]["planets"][lord]
        d16_lord = SIGN_LORDS[d16_s]
        out.append({
            "house": h,
            "lord": lord,
            "d60_deity": d60["deity"],
            "d60_benefic": (d60["nature"] == "Benefic"),
            "diminishes_by_d60": (d60["nature"] != "Benefic"),
            "d16_sign": SIGNS[d16_s],
            "d16_lord": d16_lord,
            "flourishes_by_d16": (d16_lord in nat_benefics),
        })
    return out

def compute_extended_vargas_pvr6(asc_lon: float, planets: dict) -> dict:
    """Compute the 4 additional Jaimini/Tajaka divisional charts (D-5, D-6, D-8, D-11) per PVR Ch. 6.2."""
    out = {}
    for div in (5, 6, 8, 11):
        key = f"D-{div}"
        name, desc = VARGA_DESCRIPTIONS[key]
        out[key] = {
            "name": name,
            "description": desc,
            "asc_sign": varga_sign(asc_lon, div),
            "planets": {p: varga_sign(planets[p]["longitude"], div) for p in planets},
        }
    return out
