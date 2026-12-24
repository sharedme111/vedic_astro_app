"""
Tajaka Annual Horoscopy (Varshaphal / Solar Return) Module — Verified verbatim against
P.V.R. Narasimha Rao Part 4 (Ch. 27-30, Tables 72-76) & Tajaka Neelakanthi.
"""

import datetime
from .constants import (
    SIGNS, SIGN_LORDS, PLANETS_7, PLANETS_9,
    PLANET_DEBILITATION, PLANET_EXALTATION, PLANET_OWN_SIGNS,
    NATURAL_FRIENDS, NATURAL_ENEMIES, VIMSHOTTARI_ORDER, NAKSHATRAS,
)
from .swisseph_bridge import resolve_ephemeris
from .ephemeris import (
    datetime_to_jd, compute_all_planets, compute_ascendant_and_mc,
    compute_sunrise_sunset, norm360, norm180, sign_dms_str, dms_str,
)
from .vargas import varga_sign

# Verified cell-by-cell against PVR Table 72 (p. 378)
HADDA_LORDS = {
    0:  [(6, "Jupiter"), (12, "Venus"),   (20, "Mercury"), (25, "Mars"),    (30, "Saturn")],
    1:  [(8, "Venus"),   (14, "Mercury"), (22, "Jupiter"), (27, "Saturn"),  (30, "Mars")],
    2:  [(6, "Mercury"), (12, "Venus"),   (17, "Jupiter"), (24, "Mars"),    (30, "Saturn")],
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

# Verified verbatim against PVR Table 73 (p. 380)
TRIRAASI_DAY = {
    0: "Sun", 1: "Venus", 2: "Saturn", 3: "Venus",
    4: "Jupiter", 5: "Moon", 6: "Mercury", 7: "Mars",
    8: "Saturn", 9: "Mars", 10: "Jupiter", 11: "Moon",
}
TRIRAASI_NIGHT = {
    0: "Jupiter", 1: "Moon", 2: "Mercury", 3: "Mars",
    4: "Sun", 5: "Venus", 6: "Saturn", 7: "Venus",
    8: "Saturn", 9: "Mars", 10: "Jupiter", 11: "Moon",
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
    ephemeris_backend: str = "builtin",
) -> datetime.datetime:
    m = birth_dt.month
    d = min(birth_dt.day, 28) if m == 2 else birth_dt.day
    guess_dt = datetime.datetime(target_year, m, d, birth_dt.hour, birth_dt.minute, birth_dt.second)
    jd = datetime_to_jd(guess_dt, tz_offset)
    for _ in range(12):
        if ephemeris_backend == "swisseph_wasm":
            pl = resolve_ephemeris(jd, 0.0, 0.0, ayanamsa_mode=ayanamsa_mode, include_asc=False, backend="auto")["planets"]
        else:
            pl, _ = compute_all_planets(jd, ayanamsa_mode)
        diff = norm180(natal_sun_lon - pl["Sun"]["longitude"])
        if abs(diff) < 1e-6:
            break
        jd += diff / (pl["Sun"]["speed"] or 0.9856)
    return guess_dt + datetime.timedelta(days=(jd - datetime_to_jd(guess_dt, tz_offset)))


def compute_harsha_bala(vp_asc_sign: int, vp_planets: dict, is_day: bool) -> dict:
    """Compute Tajaka Harsha Bala (0..20 units, PVR Ch. 28.3, p. 376)."""
    sthana_house = {"Sun": 9, "Moon": 3, "Mars": 6, "Mercury": 1, "Jupiter": 11, "Venus": 5, "Saturn": 12}
    masc = {"Sun", "Mars", "Jupiter"}
    out = {}
    for p in PLANETS_7:
        s = vp_planets[p]["sign_index"]
        h = ((s - vp_asc_sign) % 12) + 1
        pts = 0
        if h == sthana_house[p]:
            pts += 5
        if s in PLANET_OWN_SIGNS.get(p, []) or PLANET_EXALTATION.get(p, (-1, 0))[0] == s:
            pts += 5
        if p in masc:
            if h in (4, 5, 6, 10, 11, 12):
                pts += 5
            if is_day:
                pts += 5
        else:
            if h in (1, 2, 3, 7, 8, 9):
                pts += 5
            if not is_day:
                pts += 5
        out[p] = {
            "total": pts,
            "status": "Exceedingly Strong" if pts == 20 else ("Strong" if pts >= 15 else ("Average" if pts >= 10 else "Weak")),
        }
    return out


def compute_panchavargeeya_bala(vp_planets: dict) -> dict:
    """Compute Tajaka Panchavargeeya Bala verbatim per PVR Ch. 28.4 (pp. 377-379)."""
    def _rs(p, lord, own_v, fr_v, en_v):
        if lord == p:
            return own_v
        if lord in NATURAL_FRIENDS.get(p, set()):
            return fr_v
        if lord in NATURAL_ENEMIES.get(p, set()):
            return en_v
        rel_h = ((vp_planets[lord]["sign_index"] - vp_planets[p]["sign_index"]) % 12) + 1
        return fr_v if rel_h in (2, 3, 4, 10, 11, 12) else en_v

    out = {}
    for p in PLANETS_7:
        lon, s, deg = vp_planets[p]["longitude"], vp_planets[p]["sign_index"], vp_planets[p]["degree_in_sign"]
        kshetra = _rs(p, SIGN_LORDS[s], 30.0, 15.0, 7.5)
        deb_s, deb_d = PLANET_DEBILITATION[p]
        uchcha = abs(norm180(lon - (deb_s * 30.0 + deb_d))) / 9.0
        hadda = _rs(p, _hadda_lord(s, deg), 15.0, 7.5, 3.75)
        drekkana = _rs(p, SIGN_LORDS[varga_sign(lon, 3)], 10.0, 5.0, 2.5)
        navamsa = _rs(p, SIGN_LORDS[varga_sign(lon, 9)], 5.0, 2.5, 1.25)
        total = (kshetra + uchcha + hadda + drekkana + navamsa) / 4.0
        out[p] = {
            "kshetra": round(kshetra, 2), "uchcha": round(uchcha, 2), "hadda": round(hadda, 2),
            "drekkana": round(drekkana, 2), "navamsa": round(navamsa, 2), "total": round(total, 2),
            "status": "Very Strong" if total >= 15.0 else ("Strong" if total >= 10.0 else ("Ordinary" if total >= 5.0 else "Weak")),
        }
    return out


def compute_sahams(vp_asc_lon: float, vp_planets: dict, is_day: bool) -> list:
    """Compute 10 key Tajaka Sahams verbatim per PVR Table 74 (pp. 382-383)."""
    def _calc(a_lon, b_lon, c_lon=vp_asc_lon):
        raw = norm360(a_lon - b_lon + c_lon)
        if norm360(c_lon - b_lon) > norm360(a_lon - b_lon):
            raw = norm360(raw + 30.0)
        return raw

    su, mo, ma = vp_planets["Sun"]["longitude"], vp_planets["Moon"]["longitude"], vp_planets["Mars"]["longitude"]
    me, ju, ve, sa = vp_planets["Mercury"]["longitude"], vp_planets["Jupiter"]["longitude"], vp_planets["Venus"]["longitude"], vp_planets["Saturn"]["longitude"]
    punya = _calc(mo, su, vp_asc_lon) if is_day else _calc(su, mo, vp_asc_lon)

    defs = [
        ("Punya Saham (Fortune)",    (mo, su, vp_asc_lon) if is_day else (su, mo, vp_asc_lon)),
        ("Vidya Saham (Education)",  (su, mo, vp_asc_lon) if is_day else (mo, su, vp_asc_lon)),
        ("Yasas Saham (Fame)",       (ju, punya, vp_asc_lon) if is_day else (punya, ju, vp_asc_lon)),
        ("Mitra Saham (Friends)",    (ju, punya, ve) if is_day else (punya, ju, ve)),
        ("Rajya Saham (Status)",     (sa, su, vp_asc_lon) if is_day else (su, sa, vp_asc_lon)),
        ("Karma Saham (Career)",     (ma, me, vp_asc_lon) if is_day else (me, ma, vp_asc_lon)),
        ("Vivaha Saham (Marriage)",  (ve, sa, vp_asc_lon) if is_day else (sa, ve, vp_asc_lon)),
        ("Putra Saham (Children)",   (ju, mo, vp_asc_lon) if is_day else (mo, ju, vp_asc_lon)),
        ("Roga Saham (Health)",      (vp_asc_lon, mo, vp_asc_lon) if is_day else (mo, vp_asc_lon, vp_asc_lon)),
        ("Bandhu Saham (Relatives)", (me, mo, vp_asc_lon) if is_day else (mo, me, vp_asc_lon)),
    ]
    asc_s = int(vp_asc_lon // 30.0)
    out = []
    for nm, (a, b, c_pt) in defs:
        lon = _calc(a, b, c_pt)
        s_i = int(lon // 30.0)
        out.append({
            "name": nm, "longitude": round(lon, 4), "formatted": sign_dms_str(lon),
            "sign": SIGNS[s_i], "lord": SIGN_LORDS[s_i],
            "house": ((s_i - asc_s) % 12) + 1,
        })
    return out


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
            # Exact relative velocity check handles Direct+Direct, Direct+Retro, AND Double-Retrograde!
            # Gap g = d2 - d1; d(g)/dt = v2 - v1. Distance |g| shrinks (applying/Ithasala) iff g * (v1 - v2) > 0.
            def _eff_spd(pl_name: str) -> float:
                sp = vp_planets[pl_name].get("speed")
                if sp is not None:
                    return float(sp)
                nom = 1.0 / TAJAKA_SPEED_RANK[pl_name]
                return -nom if vp_planets[pl_name].get("retrograde") else nom

            v1, v2 = _eff_spd(p1), _eff_spd(p2)
            if abs(v1) >= abs(v2):
                fast, slow, df, ds, vf, vs = p1, p2, d1, d2, v1, v2
            else:
                fast, slow, df, ds, vf, vs = p2, p1, d2, d1, v2, v1

            gap = ds - df
            if abs(gap) < 1e-6:
                applying = True  # Exact perfected Muthasila / Ithasala
            else:
                applying = (gap * (vf - vs)) > 0.0

            f_tag = f"{fast}(R)" if vp_planets[fast].get("retrograde") else fast
            s_tag = f"{slow}(R)" if vp_planets[slow].get("retrograde") else slow
            yogas.append({
                "name": "Ithasala Yoga" if applying else "Eesarpha Yoga",
                "planets": [fast, slow], "orb_diff": round(diff, 2),
                "description": (
                    f"Applying Tajaka aspect ({f_tag} {df:.1f}° -> {s_tag} {ds:.1f}°; orb {orb:.1f}°): favors fruition of connected houses."
                    if applying else
                    f"Separating Tajaka aspect ({f_tag} {df:.1f}° away from {s_tag} {ds:.1f}°; orb {orb:.1f}°): waning momentum or past opportunity."
                ),
            })
    return yogas[:12]


def compute_mudda_dasa(vp_dt: datetime.datetime, natal_moon_lon: float, years_elapsed: int) -> list:
    """Compute Mudda Dasa (Varsha Vimshottari) verbatim per PVR Ch. 30.3 (p. 400)."""
    nak_span = 360.0 / 27.0
    lon = norm360(natal_moon_lon)
    natal_nak = min(26, max(0, int(lon // nak_span)))
    traversed = max(0.0, min(1.0 - 1e-12, (lon - natal_nak * nak_span) / nak_span))
    remaining = 1.0 - traversed
    start_idx = ((natal_nak + max(0, years_elapsed)) % 27) % 9

    year_len = 365.2425
    horizon = vp_dt + datetime.timedelta(days=year_len)
    cursor = vp_dt
    periods = []
    total_slots = 10 if traversed > 1e-6 else 9

    for i in range(total_slots):
        lord, vyrs = VIMSHOTTARI_ORDER[(start_idx + i) % 9]
        full_days = (vyrs / 120.0) * year_len
        if i == 0:
            days = full_days * remaining
        elif i == 9:
            days = max(0.0, (horizon - cursor).total_seconds() / 86400.0)
        else:
            days = full_days
        end = min(cursor + datetime.timedelta(days=days), horizon)
        eff_days = (end - cursor).total_seconds() / 86400.0
        if eff_days > 0.05:
            periods.append({
                "lord": lord,
                "days": round(eff_days, 1),
                "start": cursor.strftime("%Y-%m-%d"),
                "end": end.strftime("%Y-%m-%d"),
            })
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
    ephemeris_backend: str = "builtin",
) -> dict:
    if target_year is None:
        now = datetime.datetime.now()
        bday_this = datetime.datetime(now.year, birth_dt.month, min(birth_dt.day, 28))
        target_year = now.year if now >= bday_this else (now.year - 1)
    years_elapsed = max(0, target_year - birth_dt.year)
    vp_dt = find_solar_return_dt(birth_dt, natal_sun_lon, target_year, tz_offset, ayanamsa_mode, ephemeris_backend=ephemeris_backend)
    vp_jd = datetime_to_jd(vp_dt, tz_offset)
    ep_vp = resolve_ephemeris(
        vp_jd, latitude, longitude, ayanamsa_mode=ayanamsa_mode,
        true_node=true_node, include_asc=True, backend=ephemeris_backend,
    )
    vp_planets, vp_ayan, vp_asc = ep_vp["planets"], ep_vp["ayanamsa"], ep_vp["ascendant"]
    vp_sr, vp_ss = compute_sunrise_sunset(vp_dt.year, vp_dt.month, vp_dt.day, latitude, longitude, tz_offset)
    is_day = vp_sr <= vp_dt < vp_ss

    vp_asc_sign = vp_asc["sign_index"]
    muntha_sign = (natal_asc_sign + years_elapsed) % 12
    muntha_lord = SIGN_LORDS[muntha_sign]
    pvb = compute_panchavargeeya_bala(vp_planets)
    harsha = compute_harsha_bala(vp_asc_sign, vp_planets, is_day)

    candidates = [
        ("Muntha Lord", muntha_lord),
        ("Birth Lagna Lord", SIGN_LORDS[natal_asc_sign]),
        ("Varsha Lagna Lord", SIGN_LORDS[vp_asc_sign]),
        ("Tri-Rasi Lord", TRIRAASI_DAY[vp_asc_sign] if is_day else TRIRAASI_NIGHT[vp_asc_sign]),
        ("Din-Ratri Lord", SIGN_LORDS[vp_planets["Sun"]["sign_index"]] if is_day else SIGN_LORDS[vp_planets["Moon"]["sign_index"]]),
    ]
    benefic_asp = {3, 5, 9, 11}
    any_asp = {1, 3, 4, 5, 7, 9, 10, 11}
    ben_cands = [(pvb[pl]["total"], pl) for _, pl in candidates if (((vp_planets[pl]["sign_index"] - vp_asc_sign) % 12) + 1) in benefic_asp]
    any_cands = [(pvb[pl]["total"], pl) for _, pl in candidates if (((vp_planets[pl]["sign_index"] - vp_asc_sign) % 12) + 1) in any_asp]
    if ben_cands:
        varsheshwara = max(ben_cands)[1]
    elif any_cands:
        varsheshwara = max(any_cands)[1]
    else:
        varsheshwara = max(candidates, key=lambda x: pvb[x[1]]["total"])[1]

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
        "ephemeris_backend_used": ep_vp["backend_used"],
        "varsha_lagna": {"sign": SIGNS[vp_asc_sign], "sign_index": vp_asc_sign, "formatted": sign_dms_str(vp_asc["longitude"]), "lord": SIGN_LORDS[vp_asc_sign]},
        "muntha": {"sign": SIGNS[muntha_sign], "sign_index": muntha_sign, "house": ((muntha_sign - vp_asc_sign) % 12) + 1, "lord": muntha_lord},
        "varsheshwara": varsheshwara,
        "panchadhikari": [{"role": r, "planet": pl, "pvb": pvb[pl]["total"], "harsha": harsha[pl]["total"]} for r, pl in candidates],
        "panchavargeeya_bala": pvb,
        "harsha_bala": harsha,
        "planets": vp_table,
        "sahams": compute_sahams(vp_asc["longitude"], vp_planets, is_day),
        "tajaka_yogas": detect_tajaka_yogas(vp_asc_sign, vp_planets),
        "mudda_dasa": compute_mudda_dasa(vp_dt, natal_moon_lon, years_elapsed),
        "patyayini_dasa": compute_patyayini_dasa(vp_dt, vp_asc["longitude"], vp_planets),
    }
