"""
Tajaka Annual Horoscopy (Varshaphal / Solar Return) Module — PVR Part 4 (Ch. 27-30).
"""

import datetime
from .constants import (
    SIGNS, SIGN_LORDS, PLANETS_7, PLANETS_9,
    PLANET_DEBILITATION, NATURAL_FRIENDS, NATURAL_ENEMIES, VIMSHOTTARI_ORDER, NAKSHATRAS,
)
from .ephemeris import (
    datetime_to_jd, compute_all_planets, compute_ascendant_and_mc,
    compute_sunrise_sunset, norm360, norm180, sign_dms_str, dms_str,
)
from .vargas import varga_sign

HADDA_LORDS = {
    0:  [(6, "Jupiter"), (12, "Venus"),   (20, "Mercury"), (25, "Mars"),    (30, "Saturn")],
    1:  [(8, "Venus"),   (14, "Mercury"), (22, "Jupiter"), (27, "Saturn"),  (30, "Mars")],
    2:  [(6, "Mercury"), (12, "Jupiter"), (17, "Venus"),   (24, "Mars"),    (30, "Saturn")],
    3:  [(7, "Mars"),    (13, "Venus"),   (19, "Mercury"), (26, "Jupiter"), (30, "Saturn")],
    4:  [(6, "Jupiter"), (11, "Venus"),   (18, "Saturn"),  (24, "Mercury"), (30, "Mars")],
    5:  [(7, "Mercury"), (17, "Venus"),   (21, "Jupiter"), (28, "Mars"),    (30, "Saturn")],
    6:  [(6, "Saturn"),  (14, "Mercury"), (21, "Jupiter"), (28, "Venus"),   (30, "Mars")],
    7:  [(7, "Mars"),    (11, "Venus"),   (19, "Mercury"), (24, "Jupiter"), (30, "Saturn")],
    8:  [(12, "Jupiter"),(17, "Venus"),   (21, "Mercury"), (26, "Saturn"),  (30, "Mars")],
    9:  [(7, "Mercury"), (14, "Jupiter"), (22, "Venus"),   (26, "Saturn"),  (30, "Mars")],
    10: [(7, "Mercury"), (13, "Venus"),   (20, "Jupiter"), (25, "Mars"),    (30, "Saturn")],
    11: [(12, "Venus"),  (16, "Jupiter"), (19, "Mercury"), (28, "Mars"),    (30, "Saturn")],
}
TAJAKA_ORBS = {"Sun": 15.0, "Moon": 12.0, "Mars": 8.0, "Mercury": 7.0, "Jupiter": 9.0, "Venus": 7.0, "Saturn": 9.0}
TAJAKA_SPEED_RANK = {"Moon": 1, "Mercury": 2, "Venus": 3, "Sun": 4, "Mars": 5, "Jupiter": 6, "Saturn": 7}


def _hadda_lord(sign_idx: int, deg_in_sign: float) -> str:
    for end_d, lord in HADDA_LORDS[sign_idx]:
        if deg_in_sign < end_d:
            return lord
    return HADDA_LORDS[sign_idx][-1][1]


def find_solar_return_dt(
    birth_dt: datetime.datetime, natal_sun_lon: float,
    target_year: int, tz_offset: float, ayanamsa_mode: str = "lahiri",
) -> datetime.datetime:
    m = birth_dt.month
    d = min(birth_dt.day, 28) if m == 2 else birth_dt.day
    guess_dt = datetime.datetime(target_year, m, d, birth_dt.hour, birth_dt.minute, birth_dt.second)
    jd = datetime_to_jd(guess_dt, tz_offset)
    for _ in range(12):
        pl, _ = compute_all_planets(jd, ayanamsa_mode)
        diff = norm180(natal_sun_lon - pl["Sun"]["longitude"])
        if abs(diff) < 1e-6:
            break
        jd += diff / (pl["Sun"]["speed"] or 0.9856)
    return guess_dt + datetime.timedelta(days=(jd - datetime_to_jd(guess_dt, tz_offset)))


def compute_panchavargeeya_bala(vp_planets: dict) -> dict:
    def _rs(p, lord, own_v, fr_v, neu_v, en_v):
        if lord == p: return own_v
        if lord in NATURAL_FRIENDS.get(p, set()): return fr_v
        if lord in NATURAL_ENEMIES.get(p, set()): return en_v
        return neu_v
    out = {}
    for p in PLANETS_7:
        lon, s, deg = vp_planets[p]["longitude"], vp_planets[p]["sign_index"], vp_planets[p]["degree_in_sign"]
        kshetra = _rs(p, SIGN_LORDS[s], 30.0, 22.5, 15.0, 7.5)
        deb_s, deb_d = PLANET_DEBILITATION[p]
        uchcha = abs(norm180(lon - (deb_s * 30.0 + deb_d))) / 9.0
        hadda = _rs(p, _hadda_lord(s, deg), 15.0, 11.25, 7.5, 3.75)
        drekkana = _rs(p, SIGN_LORDS[varga_sign(lon, 3)], 10.0, 5.0, 5.0, 2.5)
        navamsa = _rs(p, SIGN_LORDS[varga_sign(lon, 9)], 5.0, 2.5, 2.5, 1.25)
        total = (kshetra + uchcha + hadda + drekkana + navamsa) / 4.0
        out[p] = {
            "kshetra": round(kshetra, 2), "uchcha": round(uchcha, 2), "hadda": round(hadda, 2),
            "drekkana": round(drekkana, 2), "navamsa": round(navamsa, 2), "total": round(total, 2),
            "status": "Very Strong" if total >= 15.0 else ("Strong" if total >= 10.0 else "Moderate/Weak"),
        }
    return out


def compute_sahams(vp_asc_lon: float, vp_planets: dict, is_day: bool) -> list:
    def _calc(a_lon, b_lon):
        raw = norm360(a_lon - b_lon + vp_asc_lon)
        if norm360(vp_asc_lon - b_lon) > norm360(a_lon - b_lon):
            raw = norm360(raw + 30.0)
        return raw

    su, mo, ma = vp_planets["Sun"]["longitude"], vp_planets["Moon"]["longitude"], vp_planets["Mars"]["longitude"]
    me, ju, ve, sa = vp_planets["Mercury"]["longitude"], vp_planets["Jupiter"]["longitude"], vp_planets["Venus"]["longitude"], vp_planets["Saturn"]["longitude"]
    punya = _calc(mo, su) if is_day else _calc(su, mo)
    defs = [
        ("Punya Saham (Fortune)",    (mo, su) if is_day else (su, mo)),
        ("Vidya Saham (Education)",  (su, mo) if is_day else (mo, su)),
        ("Yasas Saham (Fame)",       (ju, punya) if is_day else (punya, ju)),
        ("Mitra Saham (Friends)",    (ju, ve) if is_day else (ve, ju)),
        ("Karma Saham (Career)",     (ma, me) if is_day else (me, ma)),
        ("Vivaha Saham (Marriage)",  (ve, sa) if is_day else (sa, ve)),
        ("Putra Saham (Children)",   (ju, mo)),
        ("Roga Saham (Health)",      (vp_asc_lon, mo) if is_day else (mo, vp_asc_lon)),
        ("Kali Saham (Strife)",      (ju, ma) if is_day else (ma, ju)),
        ("Bandhu Saham (Relatives)", (me, mo) if is_day else (mo, me)),
    ]
    asc_s = int(vp_asc_lon // 30.0)
    return [{
        "name": nm, "longitude": round(_calc(a, b), 4), "formatted": sign_dms_str(_calc(a, b)),
        "sign": SIGNS[int(_calc(a, b) // 30.0)], "lord": SIGN_LORDS[int(_calc(a, b) // 30.0)],
        "house": ((int(_calc(a, b) // 30.0) - asc_s) % 12) + 1,
    } for nm, (a, b) in defs]


def detect_tajaka_yogas(vp_asc_sign: int, vp_planets: dict) -> list:
    yogas = []
    asp_houses = {1, 3, 4, 5, 7, 9, 10, 11}
    for i in range(len(PLANETS_7)):
        for j in range(i + 1, len(PLANETS_7)):
            p1, p2 = PLANETS_7[i], PLANETS_7[j]
            rel = ((vp_planets[p2]["sign_index"] - vp_planets[p1]["sign_index"]) % 12) + 1
            if rel not in asp_houses:
                continue
            d1, d2 = vp_planets[p1]["degree_in_sign"], vp_planets[p2]["degree_in_sign"]
            orb = (TAJAKA_ORBS[p1] + TAJAKA_ORBS[p2]) / 2.0
            diff = abs(d1 - d2)
            if diff > orb:
                continue
            if TAJAKA_SPEED_RANK[p1] < TAJAKA_SPEED_RANK[p2]:
                fast, slow, df, ds = p1, p2, d1, d2
            else:
                fast, slow, df, ds = p2, p1, d2, d1
            applying = (df < ds) if not vp_planets[fast]["retrograde"] else (df > ds)
            yogas.append({
                "name": "Ithasala Yoga" if applying else "Eesarpha Yoga",
                "planets": [fast, slow], "orb_diff": round(diff, 2),
                "description": (
                    f"Applying Tajaka aspect ({fast} {df:.1f}° -> {slow} {ds:.1f}°; orb {orb:.1f}°): favors fruition of connected houses."
                    if applying else
                    f"Separating Tajaka aspect ({fast} {df:.1f}° past {slow} {ds:.1f}°): waning momentum or past opportunity."
                ),
            })
    return yogas[:12]


def compute_mudda_dasa(vp_dt: datetime.datetime, natal_moon_lon: float, years_elapsed: int) -> list:
    nak_span = 360.0 / 27.0
    natal_nak = min(26, max(0, int(norm360(natal_moon_lon) // nak_span)))
    start_idx = ((natal_nak + max(0, years_elapsed)) % 27) % 9
    cursor, periods = vp_dt, []
    for i in range(9):
        lord, vyrs = VIMSHOTTARI_ORDER[(start_idx + i) % 9]
        days = (vyrs / 120.0) * 365.2425
        end = cursor + datetime.timedelta(days=days)
        periods.append({"lord": lord, "days": round(days, 1), "start": cursor.strftime("%Y-%m-%d"), "end": end.strftime("%Y-%m-%d")})
        cursor = end
    return periods


def compute_patyayini_dasa(vp_dt: datetime.datetime, vp_asc_lon: float, vp_planets: dict) -> list:
    items = sorted([(vp_asc_lon % 30.0, "Ascendant")] + [(vp_planets[p]["degree_in_sign"], p) for p in PLANETS_7], key=lambda x: x[0])
    max_deg = items[-1][0] or 30.0
    cursor, prev_d, periods = vp_dt, 0.0, []
    for deg, name in items:
        days = (max(0.0, deg - prev_d) / max_deg) * 365.2425
        end = cursor + datetime.timedelta(days=days)
        periods.append({"lord": name, "degree": round(deg, 2), "days": round(days, 1), "start": cursor.strftime("%Y-%m-%d"), "end": end.strftime("%Y-%m-%d")})
        cursor, prev_d = end, deg
    return periods


def compute_varshaphal(
    birth_dt: datetime.datetime, natal_asc_sign: int, natal_sun_lon: float, natal_moon_lon: float,
    latitude: float, longitude: float, tz_offset: float, target_year: int = None,
    ayanamsa_mode: str = "lahiri", true_node: bool = False,
) -> dict:
    if target_year is None:
        now = datetime.datetime.now()
        bday_this = datetime.datetime(now.year, birth_dt.month, min(birth_dt.day, 28))
        target_year = now.year if now >= bday_this else (now.year - 1)
    years_elapsed = max(0, target_year - birth_dt.year)
    vp_dt = find_solar_return_dt(birth_dt, natal_sun_lon, target_year, tz_offset, ayanamsa_mode)
    vp_jd = datetime_to_jd(vp_dt, tz_offset)
    vp_planets, vp_ayan = compute_all_planets(vp_jd, ayanamsa_mode, true_node=true_node)
    vp_asc = compute_ascendant_and_mc(vp_jd, latitude, longitude, ayanamsa_mode)
    vp_sr, vp_ss = compute_sunrise_sunset(vp_dt.year, vp_dt.month, vp_dt.day, latitude, longitude, tz_offset)
    is_day = vp_sr <= vp_dt < vp_ss

    vp_asc_sign = vp_asc["sign_index"]
    muntha_sign = (natal_asc_sign + years_elapsed) % 12
    muntha_lord = SIGN_LORDS[muntha_sign]
    pvb = compute_panchavargeeya_bala(vp_planets)

    trirasi_day = {0:"Sun",1:"Venus",2:"Saturn",3:"Venus",4:"Jupiter",5:"Moon",6:"Mercury",7:"Mars",8:"Saturn",9:"Mars",10:"Jupiter",11:"Moon"}
    trirasi_night = {0:"Jupiter",1:"Moon",2:"Mercury",3:"Mars",4:"Sun",5:"Venus",6:"Saturn",7:"Venus",8:"Jupiter",9:"Moon",10:"Mercury",11:"Mars"}
    candidates = [
        ("Muntha Lord", muntha_lord),
        ("Birth Lagna Lord", SIGN_LORDS[natal_asc_sign]),
        ("Varsha Lagna Lord", SIGN_LORDS[vp_asc_sign]),
        ("Tri-Rasi Lord", trirasi_day[vp_asc_sign] if is_day else trirasi_night[vp_asc_sign]),
        ("Din-Ratri Lord", SIGN_LORDS[vp_planets["Sun"]["sign_index"]] if is_day else SIGN_LORDS[vp_planets["Moon"]["sign_index"]]),
    ]
    asp_cands = [(pvb[pl]["total"], pl) for _, pl in candidates if (((vp_planets[pl]["sign_index"] - vp_asc_sign) % 12) + 1) in {1,3,4,5,7,9,10,11}]
    varsheshwara = max(asp_cands)[1] if asp_cands else max(candidates, key=lambda x: pvb[x[1]]["total"])[1]

    nak_span = 360.0 / 27.0
    vp_table = {
        p: {
            **vp_planets[p],
            "sign": SIGNS[vp_planets[p]["sign_index"]],
            "house": ((vp_planets[p]["sign_index"] - vp_asc_sign) % 12) + 1,
            "formatted": sign_dms_str(vp_planets[p]["longitude"]),
            "nakshatra": NAKSHATRAS[min(26, max(0, int(norm360(vp_planets[p]["longitude"]) // nak_span)))][0],
        } for p in PLANETS_9
    }

    return {
        "target_year": target_year,
        "running_age_year": years_elapsed + 1,
        "solar_return_datetime": vp_dt.strftime("%Y-%m-%d %H:%M:%S"),
        "is_day_return": is_day,
        "ayanamsa_dms": dms_str(vp_ayan),
        "varsha_lagna": {"sign": SIGNS[vp_asc_sign], "sign_index": vp_asc_sign, "formatted": sign_dms_str(vp_asc["longitude"]), "lord": SIGN_LORDS[vp_asc_sign]},
        "muntha": {"sign": SIGNS[muntha_sign], "sign_index": muntha_sign, "house": ((muntha_sign - vp_asc_sign) % 12) + 1, "lord": muntha_lord},
        "varsheshwara": varsheshwara,
        "panchadhikari": [{"role": r, "planet": pl, "pvb": pvb[pl]["total"]} for r, pl in candidates],
        "panchavargeeya_bala": pvb,
        "planets": vp_table,
        "sahams": compute_sahams(vp_asc["longitude"], vp_planets, is_day),
        "tajaka_yogas": detect_tajaka_yogas(vp_asc_sign, vp_planets),
        "mudda_dasa": compute_mudda_dasa(vp_dt, natal_moon_lon, years_elapsed),
        "patyayini_dasa": compute_patyayini_dasa(vp_dt, vp_asc["longitude"], vp_planets),
    }
