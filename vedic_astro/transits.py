"""
Vedic Transit (Gochara), Vedha, Ashtakavarga & Kaksha Scoring, Latta, Tara Bala,
and 100-Year Sade Sati & Dhaiya (Small Panoti) Timeline.
Based on PVR Part 3 (Ch. 25-26), Phaladeepika Ch. 23 & 26, and BPHS Vol. 2 Ch. 70.
"""

import copy
import datetime
from functools import lru_cache
from .constants import SIGNS, NAKSHATRAS, PLANETS_7, PLANETS_9
from .ephemeris import datetime_to_jd, compute_all_planets, saturn_sidereal_longitude, norm360, sign_dms_str
from .swisseph_bridge import resolve_ephemeris
from .ashtakavarga import kaksha_lord_for_degree

GOCHARA_VEDHA = {
    "Sun":     {3: 9, 6: 12, 10: 4, 11: 5},
    "Moon":    {1: 5, 3: 9, 6: 12, 7: 2, 10: 4, 11: 8},
    "Mars":    {3: 12, 6: 9, 11: 5},
    "Mercury": {2: 5, 4: 3, 6: 9, 8: 1, 10: 8, 11: 12},
    "Jupiter": {2: 12, 5: 4, 7: 3, 9: 10, 11: 8},
    "Venus":   {1: 8, 2: 7, 3: 1, 4: 10, 5: 9, 8: 5, 9: 11, 11: 6, 12: 3},
    "Saturn":  {3: 12, 6: 9, 11: 5},
    "Rahu":    {3: 12, 6: 9, 10: 4, 11: 5},
    "Ketu":    {3: 12, 6: 9, 10: 4, 11: 5},
}
VEDHA_EXEMPT_PAIRS = {("Sun", "Saturn"), ("Saturn", "Sun"), ("Moon", "Mercury"), ("Mercury", "Moon")}
TARA_NAMES = [
    ("Janma",    "Mixed",     "Self/body sensitivity; avoid high-risk starts"),
    ("Sampat",   "Favorable", "Wealth, gain, and smooth progress"),
    ("Vipat",    "Cautious",  "Obstacles or unexpected delays; stay methodical"),
    ("Kshema",   "Favorable", "Well-being, comfort, and steady support"),
    ("Pratyari", "Cautious",  "Friction or opposition; communicate carefully"),
    ("Sadhaka",  "Favorable", "Achievement, skill, and goal realization"),
    ("Vadha",    "Cautious",  "High stress/drain; avoid rash ventures"),
    ("Mitra",    "Favorable", "Friendly assistance and harmonious alliances"),
    ("Atimitra", "Favorable", "Strongest grace, warmth, and fortunate alignment"),
]


def compute_tara_bala(natal_moon_lon: float, transit_moon_lon: float) -> dict:
    nak_span = 360.0 / 27.0
    n_idx = min(26, max(0, int(norm360(natal_moon_lon) // nak_span)))
    t_idx = min(26, max(0, int(norm360(transit_moon_lon) // nak_span)))
    dist_nak = ((t_idx - n_idx) % 27) + 1
    tara_num = ((dist_nak - 1) % 9) + 1
    tname, tstatus, tdesc = TARA_NAMES[tara_num - 1]
    h_from_moon = ((int(norm360(transit_moon_lon) // 30.0) - int(norm360(natal_moon_lon) // 30.0)) % 12) + 1
    return {
        "tara_number": tara_num, "tara_name": tname, "tara_status": tstatus, "tara_note": tdesc,
        "transit_nakshatra": NAKSHATRAS[t_idx][0],
        "chandra_house": h_from_moon, "chandra_bala_favorable": h_from_moon in (1, 3, 6, 7, 10, 11),
    }


def compute_latta(transit_planets: dict, natal_moon_lon: float, rahu_latta_offset: int = 8) -> list:
    nak_span = 360.0 / 27.0
    janma_nak = min(26, max(0, int(norm360(natal_moon_lon) // nak_span)))
    r_off = 9 if int(rahu_latta_offset) == 9 else 8
    rules = [("Sun", 12, 1), ("Mars", 3, 1), ("Jupiter", 6, 1), ("Saturn", 8, 1),
             ("Mercury", 7, -1), ("Venus", 5, -1), ("Moon", 22, -1), ("Rahu", r_off, -1)]
    out = []
    for p, offset, direction in rules:
        p_nak = min(26, max(0, int(norm360(transit_planets[p]["longitude"]) // nak_span)))
        latta_nak = (p_nak + direction * (offset - 1)) % 27
        out.append({"planet": p, "latta_nakshatra": NAKSHATRAS[latta_nak][0], "hits_janma_nakshatra": (latta_nak == janma_nak)})
    return out


def compute_transits(
    natal_asc_sign: int, natal_planets: dict, ashtakavarga: dict,
    transit_dt: datetime.datetime = None, tz_offset: float = 5.5,
    ayanamsa_mode: str = "lahiri", true_node: bool = False,
    ephemeris_backend: str = "builtin", rahu_latta_offset: int = 8,
) -> dict:
    if transit_dt is None:
        transit_dt = datetime.datetime.now()
    jd = datetime_to_jd(transit_dt, tz_offset)
    ep_tr = resolve_ephemeris(jd, 0.0, 0.0, ayanamsa_mode=ayanamsa_mode, true_node=true_node, include_asc=False, backend=ephemeris_backend)
    tr_planets = ep_tr["planets"]
    natal_moon_sign = natal_planets["Moon"]["sign_index"]
    natal_moon_lon = natal_planets["Moon"]["longitude"]
    nak_span = 360.0 / 27.0
    tr_hm = {p: ((tr_planets[p]["sign_index"] - natal_moon_sign) % 12) + 1 for p in PLANETS_9}

    rows = []
    for p in PLANETS_9:
        tp = tr_planets[p]
        s_idx = tp["sign_index"]
        h_moon, h_lagna = tr_hm[p], ((s_idx - natal_asc_sign) % 12) + 1
        n_idx = min(26, max(0, int(norm360(tp["longitude"]) // nak_span)))
        fav_map = GOCHARA_VEDHA[p]
        is_fav = h_moon in fav_map
        vedha_by = []
        if is_fav:
            vh = fav_map[h_moon]
            for other in PLANETS_9:
                if other != p and (p, other) not in VEDHA_EXEMPT_PAIRS and tr_hm[other] == vh:
                    vedha_by.append(other)
        bav_pts = ashtakavarga["bav"][p][s_idx] if p in PLANETS_7 else None
        kaksha_lord = kaksha_lord_for_degree(tp["degree_in_sign"])
        kaksha_bindu = (
            ashtakavarga["prasthara"][p][kaksha_lord][s_idx]
            if (p in PLANETS_7 and "prasthara" in ashtakavarga and p in ashtakavarga["prasthara"]) else None
        )
        sav_pts = ashtakavarga["sav_by_sign"][s_idx]
        if is_fav and not vedha_by:
            verdict = "Favorable"
        elif is_fav and vedha_by:
            verdict = "Obstructed (Vedha)"
        else:
            verdict = "Challenging" if (bav_pts is not None and bav_pts <= 3) else "Mixed"
        rows.append({
            "planet": p, "sign": SIGNS[s_idx], "sign_index": s_idx,
            "formatted": sign_dms_str(tp["longitude"]), "retrograde": tp["retrograde"],
            "nakshatra": NAKSHATRAS[n_idx][0], "house_from_moon": h_moon, "house_from_lagna": h_lagna,
            "gochara_favorable": is_fav, "vedha_by": vedha_by,
            "bav_bindus": bav_pts, "sav_bindus": sav_pts,
            "kaksha_lord": kaksha_lord, "kaksha_bindu": kaksha_bindu, "verdict": verdict,
        })

    sat_hm = tr_hm["Saturn"]
    ss_map = {
        12: "Sade Sati — Rising Phase (12th from Moon)",
        1:  "Sade Sati — Peak Phase (1st / Janma Shani)",
        2:  "Sade Sati — Setting Phase (2nd from Moon)",
        4:  "Dhaiya / Small Panoti (4th / Kantaka Shani)",
        8:  "Dhaiya / Small Panoti (8th / Ashtama Shani)",
    }
    return {
        "date": transit_dt.strftime("%Y-%m-%d %H:%M"),
        "tz_offset": tz_offset,
        "ephemeris_backend_used": ep_tr["backend_used"],
        "tara_bala": compute_tara_bala(natal_moon_lon, tr_planets["Moon"]["longitude"]),
        "sade_sati_status": ss_map.get(sat_hm, f"Not in Sade Sati or Dhaiya (Saturn in H{sat_hm} from Moon)"),
        "saturn_house_from_moon": sat_hm,
        "jupiter_house_from_moon": tr_hm["Jupiter"],
        "planets": rows,
        "latta": compute_latta(tr_planets, natal_moon_lon, rahu_latta_offset=rahu_latta_offset),
    }


@lru_cache(maxsize=128)
def _cached_sade_sati_timeline(
    start_ymd: tuple, natal_moon_sign: int,
    tz_round: float, ayanamsa_mode: str, years_span: int,
) -> tuple:
    target_map = {
        (natal_moon_sign - 1) % 12: ("Sade Sati", "Rising"),
        natal_moon_sign:            ("Sade Sati", "Peak"),
        (natal_moon_sign + 1) % 12: ("Sade Sati", "Setting"),
        (natal_moon_sign + 3) % 12: ("Dhaiya (Small Panoti)", "4th / Kantaka"),
        (natal_moon_sign + 7) % 12: ("Dhaiya (Small Panoti)", "8th / Ashtama"),
    }

    def _sat_sign(dt_val: datetime.datetime) -> int:
        lon = saturn_sidereal_longitude(datetime_to_jd(dt_val, tz_round), ayanamsa_mode)
        return int(lon // 30.0) % 12

    def _bisect(d1, d2, s1):
        lo, hi = d1, d2
        for _ in range(10):
            mid = lo + (hi - lo) / 2
            if _sat_sign(mid) == s1:
                lo = mid
            else:
                hi = mid
        return hi

    start_dt = datetime.datetime(start_ymd[0], start_ymd[1], start_ymd[2], 12, 0, 0)
    end_dt = start_dt + datetime.timedelta(days=int(years_span * 365.25))
    step = datetime.timedelta(days=15)
    periods, cur = [], start_dt
    prev_s = _sat_sign(cur)
    seg_start = cur if prev_s in target_map else None

    while cur < end_dt:
        nxt = min(cur + step, end_dt)
        ns = _sat_sign(nxt)
        if ns != prev_s:
            cross = _bisect(cur, nxt, prev_s)
            if seg_start is not None and prev_s in target_map:
                kind, phase = target_map[prev_s]
                periods.append({
                    "type": kind, "phase": phase, "saturn_sign": SIGNS[prev_s],
                    "start": seg_start.strftime("%Y-%m-%d"),
                    "end": (cross - datetime.timedelta(days=1)).strftime("%Y-%m-%d"),
                })
            seg_start = cross if ns in target_map else None
            prev_s = ns
        cur = nxt

    if seg_start is not None and prev_s in target_map:
        kind, phase = target_map[prev_s]
        periods.append({
            "type": kind, "phase": phase, "saturn_sign": SIGNS[prev_s],
            "start": seg_start.strftime("%Y-%m-%d"), "end": end_dt.strftime("%Y-%m-%d"),
        })
    return tuple(periods)


def compute_sade_sati_timeline(
    birth_dt: datetime.datetime, natal_moon_sign: int,
    tz_offset: float = 5.5, ayanamsa_mode: str = "lahiri", years_span: int = 100,
) -> list:
    cached = _cached_sade_sati_timeline(
        (birth_dt.year, birth_dt.month, birth_dt.day),
        int(natal_moon_sign) % 12,
        round(float(tz_offset), 2),
        str(ayanamsa_mode or "lahiri").lower(),
        int(years_span),
    )
    return copy.deepcopy(list(cached))
