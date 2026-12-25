"""
Planetary Dignities, Compound Relationships (Panchadha Sambandha), Combustion,
Graha & Rasi Drishti (Aspects), Argala (incl. Ketu reversal & 3rd-house Vipareeta Argala),
Full 6-Fold Shadbala (BPHS Vol. 1 Ch. 26-27), Planetary War (Graha Yuddha),
and all 9 Deeptadi + Baladi + Jagradadi Avasthas (BPHS Vol. 1 Ch. 45).
"""

import datetime
import math
from .constants import (
    SIGNS, SIGN_LORDS, SIGN_MODALITIES, PLANETS_7, PLANETS_9,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_MOOLATRIKONA,
    PLANET_OWN_SIGNS, NATURAL_FRIENDS, NATURAL_ENEMIES,
    COMBUSTION_ORBS, NAISARGIKA_BALA, DIGBALA_HOUSES, WEEKDAY_LORDS,
)
from .ephemeris import norm360, norm180, mean_obliquity, planet_mean_sidereal_longitude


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

    if planet == "Moon" and s == 1:
        return "Exalted (Uchcha)" if deg <= 3.0 else "Moolatrikona"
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
    return compound_relationship(planet, lord, planets)


def dignity_effect_ratio(planet: str, planets: dict) -> dict:
    """
    Ratio of Benefic vs. Malefic Effects by Dignity (BPHS Vol. 1 Ch. 3 v.59-60, p. 42):
      - Exalted = 1.0 (100%), Moolatrikona = 0.75 (75%), Own Sign = 0.50 (50%),
        Friendly = 0.25 (25%), Equal/Neutral = 0.125 (12.5%),
        Debilitated / Combust / Enemy = 0.0 (0%).
      - Malefic effect ratio is the exact reverse (1.0 - benefic_ratio).
    """
    dig = planet_dignity(planet, planets)
    comb = check_combustion(planet, planets)["combust"]
    if comb or "Debilitated" in dig or "Enemy" in dig:
        ben = 0.0
        basis = "Combust / Debilitated / Enemy Sign (BPHS Ch. 3 v.60)"
    elif "Exalted" in dig:
        ben = 1.0
        basis = "Exalted (Full — BPHS Ch. 3 v.59)"
    elif "Moolatrikona" in dig:
        ben = 0.75
        basis = "Moolatrikona (3/4 — BPHS Ch. 3 v.59)"
    elif "Own Sign" in dig:
        ben = 0.50
        basis = "Own Sign (1/2 — BPHS Ch. 3 v.59)"
    elif "Friend" in dig:
        ben = 0.25
        basis = "Friendly Sign (1/4 — BPHS Ch. 3 v.59)"
    else:
        ben = 0.125
        basis = "Neutral/Equal Sign (1/8 — BPHS Ch. 3 v.60)"
    return {
        "benefic_ratio": ben,
        "malefic_ratio": round(1.0 - ben, 4),
        "benefic_pct": round(ben * 100.0, 1),
        "malefic_pct": round((1.0 - ben) * 100.0, 1),
        "basis": basis,
    }


def check_combustion(planet: str, planets: dict) -> dict:
    """Check Astangata (combustion) relative to Sun."""
    if planet not in COMBUSTION_ORBS:
        return {"combust": False, "distance_from_sun": None}
    diff = abs(norm180(planets[planet]["longitude"] - planets["Sun"]["longitude"]))
    orb_dir, orb_ret = COMBUSTION_ORBS[planet]
    orb = orb_ret if planets[planet]["retrograde"] else orb_dir
    return {"combust": diff <= orb, "distance_from_sun": round(diff, 2), "orb": orb}


# ---------------------------------------------------------------------------
# Graha Drishti (Planetary Aspects), Rasi Drishti & Argala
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
    mod = sign_idx % 3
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
    Compute Argala (2nd, 4th, 11th, 5th) & Virodhargala (12th, 10th, 3rd, 9th) on target_sign
    per BPHS Ch. 31 & P.V.R. Narasimha Rao Ch. 10 (p. 106):
      - If Ketu occupies target_sign, Argalas & Virodhargalas are counted anti-zodiacally.
      - Special 3rd-house Vipareeta Argala: if 3+ natural malefics occupy the 3rd sign,
        they cause Argala rather than Virodhargala.
    """
    ketu_in_target = (planets["Ketu"]["sign_index"] == target_sign)
    step = -1 if ketu_in_target else 1
    nat_malefics = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}

    pairs = [
        ("Dhana Argala (2nd/12th)", 2, 12),
        ("Sukha Argala (4th/10th)", 4, 10),
        ("Labha Argala (11th/3rd)", 11, 3),
        ("Putra Argala (5th/9th)",  5, 9),
    ]
    res = {"direction": "Anti-Zodiacal (Ketu in sign)" if ketu_in_target else "Zodiacal"}
    for label, a_off, v_off in pairs:
        a_sign = (target_sign + step * (a_off - 1)) % 12
        v_sign = (target_sign + step * (v_off - 1)) % 12
        a_planets = [p for p in PLANETS_9 if planets[p]["sign_index"] == a_sign]
        v_planets = [p for p in PLANETS_9 if planets[p]["sign_index"] == v_sign]

        # Special 3rd-house Vipareeta Argala (PVR p. 106)
        vipareeta_3rd = False
        if v_off == 3:
            mal_in_3rd = [p for p in v_planets if p in nat_malefics]
            if len(mal_in_3rd) >= 3:
                vipareeta_3rd = True

        if vipareeta_3rd:
            status = "Vipareeta Argala (3+ Malefics in 3rd)"
        else:
            net = len(a_planets) - len(v_planets)
            status = (
                "Unobstructed" if (a_planets and net > 0)
                else ("Balanced" if (a_planets and net == 0)
                      else ("Obstructed" if a_planets else "None"))
            )
        # BPHS Ch. 31 v.8: 1 planet = Limited, 2 = Medium, 3+ = Excellent
        n_arg = len(a_planets)
        arg_tier = "None" if n_arg == 0 else ("Limited (1 planet)" if n_arg == 1 else ("Medium (2 planets)" if n_arg == 2 else f"Excellent ({n_arg} planets)"))
        # BPHS Ch. 31 v.10: Quarter-sign obstruction (Q1<->Q4, Q2<->Q3)
        a_qs = {min(4, int(planets[p].get("degree_in_sign", 0.0) // 7.5) + 1) for p in a_planets}
        v_qs = {min(4, int(planets[p].get("degree_in_sign", 0.0) // 7.5) + 1) for p in v_planets}
        q_obstructed = bool(((1 in a_qs and 4 in v_qs) or (4 in a_qs and 1 in v_qs) or (2 in a_qs and 3 in v_qs) or (3 in a_qs and 2 in v_qs)))
        res[label] = {
            "argala_sign": SIGNS[a_sign],
            "virodha_sign": SIGNS[v_sign],
            "argala": a_planets,
            "virodha": v_planets,
            "status": status,
            "argala_strength_tier": arg_tier,
            "quarter_obstruction_bphs31_v10": q_obstructed,
        }
    return res


# ---------------------------------------------------------------------------
# Shadbala (Six-Fold Planetary Strength in Virupas & Rupas, BPHS Ch. 26-27)
# ---------------------------------------------------------------------------

def _shadbala_min_required() -> dict:
    """Minimum required Shadbala in Rupas (1 Rupa = 60 Virupas) per BPHS Ch. 27 v.32-33."""
    return {
        "Sun": 6.5, "Moon": 6.0, "Mars": 5.0, "Mercury": 7.0,
        "Jupiter": 6.5, "Venus": 5.5, "Saturn": 5.0,
    }


def _parasari_drishti_virupas(aspector: str, angle: float) -> float:
    """
    Exact classical Parasari / B.V. Raman piecewise planetary aspect strength (0..60 Virupas)
    per BPHS Vol. 1 Ch. 26 v.6-12 & Graha and Bhava Balas:
      - Base curve (all planets): 0..30=0, 30..60=d/2, 60..90=d+15, 90..120=45-d/2,
        120..150=30-d, 150..180=2*d, 180..300=(300-a)/2, 300..360=0.
      - Special aspect additions (capped at 60V):
          * Mars:    +15V in 4th (90..120 deg) and 8th (210..240 deg)
          * Jupiter: +30V in 5th (120..150 deg) and 9th (240..270 deg)
          * Saturn:  +45V in 3rd (60..90 deg) and 10th (270..300 deg)
    """
    a = norm360(angle)
    r = int(a // 30.0)
    deg = a % 30.0
    if r == 0 or r >= 10:
        base = 0.0
    elif r == 1:
        base = deg / 2.0
    elif r == 2:
        base = deg + 15.0
    elif r == 3:
        base = 45.0 - deg / 2.0
    elif r == 4:
        base = 30.0 - deg
    elif r == 5:
        base = 2.0 * deg
    else:
        base = (300.0 - a) / 2.0

    if aspector == "Mars" and (90.0 <= a < 120.0 or 210.0 <= a < 240.0):
        return min(60.0, base + 15.0)
    if aspector == "Jupiter" and (120.0 <= a < 150.0 or 240.0 <= a < 270.0):
        return min(60.0, base + 30.0)
    if aspector == "Saturn" and (60.0 <= a < 90.0 or 270.0 <= a < 300.0):
        return min(60.0, base + 45.0)
    return base


def _abda_masa_lords(jd_ut: float, vedic_date: datetime.date = None) -> tuple:
    """
    Compute Abda (Varsha, 15V) and Masa (30V) lords verbatim per BPHS Vol. 1 Ch. 27 (p. 271)
    Surya Siddhanta Creation Ahargana (Speculum anchor: 1984-06-01 = 65295, Friday):
      - Abda Lord = weekday(((ah // 360) * 3 + 1) % 7)  [1=Sun, 2=Mon, 3=Tue, 4=Wed, 5=Thu, 6=Fri, 0=Sat]
      - Masa Lord = weekday(((ah // 30) * 2 + 1) % 7)
    """
    if vedic_date is not None:
        ahargana = 65295 + (vedic_date - datetime.date(1984, 6, 1)).days
    else:
        ahargana = 65295 + int(math.floor(jd_ut - 2445852.5))
    bphs_wd_map = {1: "Sun", 2: "Moon", 3: "Mars", 4: "Mercury", 5: "Jupiter", 6: "Venus", 0: "Saturn"}
    abda_lord = bphs_wd_map[((ahargana // 360) * 3 + 1) % 7]
    masa_lord = bphs_wd_map[((ahargana // 30) * 2 + 1) % 7]
    return abda_lord, masa_lord


def compute_shadbala(
    asc_lon: float,
    mc_lon: float,
    planets: dict,
    vargas: dict,
    panchanga: dict,
    birth_dt: datetime.datetime = None,
    vedic_sunrise_dt: datetime.datetime = None,
    vedic_sunset_dt: datetime.datetime = None,
    next_sunrise_dt: datetime.datetime = None,
    jd_ut: float = None,
    ayanamsa_mode: str = "lahiri",
    drig_school: str = "bphs",
) -> dict:
    """
    Compute full 6-component Shadbala (in Virupas and Rupas) for the 7 physical planets
    per BPHS Vol. 1 Ch. 26 & Ch. 27:
      1. Sthana Bala (Uchcha + Saptavargaja + Ojhayugma + Kendradi + Drekkana)
      2. Dig Bala (Directional strength)
      3. Kala Bala (Continuous Nathonnatha + Paksha [2x Moon] + Tribhaga [+60 Ju]
                    + Abda/Masa/Vara/Hora + Declination Ayana [2x Sun])
      4. Chesta Bala (Sun=Ayana, Moon=Paksha, Mars..Saturn=motional/retrograde)
      5. Naisargika Bala (Natural strength)
      6. Drig Bala (Exact BPHS Ch. 26/27 aspectual strength + Mercury/Jupiter super-addition)
      + Graha Yuddha (Planetary War) strength transfer (BPHS Ch. 27 v.20).
    """
    asc_sign = int(asc_lon // 30.0)
    is_day = panchanga["is_day_birth"]
    moon_sun_diff = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    paksha_deg = moon_sun_diff if moon_sun_diff <= 180.0 else (360.0 - moon_sun_diff)

    # Natural benefics vs malefics (Waxing Moon is benefic; Mercury benefic unless only with malefics)
    moon_is_benefic = moon_sun_diff < 180.0
    merc_sign = planets["Mercury"]["sign_index"]
    merc_companions = [q for q in PLANETS_9 if q != "Mercury" and planets[q]["sign_index"] == merc_sign]
    nat_mal_set = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    merc_is_benefic = not (merc_companions and all(q in nat_mal_set for q in merc_companions))
    benefics = {"Jupiter", "Venus"} | ({"Moon"} if moon_is_benefic else set()) | ({"Mercury"} if merc_is_benefic else set())

    # Continuous Nata (0..30 ghatis from true local apparent solar noon; 0 at solar noon, 30 at solar midnight)
    if birth_dt is not None and vedic_sunrise_dt is not None and vedic_sunset_dt is not None:
        solar_noon = vedic_sunrise_dt + (vedic_sunset_dt - vedic_sunrise_dt) / 2.0
        diff_hrs = abs((birth_dt - solar_noon).total_seconds()) / 3600.0
        diff_hrs = diff_hrs % 24.0
        if diff_hrs > 12.0:
            diff_hrs = 24.0 - diff_hrs
        nata_ghatis = diff_hrs * 2.5  # 0..30 ghatis
    elif birth_dt is not None:
        hr_dec = birth_dt.hour + birth_dt.minute / 60.0 + birth_dt.second / 3600.0
        nata_ghatis = abs(hr_dec - 12.0) * 2.5
    else:
        nata_ghatis = 7.5 if is_day else 22.5

    # Tribhaga lord (BPHS Ch. 27 v.12)
    if birth_dt is not None and vedic_sunrise_dt is not None and vedic_sunset_dt is not None:
        if is_day:
            span = max(60.0, (vedic_sunset_dt - vedic_sunrise_dt).total_seconds())
            frac = max(0.0, min(0.9999, (birth_dt - vedic_sunrise_dt).total_seconds() / span))
            third = int(frac * 3.0)
            tribhaga_lord = ("Mercury", "Sun", "Saturn")[third]
        else:
            nxt = next_sunrise_dt if next_sunrise_dt is not None else (vedic_sunrise_dt + datetime.timedelta(days=1))
            span = max(60.0, (nxt - vedic_sunset_dt).total_seconds())
            frac = max(0.0, min(0.9999, (birth_dt - vedic_sunset_dt).total_seconds() / span))
            third = int(frac * 3.0)
            tribhaga_lord = ("Moon", "Venus", "Mars")[third]
    else:
        tribhaga_lord = "Sun" if is_day else "Venus"

    # Abda (15) & Masa (30) lords (BPHS Ch. 27 p. 271 Creation Ahargana)
    v_date = vedic_sunrise_dt.date() if vedic_sunrise_dt is not None else (birth_dt.date() if birth_dt is not None else None)
    if v_date is not None or jd_ut is not None:
        abda_lord, masa_lord = _abda_masa_lords(jd_ut or 0.0, vedic_date=v_date)
    else:
        abda_lord, masa_lord = None, None

    # Obliquity for declination / Ayana Bala
    T_cent = ((jd_ut - 2451545.0) / 36525.0) if jd_ut is not None else 0.0
    eps_deg = mean_obliquity(T_cent)
    eps_rad = eps_deg * math.pi / 180.0

    min_req = _shadbala_min_required()
    results = {}

    for p in PLANETS_7:
        lon = planets[p]["longitude"]
        trop_lon = planets[p]["tropical_longitude"]
        s = planets[p]["sign_index"]
        deg = planets[p]["degree_in_sign"]
        house = ((s - asc_sign) % 12) + 1

        # --- 1. STHANA BALA ---
        deb_s, deb_d = PLANET_DEBILITATION[p]
        deb_lon = deb_s * 30.0 + deb_d
        dist_deb = abs(norm180(lon - deb_lon))
        uchcha_bala = dist_deb / 3.0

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

        ojha_bala = 0.0
        wants_even = p in ("Moon", "Venus")
        for vs in (vargas["D-1"]["planets"][p], vargas["D-9"]["planets"][p]):
            if (vs % 2 == 1) == wants_even:
                ojha_bala += 15.0

        if house in (1, 4, 7, 10):   kendradi_bala = 60.0
        elif house in (2, 5, 8, 11): kendradi_bala = 30.0
        else:                        kendradi_bala = 15.0

        dec = min(2, int(deg // 10.0))
        drek_bala = 0.0
        if p in ("Sun", "Mars", "Jupiter") and dec == 0:    drek_bala = 15.0
        elif p in ("Mercury", "Saturn") and dec == 1:       drek_bala = 15.0
        elif p in ("Moon", "Venus") and dec == 2:           drek_bala = 15.0

        sthana_bala = uchcha_bala + sapta_bala + ojha_bala + kendradi_bala + drek_bala

        # --- 2. DIG BALA (Exact BPHS Ch. 27 v.7 using actual Asc/IC/Dsc/MC cusps) ---
        if p in ("Sun", "Mars"):
            zero_cusp = norm360(mc_lon + 180.0)
        elif p in ("Jupiter", "Mercury"):
            zero_cusp = norm360(asc_lon + 180.0)
        elif p in ("Moon", "Venus"):
            zero_cusp = norm360(mc_lon)
        else:  # Saturn
            zero_cusp = norm360(asc_lon)
        dig_bala = abs(norm180(lon - zero_cusp)) / 3.0

        # --- 3. KALA BALA (Full BPHS Ch. 27 components) ---
        # 3a. Continuous Nathonnatha Bala (0..60)
        if p == "Mercury":
            nath_bala = 60.0
        elif p in ("Moon", "Mars", "Saturn"):
            nath_bala = min(60.0, max(0.0, 2.0 * nata_ghatis))
        else:  # Sun, Jupiter, Venus
            nath_bala = min(60.0, max(0.0, 60.0 - 2.0 * nata_ghatis))

        # 3b. Paksha Bala (Moon always gets 2x per BPHS Ch. 27 v.10-11)
        if p == "Moon":
            paksha_bala = 2.0 * (paksha_deg / 3.0)
        elif p in ("Jupiter", "Venus", "Mercury"):
            paksha_bala = paksha_deg / 3.0
        else:
            paksha_bala = (180.0 - paksha_deg) / 3.0

        # 3c. Tribhaga Bala (60 to active 1/3rd ruler + 60 always to Jupiter)
        tribhaga_bala = 0.0
        if p == tribhaga_lord:
            tribhaga_bala += 60.0
        if p == "Jupiter":
            tribhaga_bala = 60.0

        # 3d. Varsha (15), Masa (30), Vara (45), Hora (60)
        abda_bala = 15.0 if abda_lord == p else 0.0
        masa_bala = 30.0 if masa_lord == p else 0.0
        vara_bala = 45.0 if panchanga["vara"]["lord"] == p else 0.0
        hora_bala = 60.0 if panchanga["hora"]["lord"] == p else 0.0
        vmvh_bala = abda_bala + masa_bala + vara_bala + hora_bala

        # 3e. Ayana Bala (BPHS Ch. 27 v.15-17): Kranti = arcsin(sin(eps)*sin(trop_lon))
        beta_rad = math.radians(planets[p].get("latitude", 0.0))
        lam_rad = math.radians(trop_lon)
        sin_decl = math.sin(beta_rad) * math.cos(eps_rad) + math.cos(beta_rad) * math.sin(eps_rad) * math.sin(lam_rad)
        decl_deg = math.degrees(math.asin(max(-1.0, min(1.0, sin_decl))))
        if p == "Mercury":
            ayana_base = ((eps_deg + abs(decl_deg)) / (2.0 * eps_deg)) * 60.0
        elif p in ("Sun", "Mars", "Jupiter", "Venus"):
            ayana_base = ((eps_deg + decl_deg) / (2.0 * eps_deg)) * 60.0
        else:  # Moon, Saturn stronger in Dakshinayana (South declination)
            ayana_base = ((eps_deg - decl_deg) / (2.0 * eps_deg)) * 60.0
        ayana_base = max(0.0, min(60.0, ayana_base))
        ayana_bala = 2.0 * ayana_base if p == "Sun" else ayana_base

        kala_bala = nath_bala + paksha_bala + tribhaga_bala + vmvh_bala + ayana_bala

        # --- 4. CHESTA BALA (Exact BPHS Ch. 27 v.18-24 Chesta Kendra) ---
        if p == "Sun":
            chesta_bala = ayana_base
        elif p == "Moon":
            chesta_bala = paksha_deg / 3.0
        elif jd_ut is not None:
            mean_sun = planet_mean_sidereal_longitude("Sun", jd_ut, ayanamsa_mode)
            mean_p = planet_mean_sidereal_longitude(p, jd_ut, ayanamsa_mode)
            if p in ("Mercury", "Venus"):
                mid_p = norm360(mean_sun + norm180(lon - mean_sun) / 2.0)
                ck_deg = abs(norm180(mean_p - mid_p))
            else:
                mid_p = norm360(mean_p + norm180(lon - mean_p) / 2.0)
                ck_deg = abs(norm180(mean_sun - mid_p))
            chesta_bala = max(0.0, min(60.0, ck_deg / 3.0))
        else:
            if planets[p]["retrograde"]:
                chesta_bala = 60.0
            else:
                spd = abs(planets[p]["speed"])
                avg_spd = {"Mars": 0.52, "Mercury": 1.38, "Jupiter": 0.083, "Venus": 1.2, "Saturn": 0.033}[p]
                chesta_bala = max(10.0, min(55.0, 45.0 - 15.0 * (spd / avg_spd)))

        # --- 5. NAISARGIKA BALA ---
        naisargika_bala = NAISARGIKA_BALA[p]

        # --- 6. DRIG BALA (BPHS Ch. 26 & Ch. 27 v.19) ---
        drig_bala = 0.0
        for other in PLANETS_7:
            if other == p:
                continue
            angle = norm360(lon - planets[other]["longitude"])
            asp_val = _parasari_drishti_virupas(other, angle)
            use_std = (drig_school or "bphs").strip().lower() in ("standard", "astrosage", "raman")
            if other in benefics:
                weight = 0.25 if use_std else (0.50 if other in ("Jupiter", "Mercury") else 0.25)
                drig_bala += weight * asp_val
            else:
                drig_bala -= 0.25 * asp_val

        total_virupas = sthana_bala + dig_bala + kala_bala + chesta_bala + naisargika_bala + drig_bala
        total_rupas = total_virupas / 60.0
        req = min_req[p]

        results[p] = {
            "sthana_bala": round(sthana_bala, 2),
            "uchcha_bala": round(uchcha_bala, 2),
            "dig_bala": round(dig_bala, 2),
            "kala_bala": round(kala_bala, 2),
            "kala_breakdown": {
                "nathonnatha": round(nath_bala, 2),
                "paksha": round(paksha_bala, 2),
                "tribhaga": round(tribhaga_bala, 2),
                "abda_masa_vara_hora": round(vmvh_bala, 2),
                "ayana": round(ayana_bala, 2),
            },
            "chesta_bala": round(chesta_bala, 2),
            "naisargika_bala": round(naisargika_bala, 2),
            "drig_bala": round(drig_bala, 2),
            "yuddha_adjustment": 0.0,
            "total_virupas": round(total_virupas, 2),
            "total_rupas": round(total_rupas, 2),
            "required_rupas": req,
            "strength_ratio": round(total_rupas / req, 2),
            "is_strong": total_rupas >= req,
        }

    # --- GRAHA YUDDHA (Planetary War, BPHS Ch. 27 v.20) ---
    # Starry planets (Mars, Mercury, Jupiter, Venus, Saturn) within 1.0 deg longitude
    starry = ["Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    for i in range(len(starry)):
        for j in range(i + 1, len(starry)):
            p1, p2 = starry[i], starry[j]
            sep = abs(norm180(planets[p1]["longitude"] - planets[p2]["longitude"]))
            if sep <= 1.0:
                # Classical Surya Siddhanta Ch. 7 / Brihat Samhita Ch. 17 winner rule:
                # Venus always wins (brightest disk); otherwise northernmost ecliptic latitude (beta) wins!
                v1, v2 = results[p1]["total_virupas"], results[p2]["total_virupas"]
                diff = abs(v1 - v2)
                b1 = float(planets[p1].get("latitude", 0.0))
                b2 = float(planets[p2].get("latitude", 0.0))
                if p1 == "Venus":
                    winner, loser = p1, p2
                elif p2 == "Venus":
                    winner, loser = p2, p1
                elif abs(b1 - b2) > 1e-4:
                    winner, loser = (p1, p2) if b1 > b2 else (p2, p1)
                elif (v1, NAISARGIKA_BALA[p1]) >= (v2, NAISARGIKA_BALA[p2]):
                    winner, loser = p1, p2
                else:
                    winner, loser = p2, p1
                results[winner]["yuddha_adjustment"] = round(results[winner]["yuddha_adjustment"] + diff, 2)
                results[loser]["yuddha_adjustment"] = round(results[loser]["yuddha_adjustment"] - diff, 2)
                for pl_w in (winner, loser):
                    adj_tot = max(0.0, results[pl_w]["total_virupas"] + (diff if pl_w == winner else -diff))
                    results[pl_w]["total_virupas"] = round(adj_tot, 2)
                    results[pl_w]["total_rupas"] = round(adj_tot / 60.0, 2)
                    results[pl_w]["strength_ratio"] = round((adj_tot / 60.0) / results[pl_w]["required_rupas"], 2)
                    results[pl_w]["is_strong"] = (adj_tot / 60.0) >= results[pl_w]["required_rupas"]

    return results


def detect_planetary_wars(planets: dict) -> list:
    """Detect Graha Yuddha (Planetary War: starry planets Mars..Saturn within 1.0 deg)."""
    starry = ["Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    wars = []
    for i in range(len(starry)):
        for j in range(i + 1, len(starry)):
            p1, p2 = starry[i], starry[j]
            sep = abs(norm180(planets[p1]["longitude"] - planets[p2]["longitude"]))
            if sep <= 1.0:
                b1 = float(planets[p1].get("latitude", 0.0))
                b2 = float(planets[p2].get("latitude", 0.0))
                if p1 == "Venus":
                    w_p, l_p, basis = p1, p2, "Venus brightness rule (Brihat Samhita Ch. 17)"
                elif p2 == "Venus":
                    w_p, l_p, basis = p2, p1, "Venus brightness rule (Brihat Samhita Ch. 17)"
                elif abs(b1 - b2) > 1e-4:
                    w_p, l_p = (p1, p2) if b1 > b2 else (p2, p1)
                    basis = f"Northernmost ecliptic latitude ({w_p} {max(b1,b2):+.2f}° vs {l_p} {min(b1,b2):+.2f}°)"
                else:
                    w_p, l_p = (p1, p2) if NAISARGIKA_BALA[p1] >= NAISARGIKA_BALA[p2] else (p2, p1)
                    basis = "Naisargika brightness tie-breaker"
                wars.append({
                    "planets": [p1, p2],
                    "separation_deg": round(sep, 4),
                    "sign": SIGNS[planets[p1]["sign_index"]],
                    "winner": w_p,
                    "loser": l_p,
                    "basis": basis,
                })
    return wars


# ---------------------------------------------------------------------------
# Planetary Avasthas (Baladi, Jagradadi, & all 9 BPHS Ch. 45 Deeptadi States)
# ---------------------------------------------------------------------------

def compute_avasthas(planets: dict) -> dict:
    """
    Compute Baladi (age), Jagradadi (alertness), and all 9 Deeptadi (mood) Avasthas
    per BPHS Vol. 1 Ch. 45 v.7-10:
      1. Deepta (Exalted)         2. Swastha (Own/Moolatrikona)  3. Pramudita (Great Friend)
      4. Shanta (Friend)          5. Deena (Neutral)             6. Duhkhita (Enemy)
      7. Vikala (with Malefic)    8. Khala (Debil / Great Enemy) 9. Kopa (Combust / Sun-eclipsed)
    """
    baladi_odd = ["Bala (Infant)", "Kumara (Youth)", "Yuva (Adult)", "Vriddha (Old)", "Mrita (Dead)"]
    baladi_even = list(reversed(baladi_odd))
    nat_malefics = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    out = {}

    for p in PLANETS_9:
        s = planets[p]["sign_index"]
        deg = planets[p]["degree_in_sign"]
        is_odd = (s % 2 == 0)
        seg = min(4, int(deg // 6.0))
        baladi = baladi_odd[seg] if is_odd else baladi_even[seg]

        dig = planet_dignity(p, planets)
        comb = check_combustion(p, planets)["combust"]
        with_malefic = any(
            (q != p and q in nat_malefics and planets[q]["sign_index"] == s)
            for q in PLANETS_9
        )

        if "Exalted" in dig or "Own" in dig or "Moolatrikona" in dig:
            jagradadi = "Jagrat (Awake - Full Results)"
        elif "Friend" in dig or "Neutral" in dig:
            jagradadi = "Swapna (Dreaming - Medium Results)"
        else:
            jagradadi = "Sushupti (Asleep - Minimal Results)"

        # Exact 9 Deeptadi Avasthas (BPHS Ch. 45 v.7-10) with transparent dual-state when conjoined with a malefic
        if comb:
            deeptadi = "Kopa (Combust / Eclipsed)"
        else:
            if "Exalted" in dig:
                base_d = "Deepta (Radiant)"
            elif "Own" in dig or "Moolatrikona" in dig:
                base_d = "Swastha (Content)"
            elif "Debilitated" in dig or "Great Enemy" in dig:
                base_d = "Khala (Afflicted)"
            elif "Great Friend" in dig:
                base_d = "Pramudita (Delighted)"
            elif "Friend" in dig:
                base_d = "Shanta (Peaceful)"
            elif "Neutral" in dig:
                base_d = "Deena (Sad/Average)"
            else:
                base_d = "Dukhita (Enemy Sign)"

            # Show Vikala alongside underlying dignity so neither strength nor malefic conjunction is hidden
            if with_malefic and p not in ("Rahu", "Ketu"):
                short_base = base_d.split(" (")[0]
                deeptadi = f"{short_base} + Vikala (With Malefic)"
            else:
                deeptadi = base_d

        # BPHS Vol. 1 Ch. 45 v.4 & v.6 verbatim yield proportions
        _BALADI_YIELD = {
            "Bala": "1/4 (25%)", "Kumara": "1/2 (50%)", "Yuva": "Full (100%)",
            "Vriddha": "Negligible", "Mrita": "Nil (0%)",
        }
        bal_key = baladi.split(" (")[0]
        jag_yield = "Full (100%)" if jagradadi.startswith("Jagrat") else ("Medium (50%)" if jagradadi.startswith("Swapna") else "Nil (0%)")
        out[p] = {
            "dignity": dig,
            "baladi": baladi,
            "baladi_yield_bphs45_v4": _BALADI_YIELD.get(bal_key, "Medium"),
            "jagradadi": jagradadi,
            "jagradadi_yield_bphs45_v6": jag_yield,
            "deeptadi": deeptadi,
            "combust": comb,
            "conjoined_malefic": with_malefic,
        }
    return out


def compute_ishta_kashta(shadbala: dict) -> dict:
    """Ishta Phala & Kashta Phala (BPHS Vol. 1 Ch. 28)."""
    out = {}
    for p in PLANETS_7:
        ub = max(0.0, min(60.0, shadbala[p].get("uchcha_bala", 30.0)))
        cb = max(0.0, min(60.0, shadbala[p]["chesta_bala"]))
        ishta = math.sqrt(ub * cb)
        kashta = math.sqrt((60.0 - ub) * (60.0 - cb))
        net = ishta - kashta
        out[p] = {
            "ishta": round(ishta, 2),
            "kashta": round(kashta, 2),
            "net": round(net, 2),
            "tendency": "Favorable" if net >= 5.0 else ("Challenging" if net <= -5.0 else "Balanced"),
        }
    return out


_SHADVARGA_TITLES = {2: "Kimsuka", 3: "Vyanjana", 4: "Chamara", 5: "Chatra", 6: "Kundala"}
_SAPTAVARGA_TITLES = {**_SHADVARGA_TITLES, 7: "Mukuta"}
_DASAVARGA_TITLES = {
    2: "Parijata", 3: "Uttama", 4: "Gopura", 5: "Simhasana", 6: "Paravata",
    7: "Devaloka", 8: "Brahmaloka", 9: "Sakravahana", 10: "Sridhama",
}
_SHODASA_TITLES = {
    2: "Bhedaka", 3: "Kusuma", 4: "Nagapushpa", 5: "Kanduka", 6: "Kerala",
    7: "Kalpavriksha", 8: "Chandana Vana", 9: "Purnachandra", 10: "Uchchaisrava",
    11: "Dhanvantari", 12: "Suryakanta", 13: "Vidruma", 14: "Sakrasimhasana",
    15: "Goloka", 16: "Sri Vallabha",
}


def compute_vaiseshikamsa(vargas: dict, planets: dict) -> dict:
    """Varga Bheda / Vaiseshikamsa designations (BPHS Ch. 6 v.42-53 & Phaladeepika Ch. 3)."""
    schemes = {
        "shadvarga":    (["D-1", "D-2", "D-3", "D-9", "D-12", "D-30"], _SHADVARGA_TITLES),
        "saptavarga":   (["D-1", "D-2", "D-3", "D-7", "D-9", "D-12", "D-30"], _SAPTAVARGA_TITLES),
        "dasavarga":    (["D-1", "D-2", "D-3", "D-7", "D-9", "D-10", "D-12", "D-16", "D-30", "D-60"], _DASAVARGA_TITLES),
        "shodasavarga": (["D-1", "D-2", "D-3", "D-4", "D-7", "D-9", "D-10", "D-12", "D-16", "D-20", "D-24", "D-27", "D-30", "D-40", "D-45", "D-60"], _SHODASA_TITLES),
    }
    out = {}
    for p in PLANETS_9:
        p_res = {}
        for sname, (vkeys, titles) in schemes.items():
            good = 0
            for vk in vkeys:
                vs = vargas[vk]["planets"][p]
                lord = SIGN_LORDS[vs]
                if vs in PLANET_OWN_SIGNS.get(p, []) or PLANET_EXALTATION.get(p, (-1, 0))[0] == vs:
                    good += 1
                elif lord in NATURAL_FRIENDS.get(p, set()):
                    good += 1
            p_res[sname] = {"count": good, "title": titles.get(good, "Ordinary")}
        out[p] = p_res
    return out


def compute_lajjitadi_avasthas(asc_sign: int, planets: dict) -> dict:
    """6 Lajjitadi relational Avasthas (BPHS Vol. 1 Ch. 45 v.11-18)."""
    p_houses = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    nat_bens = {"Jupiter", "Venus", "Mercury"}
    watery_signs = {3, 7, 11}
    out = {}
    for p in PLANETS_7:
        s = planets[p]["sign_index"]
        h = p_houses[p]
        dig = planet_dignity(p, planets)
        sign_lord = SIGN_LORDS[s]
        companions = [q for q in PLANETS_9 if q != p and planets[q]["sign_index"] == s]
        aspectors = [q for q in PLANETS_9 if q != p and h in graha_drishti_houses(q, p_houses[q])]
        states = []
        if h == 5 and any(q in nat_mals for q in companions):
            states.append("Lajjita (Ashamed)")
        if "Exalted" in dig or "Moolatrikona" in dig:
            states.append("Garvita (Proud)")
        if sign_lord in NATURAL_ENEMIES.get(p, set()) or any(q in NATURAL_ENEMIES.get(p, set()) for q in companions + aspectors) or ("Saturn" in companions):
            states.append("Kshudhita (Hungry)")
        if s in watery_signs and any(q in nat_mals for q in aspectors) and not any(q in nat_bens for q in aspectors):
            states.append("Trishita (Thirsty)")
        if sign_lord in NATURAL_FRIENDS.get(p, set()) or any(q in NATURAL_FRIENDS.get(p, set()) for q in companions + aspectors) or ("Jupiter" in companions + aspectors):
            states.append("Mudita (Delighted)")
        if p != "Sun" and ("Sun" in companions) and any(q in nat_mals or q in NATURAL_ENEMIES.get(p, set()) for q in companions + aspectors if q != "Sun"):
            states.append("Kshobhita (Agitated)")
        out[p] = states if states else ["Sama (Balanced)"]
    return out

# Constituent Shadbala Minimums (BPHS Vol. 1 Ch. 27 v.34-36, pp. 287-288)
# Note: Book states Cheshta minimums 112/100/67V even though max Cheshta Bala is 60V (flagged in book_audit_conflicts.csv).
BPHS_CONSTITUENT_SHADBALA_MIN = {
    "Sun":     {"group": "A", "sthana": 165.0, "dig": 35.0, "kala": 50.0, "chesta_book": 112.0, "ayana": 30.0},
    "Jupiter": {"group": "A", "sthana": 165.0, "dig": 35.0, "kala": 50.0, "chesta_book": 112.0, "ayana": 30.0},
    "Mercury": {"group": "A", "sthana": 165.0, "dig": 35.0, "kala": 50.0, "chesta_book": 112.0, "ayana": 30.0},
    "Moon":    {"group": "B", "sthana": 133.0, "dig": 50.0, "kala": 30.0, "chesta_book": 100.0, "ayana": 40.0},
    "Venus":   {"group": "B", "sthana": 133.0, "dig": 50.0, "kala": 30.0, "chesta_book": 100.0, "ayana": 40.0},
    "Mars":    {"group": "C", "sthana": 96.0,  "dig": 30.0, "kala": 40.0, "chesta_book": 67.0,  "ayana": 20.0},
    "Saturn":  {"group": "C", "sthana": 96.0,  "dig": 30.0, "kala": 40.0, "chesta_book": 67.0,  "ayana": 20.0},
}


def evaluate_shadbala_constituents_bphs27(shadbala: dict) -> dict:
    """Check each planet against BPHS Vol. 1 Ch. 27 v.34-36 constituent Virupa minimums."""
    out = {}
    for p in PLANETS_7:
        sb = shadbala[p]
        req = BPHS_CONSTITUENT_SHADBALA_MIN[p]
        ayana_v = sb.get("kala_breakdown", {}).get("ayana", 0.0)
        kala_ex_ayana = round(sb["kala_bala"] - ayana_v, 2)
        out[p] = {
            "group": req["group"],
            "meets_sthana": sb["sthana_bala"] >= req["sthana"],
            "meets_dig": sb["dig_bala"] >= req["dig"],
            "meets_kala_ex_ayana": kala_ex_ayana >= req["kala"],
            "meets_ayana": ayana_v >= req["ayana"],
            "chesta_book_threshold_note": f"Book states {req['chesta_book']}V (exceeds 60V max — classical anomaly logged).",
            "source": "BPHS Vol. 1 Ch. 27 v.34-36",
        }
    return out


def compute_saptavargaja_subhanka_bphs28(vargas: dict, planets: dict) -> dict:
    """
    Saptavargaja Subhanka & Asubhanka Pankthis (BPHS Vol. 1 Ch. 28 v.7-10, pp. 290):
      - Rasi (D-1) Subhanka out of 60: Exalted=60, Moolatrikona=45, Own=30,
        Great Friend=22, Friend=15, Neutral=8, Enemy=4, Great Enemy=2, Debilitated=0.
      - Other 6 Vargas (D-2, D-3, D-7, D-9, D-12, D-30): halved (out of 30 each).
      - Asubhanka = (60 - Subhanka) in D-1, (30 - Subhanka) in the other 6 Vargas.
      - First 5 ranks = Auspicious, 6th (Neutral) = Equal, last 3 = Inauspicious (v.10).
    """
    sapt_keys = ("D-1", "D-2", "D-3", "D-7", "D-9", "D-12", "D-30")
    out = {}
    for p in PLANETS_7:
        subha_tot = 0.0
        asubha_tot = 0.0
        by_varga = {}
        for vk in sapt_keys:
            vs = vargas[vk]["planets"][p]
            if vk == "D-1":
                dig = planet_dignity(p, planets)
                if "Exalted" in dig:       pts = 60.0
                elif "Moolatrikona" in dig: pts = 45.0
                elif "Own Sign" in dig:    pts = 30.0
                elif "Great Friend" in dig: pts = 22.0
                elif "Friend" in dig:      pts = 15.0
                elif "Neutral" in dig:     pts = 8.0
                elif "Great Enemy" in dig: pts = 2.0
                elif "Enemy" in dig:       pts = 4.0
                else:                      pts = 0.0  # Debilitated
                max_v = 60.0
            else:
                lord = SIGN_LORDS[vs]
                if PLANET_EXALTATION[p][0] == vs:       raw = 60.0
                elif PLANET_DEBILITATION[p][0] == vs:   raw = 0.0
                elif vs in PLANET_OWN_SIGNS.get(p, []): raw = 30.0
                else:
                    cr = compound_relationship(p, lord, planets)
                    raw = {"Great Friend (Adhimitra)": 22.0, "Friend (Mitra)": 15.0,
                           "Neutral (Sama)": 8.0, "Enemy (Satru)": 4.0, "Great Enemy (Adhisatru)": 2.0}.get(cr, 8.0)
                pts = raw / 2.0
                max_v = 30.0
            asub = max_v - pts
            subha_tot += pts
            asubha_tot += asub
            by_varga[vk] = {"subhanka": pts, "asubhanka": asub}
        rasi_s = by_varga["D-1"]["subhanka"]
        cls_v10 = "Auspicious" if rasi_s >= 15.0 else ("Equal" if rasi_s == 8.0 else "Inauspicious")
        out[p] = {
            "rasi_class_v10": cls_v10,
            "total_subhanka": round(subha_tot, 2),
            "total_asubhanka": round(asubha_tot, 2),
            "max_possible": 240.0,
            "by_varga": by_varga,
            "source": "BPHS Vol. 1 Ch. 28 v.7-10",
        }
    return out

def evaluate_lajjitadi_house_warnings_bphs45(asc_sign: int, planets: dict, lajjitadi: dict) -> list:
    """
    Specific House-Based Lajjitadi Warnings (BPHS Vol. 1 Ch. 45 v.21-23, p. 452):
      - Planet in H10 in Lajjita, Kshudhita, or Kshobhita -> persistent miseries/career strain (v.21)
      - Planet in H5 in Lajjita -> strain/destruction of progeny or single surviving child (v.22)
      - Planet in H7 in Kshobhita or Trishita -> severe marital/spouse vulnerability (v.23)
    """
    warnings = []
    for p, states in lajjitadi.items():
        h_p = ((planets[p]["sign_index"] - asc_sign) % 12) + 1
        st_names = {st.split(" (")[0] for st in states}
        if h_p == 10 and (st_names & {"Lajjita", "Kshudhita", "Kshobhita"}):
            hit = ", ".join(sorted(st_names & {"Lajjita", "Kshudhita", "Kshobhita"}))
            warnings.append({"planet": p, "house": 10, "states": hit, "effect": "Career/status strain or persistent hardship unless buffered.", "source": "BPHS Ch. 45 v.21"})
        if h_p == 5 and "Lajjita" in st_names:
            warnings.append({"planet": p, "house": 5, "states": "Lajjita", "effect": "Progeny difficulty/strain or single surviving child.", "source": "BPHS Ch. 45 v.22"})
        if h_p == 7 and (st_names & {"Kshobhita", "Trishita"}):
            hit = ", ".join(sorted(st_names & {"Kshobhita", "Trishita"}))
            warnings.append({"planet": p, "house": 7, "states": hit, "effect": "Severe marital or spouse-health vulnerability.", "source": "BPHS Ch. 45 v.23"})
    return warnings
