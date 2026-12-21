"""
Planetary Dignities, Compound Relationships (Panchadha Sambandha), Combustion,
Graha & Rasi Drishti (Aspects), Argala, Shadbala (Six-Fold Strength), and Avasthas.
Based on BPHS Ch. 3, 26, 27, 45, Phaladeepika Ch. 2-4, and P.V.R. Narasimha Rao Ch. 10-15.
"""

import math
from .constants import (
    SIGNS, SIGN_LORDS, SIGN_MODALITIES, PLANETS_7, PLANETS_9,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_MOOLATRIKONA,
    PLANET_OWN_SIGNS, NATURAL_FRIENDS, NATURAL_ENEMIES,
    COMBUSTION_ORBS, NAISARGIKA_BALA, DIGBALA_HOUSES,
)
from .ephemeris import norm360, norm180


def temporary_relationship(p1_sign: int, p2_sign: int) -> str:
    """Tatkalika (temporary) relationship: 2, 3, 4, 10, 11, 12 from p1 are Friends; else Enemies."""
    diff = (p2_sign - p1_sign) % 12  # 0..11 -> house 1..12
    house = diff + 1
    return "Friend" if house in (2, 3, 4, 10, 11, 12) else "Enemy"


def compound_relationship(p1: str, p2: str, planets: dict) -> str:
    """Panchadha Sambandha (5-fold compound relationship: BPHS Ch. 3 v.56-58)."""
    if p1 == p2:
        return "Self"
    if p2 in NATURAL_FRIENDS.get(p1, set()):
        nat = 1
    elif p2 in NATURAL_ENEMIES.get(p1, set()):
        nat = -1
    else:
        nat = 0
    temp = 1 if temporary_relationship(planets[p1]["sign_index"], planets[p2]["sign_index"]) == "Friend" else -1
    s = nat + temp
    if s == 2:   return "Great Friend (Adhimitra)"
    if s == 1:   return "Friend (Mitra)"
    if s == 0:   return "Neutral (Sama)"
    if s == -1:  return "Enemy (Satru)"
    return "Great Enemy (Adhisatru)"


def planet_dignity(planet: str, planets: dict) -> str:
    """
    Determine exact dignity of a planet in Rasi chart per BPHS Ch. 3 v.51-54.
    Handles overlapping exaltation/moolatrikona/own-sign ranges for Moon (Taurus)
    and Mercury (Virgo).
    """
    s = planets[planet]["sign_index"]
    deg = planets[planet]["degree_in_sign"]

    # Moon in Taurus: 0-3 deg Exalted, 3-30 deg Moolatrikona
    if planet == "Moon" and s == 1:
        return "Exalted (Uchcha)" if deg <= 3.0 else "Moolatrikona"
    # Mercury in Virgo: 0-15 deg Exalted, 15-20 deg Moolatrikona, 20-30 deg Own Sign
    if planet == "Mercury" and s == 5:
        if deg < 15.0:
            return "Exalted (Uchcha)"
        if deg < 20.0:
            return "Moolatrikona"
        return "Own Sign (Swakshetra)"

    if PLANET_EXALTATION.get(planet, (-1, 0))[0] == s:
        return "Exalted (Uchcha)"
    if PLANET_DEBILITATION.get(planet, (-1, 0))[0] == s:
        return "Debilitated (Neecha)"
    mt = PLANET_MOOLATRIKONA.get(planet)
    if mt and mt[0] == s and mt[1] <= deg < mt[2]:
        return "Moolatrikona"
    if s in PLANET_OWN_SIGNS.get(planet, []):
        return "Own Sign (Swakshetra)"
    lord = SIGN_LORDS[s]
    rel = compound_relationship(planet, lord, planets)
    return rel


def check_combustion(planet: str, planets: dict) -> dict:
    """Check Astangata (combustion) relative to Sun."""
    if planet not in COMBUSTION_ORBS:
        return {"combust": False, "distance_from_sun": None}
    diff = abs(norm180(planets[planet]["longitude"] - planets["Sun"]["longitude"]))
    orb_dir, orb_ret = COMBUSTION_ORBS[planet]
    orb = orb_ret if planets[planet]["retrograde"] else orb_dir
    return {"combust": diff <= orb, "distance_from_sun": round(diff, 2), "orb": orb}


# ---------------------------------------------------------------------------
# Graha Drishti (Planetary Aspects) & Rasi Drishti (Jaimini Sign Aspects)
# ---------------------------------------------------------------------------

def graha_drishti_houses(planet: str, from_house: int) -> list:
    """Return 1-indexed houses receiving FULL Graha Drishti from planet in from_house (BPHS Ch. 26)."""
    offsets = [7]
    if planet == "Mars":
        offsets = [4, 7, 8]
    elif planet in ("Jupiter", "Rahu", "Ketu"):
        offsets = [5, 7, 9]
    elif planet == "Saturn":
        offsets = [3, 7, 10]
    return [((from_house - 1 + off - 1) % 12) + 1 for off in offsets]


def rasi_drishti_signs(sign_idx: int) -> list:
    """Jaimini Rasi Drishti (BPHS Ch. 8): Movable->Fixed (except adj), Fixed->Movable (except adj), Dual->other Duals."""
    mod = sign_idx % 3  # 0=Movable, 1=Fixed, 2=Dual
    targets = []
    for t in range(12):
        if t == sign_idx:
            continue
        if mod == 0 and (t % 3 == 1) and ((t - sign_idx) % 12 != 1):
            targets.append(t)
        elif mod == 1 and (t % 3 == 0) and ((sign_idx - t) % 12 != 1):
            targets.append(t)
        elif mod == 2 and (t % 3 == 2):
            targets.append(t)
    return targets


def compute_aspects_summary(asc_sign: int, planets: dict) -> dict:
    """Build complete aspect table (which houses & planets each planet aspects)."""
    out = {}
    p_houses = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    for p in PLANETS_9:
        h = p_houses[p]
        asp_houses = graha_drishti_houses(p, h)
        asp_planets = [q for q in PLANETS_9 if q != p and p_houses[q] in asp_houses]
        out[p] = {
            "house": h,
            "aspects_houses": asp_houses,
            "aspects_planets": asp_planets,
        }
    return out


def compute_argala(target_sign: int, planets: dict) -> dict:
    """
    Compute Argala (interventions: 2nd, 4th, 11th, 5th) & Virodhargala (12th, 10th, 3rd, 9th)
    on a given 0-indexed sign (BPHS Ch. 31 / PVR Narasimha Rao Ch. 10).
    """
    pairs = [
        ("Dhana Argala (2nd/12th)", 2, 12),
        ("Sukha Argala (4th/10th)", 4, 10),
        ("Labha Argala (11th/3rd)", 11, 3),
        ("Putra Argala (5th/9th)",  5, 9),
    ]
    res = {}
    for label, a_off, v_off in pairs:
        a_sign = (target_sign + a_off - 1) % 12
        v_sign = (target_sign + v_off - 1) % 12
        a_planets = [p for p in PLANETS_9 if planets[p]["sign_index"] == a_sign]
        v_planets = [p for p in PLANETS_9 if planets[p]["sign_index"] == v_sign]
        net = len(a_planets) - len(v_planets)
        status = "Unobstructed" if (a_planets and net > 0) else ("Balanced" if (a_planets and net == 0) else ("Obstructed" if a_planets else "None"))
        res[label] = {"argala": a_planets, "virodha": v_planets, "status": status}
    return res


# ---------------------------------------------------------------------------
# Shadbala (Six-Fold Planetary Strength in Virupas & Rupas, BPHS Ch. 27)
# ---------------------------------------------------------------------------

def _shadbala_min_required() -> dict:
    """Minimum required Shadbala in Rupas (1 Rupa = 60 Virupas) per BPHS Ch. 27."""
    return {
        "Sun": 6.5, "Moon": 6.0, "Mars": 5.0, "Mercury": 7.0,
        "Jupiter": 6.5, "Venus": 5.5, "Saturn": 5.0
    }


def compute_shadbala(
    asc_lon: float,
    mc_lon: float,
    planets: dict,
    vargas: dict,
    panchanga: dict,
) -> dict:
    """
    Compute full 6-component Shadbala (in Virupas and Rupas) for the 7 physical planets:
      1. Sthana Bala (Uchcha + Saptavargaja + Ojhayugma + Kendradi + Drekkana)
      2. Dig Bala (Directional strength)
      3. Kala Bala (Nathonnatha + Paksha + Tribhaga + Vara/Hora)
      4. Chesta Bala (Motional strength)
      5. Naisargika Bala (Natural strength)
      6. Drig Bala (Aspectual strength)
    """
    asc_sign = int(asc_lon // 30.0)
    is_day = panchanga["is_day_birth"]
    moon_sun_diff = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    paksha_deg = moon_sun_diff if moon_sun_diff <= 180.0 else (360.0 - moon_sun_diff)

    # Natural benefics vs malefics (Waxing Moon is benefic)
    moon_is_benefic = moon_sun_diff < 180.0
    benefics = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if moon_is_benefic else set())

    min_req = _shadbala_min_required()
    results = {}

    for p in PLANETS_7:
        lon = planets[p]["longitude"]
        s = planets[p]["sign_index"]
        deg = planets[p]["degree_in_sign"]
        house = ((s - asc_sign) % 12) + 1

        # --- 1. STHANA BALA ---
        # 1a. Uchcha Bala: (distance from deep debilitation point) / 3  [0..60]
        deb_s, deb_d = PLANET_DEBILITATION[p]
        deb_lon = deb_s * 30.0 + deb_d
        dist_deb = abs(norm180(lon - deb_lon))
        uchcha_bala = dist_deb / 3.0

        # 1b. Saptavargaja Bala across D-1, D-2, D-3, D-7, D-9, D-12, D-30
        sapta_bala = 0.0
        for vk in ("D-1", "D-2", "D-3", "D-7", "D-9", "D-12", "D-30"):
            vs = vargas[vk]["planets"][p]
            mt = PLANET_MOOLATRIKONA[p]
            if vk == "D-1" and vs == mt[0] and mt[1] <= deg < mt[2]:
                sapta_bala += 45.0
            elif vs in PLANET_OWN_SIGNS[p]:
                sapta_bala += 30.0
            else:
                rel = compound_relationship(p, SIGN_LORDS[vs], planets)
                if "Great Friend" in rel:   sapta_bala += 22.5
                elif "Friend" in rel:       sapta_bala += 15.0
                elif "Neutral" in rel:      sapta_bala += 7.5
                elif "Great Enemy" in rel:  sapta_bala += 1.875
                else:                       sapta_bala += 3.75

        # 1c. Ojhayugmarasyamsa Bala (15 each for Rasi & Navamsa matching odd/even)
        ojha_bala = 0.0
        wants_even = p in ("Moon", "Venus")
        for vs in (vargas["D-1"]["planets"][p], vargas["D-9"]["planets"][p]):
            is_even_sign = (vs % 2 == 1)
            if is_even_sign == wants_even:
                ojha_bala += 15.0

        # 1d. Kendradi Bala (Kendra=60, Panapara=30, Apoklima=15)
        if house in (1, 4, 7, 10):   kendradi_bala = 60.0
        elif house in (2, 5, 8, 11): kendradi_bala = 30.0
        else:                        kendradi_bala = 15.0

        # 1e. Drekkana Bala (Male: 1st decanate=15, Neuter: 2nd=15, Female: 3rd=15)
        dec = min(2, int(deg // 10.0))
        drek_bala = 0.0
        if p in ("Sun", "Mars", "Jupiter") and dec == 0:    drek_bala = 15.0
        elif p in ("Mercury", "Saturn") and dec == 1:       drek_bala = 15.0
        elif p in ("Moon", "Venus") and dec == 2:           drek_bala = 15.0

        sthana_bala = uchcha_bala + sapta_bala + ojha_bala + kendradi_bala + drek_bala

        # --- 2. DIG BALA (Directional Strength, 0..60) ---
        # Zero-strength house is opposite to peak Digbala house
        peak_h = DIGBALA_HOUSES[p]
        zero_h = ((peak_h + 5) % 12) + 1
        zero_cusp = norm360(asc_lon + (zero_h - 1) * 30.0)
        dig_arc = abs(norm180(lon - zero_cusp))
        dig_bala = dig_arc / 3.0

        # --- 3. KALA BALA (Temporal Strength) ---
        # Nathonnatha (Day planets: Sun, Jup, Ven; Night: Moon, Mars, Sat; Mercury always 60)
        if p == "Mercury":
            nath_bala = 60.0
        elif p in ("Sun", "Jupiter", "Venus"):
            nath_bala = 45.0 if is_day else 15.0
        else:
            nath_bala = 15.0 if is_day else 45.0

        # Paksha Bala (BPHS Ch. 27 v.14: Moon ALWAYS gets 2 * paksha_deg / 3, continuous at Purnima!)
        if p == "Moon":
            paksha_bala = 2.0 * (paksha_deg / 3.0)
        elif p in ("Jupiter", "Venus", "Mercury"):
            paksha_bala = paksha_deg / 3.0
        else:
            paksha_bala = (180.0 - paksha_deg) / 3.0

        # Vara & Hora Bala
        vara_bala = 45.0 if panchanga["vara"]["lord"] == p else 0.0
        hora_bala = 60.0 if panchanga["hora"]["lord"] == p else 0.0
        kala_bala = nath_bala + paksha_bala + vara_bala + hora_bala

        # --- 4. CHESTA BALA (Motional Strength, 0..60) ---
        if p == "Sun":
            # Ayana bala proxy: strong in Uttarayana (Capricorn..Gemini)
            sun_trop = planets["Sun"]["tropical_longitude"]
            chesta_bala = 30.0 + 30.0 * math.sin(sun_trop * math.pi / 180.0)
        elif p == "Moon":
            chesta_bala = paksha_deg / 3.0
        else:
            if planets[p]["retrograde"]:
                chesta_bala = 60.0
            else:
                # Speed-based approximation: slow/stationary ~45, average ~30, fast ~15
                spd = abs(planets[p]["speed"])
                avg_spd = {"Mars": 0.52, "Mercury": 1.38, "Jupiter": 0.083, "Venus": 1.2, "Saturn": 0.033}[p]
                ratio = spd / avg_spd
                chesta_bala = max(10.0, min(55.0, 45.0 - 15.0 * ratio))

        # --- 5. NAISARGIKA BALA ---
        naisargika_bala = NAISARGIKA_BALA[p]

        # --- 6. DRIG BALA (Aspectual Strength) ---
        drig_bala = 0.0
        for other in PLANETS_7:
            if other == p:
                continue
            angle = norm360(lon - planets[other]["longitude"])
            # Parasari aspect strength function (BPHS Ch. 26)
            asp_val = 0.0
            if 30 <= angle < 60:
                asp_val = (angle - 30) / 2.0
            elif 60 <= angle < 90:
                asp_val = (angle - 60) + 15.0
            elif 90 <= angle < 120:
                asp_val = 45.0 - (angle - 90) / 2.0
            elif 120 <= angle < 150:
                asp_val = 30.0 - (angle - 120)
            elif 150 <= angle < 180:
                asp_val = (angle - 150) * 2.0
            elif 180 <= angle < 300:
                asp_val = (300 - angle) / 2.0
            # Special full aspects
            if other == "Saturn" and (60 <= angle <= 90 or 270 <= angle <= 300):
                asp_val = max(asp_val, 60.0)
            elif other == "Mars" and (90 <= angle <= 120 or 210 <= angle <= 240):
                asp_val = max(asp_val, 60.0)
            elif other == "Jupiter" and (120 <= angle <= 150 or 240 <= angle <= 270):
                asp_val = max(asp_val, 60.0)

            sign_mul = 0.25 if other in benefics else -0.25
            drig_bala += sign_mul * asp_val

        total_virupas = sthana_bala + dig_bala + kala_bala + chesta_bala + naisargika_bala + drig_bala
        total_rupas = total_virupas / 60.0
        req = min_req[p]

        results[p] = {
            "sthana_bala": round(sthana_bala, 2),
            "dig_bala": round(dig_bala, 2),
            "kala_bala": round(kala_bala, 2),
            "chesta_bala": round(chesta_bala, 2),
            "naisargika_bala": round(naisargika_bala, 2),
            "drig_bala": round(drig_bala, 2),
            "total_virupas": round(total_virupas, 2),
            "total_rupas": round(total_rupas, 2),
            "required_rupas": req,
            "strength_ratio": round(total_rupas / req, 2),
            "is_strong": total_rupas >= req,
        }
    return results


# ---------------------------------------------------------------------------
# Planetary Avasthas (States: Baladi, Jagradadi, Deeptadi - BPHS Ch. 45)
# ---------------------------------------------------------------------------

def compute_avasthas(planets: dict) -> dict:
    """Compute Baladi (age), Jagradadi (alertness), and Deeptadi (mood) Avasthas for all 9 planets."""
    baladi_odd = ["Bala (Infant)", "Kumara (Youth)", "Yuva (Adult)", "Vriddha (Old)", "Mrita (Dead)"]
    baladi_even = list(reversed(baladi_odd))
    out = {}
    for p in PLANETS_9:
        s = planets[p]["sign_index"]
        deg = planets[p]["degree_in_sign"]
        is_odd = (s % 2 == 0)
        seg = min(4, int(deg // 6.0))
        baladi = baladi_odd[seg] if is_odd else baladi_even[seg]

        dig = planet_dignity(p, planets)
        comb = check_combustion(p, planets)["combust"]
        if "Exalted" in dig or "Own" in dig or "Moolatrikona" in dig:
            jagradadi = "Jagrat (Awake - Full Results)"
        elif "Friend" in dig or "Neutral" in dig:
            jagradadi = "Swapna (Dreaming - Medium Results)"
        else:
            jagradadi = "Sushupti (Asleep - Minimal Results)"

        if comb:                                    deeptadi = "Vikala (Combust/Distressed)"
        elif "Exalted" in dig:                      deeptadi = "Deepta (Radiant)"
        elif "Own" in dig or "Moolatrikona" in dig: deeptadi = "Swastha (Content)"
        elif "Great Friend" in dig:                 deeptadi = "Mudita (Delighted)"
        elif "Friend" in dig:                       deeptadi = "Shanta (Peaceful)"
        elif "Neutral" in dig:                      deeptadi = "Deena (Sad/Average)"
        elif "Debilitated" in dig:                  deeptadi = "Khala (Weak/Afflicted)"
        else:                                       deeptadi = "Duhkhita (Troubled)"

        out[p] = {
            "dignity": dig,
            "baladi": baladi,
            "jagradadi": jagradadi,
            "deeptadi": deeptadi,
            "combust": comb,
        }
    return out
