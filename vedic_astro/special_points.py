"""
Special Lagnas, Upagrahas, Kalavelas (Gulika/Mandi), Chara Karakas (Jaimini/Parasara),
and Arudha Padas (AL, UL, A2..A11).
Based on BPHS Ch. 3, 25, 29, 32 and P.V.R. Narasimha Rao Ch. 6, 8, 9.
"""

import datetime
from .swisseph_bridge import resolve_ephemeris
from .constants import (
    SIGNS, SIGN_LORDS, SIGN_CO_LORDS, PLANETS_7, PLANETS_9,
    PLANET_EXALTATION, PLANET_OWN_SIGNS, NAISARGIKA_BALA,
)
from .ephemeris import norm360, compute_ascendant_and_mc, datetime_to_jd


def compute_upagrahas(sun_lon: float) -> dict:
    """5 Sun-based Upagrahas (BPHS Ch. 3 v.61-65)."""
    dhooma = norm360(sun_lon + 133.0 + 20.0 / 60.0)
    vyatipata = norm360(360.0 - dhooma)
    parivesha = norm360(vyatipata + 180.0)
    indrachapa = norm360(360.0 - parivesha)
    upaketu = norm360(indrachapa + 16.0 + 40.0 / 60.0)
    return {
        "Dhooma":     {"longitude": dhooma,     "sign_index": int(dhooma // 30)},
        "Vyatipata":  {"longitude": vyatipata,  "sign_index": int(vyatipata // 30)},
        "Parivesha":  {"longitude": parivesha,  "sign_index": int(parivesha // 30)},
        "Indrachapa": {"longitude": indrachapa, "sign_index": int(indrachapa // 30)},
        "Upaketu":    {"longitude": upaketu,    "sign_index": int(upaketu // 30)},
    }


def compute_upagraha_afflictions(upagrahas: dict, asc_sign: int, planets: dict) -> list:
    """
    Non-Luminous Upagraha Afflictions (BPHS Vol. 1 Ch. 3 v.65, p. 44):
      - Conjunction of Dhooma..Upaketu with Sun -> dynasty decline;
      - With Moon -> wisdom/mind affliction;
      - With Ascendant -> longevity affliction.
    """
    hits = []
    sun_s = planets["Sun"]["sign_index"]
    moon_s = planets["Moon"]["sign_index"]
    for uname in ("Dhooma", "Vyatipata", "Parivesha", "Indrachapa", "Upaketu"):
        if uname not in upagrahas:
            continue
        us = upagrahas[uname]["sign_index"]
        if us == sun_s:
            hits.append({"upagraha": uname, "target": "Sun", "sign": SIGNS[us],
                         "effect": "Dynasty/progeny strain (BPHS Ch. 3 v.65)"})
        if us == moon_s:
            hits.append({"upagraha": uname, "target": "Moon", "sign": SIGNS[us],
                         "effect": "Wisdom/mind affliction (BPHS Ch. 3 v.65)"})
        if us == asc_sign:
            hits.append({"upagraha": uname, "target": "Ascendant", "sign": SIGNS[us],
                         "effect": "Longevity/vitality affliction (BPHS Ch. 3 v.65)"})
    return hits


def compute_gulika_mandi(
    dt_local: datetime.datetime,
    sunrise_dt: datetime.datetime,
    sunset_dt: datetime.datetime,
    lat_deg: float,
    lon_deg: float,
    tz_offset_hours: float,
    ayanamsa_mode: str = "lahiri",
    vedic_sunrise_dt: datetime.datetime = None,
    vedic_sunset_dt: datetime.datetime = None,
    next_sunrise_dt: datetime.datetime = None,
) -> dict:
    """
    Compute Gulika (Saturn's portion start) and Mandi (middle/end convention) per BPHS Ch. 3.
    Divides day (vedic_sunrise -> vedic_sunset) or night (vedic_sunset -> next_sunrise) into 8 equal segments.
    Saturn's segment index (1..8) by weekday (Sun=0..Sat=6):
      Day:   Sun:7, Mon:6, Tue:5, Wed:4, Thu:3, Fri:2, Sat:1
      Night: Sun:3, Mon:2, Tue:1, Wed:7, Thu:6, Fri:5, Sat:4
    """
    if vedic_sunrise_dt is not None and vedic_sunset_dt is not None:
        v_sr = vedic_sunrise_dt
        v_ss = vedic_sunset_dt
        nxt_sr = next_sunrise_dt if next_sunrise_dt is not None else (v_sr + datetime.timedelta(days=1))
    else:
        if dt_local < sunrise_dt:
            v_sr = sunrise_dt - datetime.timedelta(days=1)
            v_ss = sunset_dt - datetime.timedelta(days=1)
            nxt_sr = sunrise_dt
        else:
            v_sr = sunrise_dt
            v_ss = sunset_dt
            nxt_sr = sunrise_dt + datetime.timedelta(days=1)

    is_day = v_sr <= dt_local < v_ss
    vedic_date = v_sr.date()
    # Python weekday: Mon=0..Sun=6 -> convert to Sun=0..Sat=6
    sun_wd = (vedic_date.weekday() + 1) % 7

    day_portions = [7, 6, 5, 4, 3, 2, 1]
    night_portions = [3, 2, 1, 7, 6, 5, 4]

    if is_day:
        start_base = v_sr
        span_sec = max(60.0, (v_ss - v_sr).total_seconds())
        portion = day_portions[sun_wd]
    else:
        start_base = v_ss
        span_sec = max(60.0, (nxt_sr - v_ss).total_seconds())
        portion = night_portions[sun_wd]

    seg_sec = span_sec / 8.0
    # Gulika = rising lagna at start of Saturn's portion; Mandi = middle of Saturn's portion
    gulika_dt = start_base + datetime.timedelta(seconds=(portion - 1) * seg_sec)
    mandi_dt = start_base + datetime.timedelta(seconds=(portion - 0.5) * seg_sec)

    g_asc = compute_ascendant_and_mc(datetime_to_jd(gulika_dt, tz_offset_hours), lat_deg, lon_deg, ayanamsa_mode)
    m_asc = compute_ascendant_and_mc(datetime_to_jd(mandi_dt, tz_offset_hours), lat_deg, lon_deg, ayanamsa_mode)
    return {
        "Gulika": {"longitude": g_asc["longitude"], "sign_index": g_asc["sign_index"], "time": gulika_dt.strftime("%H:%M:%S")},
        "Mandi":  {"longitude": m_asc["longitude"], "sign_index": m_asc["sign_index"], "time": mandi_dt.strftime("%H:%M:%S")},
    }


def compute_special_lagnas(
    dt_local: datetime.datetime,
    vedic_sunrise_dt: datetime.datetime,
    asc_lon: float,
    sun_lon_sunrise: float,
    moon_lon: float,
) -> dict:
    """
    Compute Bhava Lagna (BL), Hora Lagna (HL), Ghati Lagna (GL), and Sree Lagna (SL).
    (BPHS Ch. 5 & P.V.R. Narasimha Rao Ch. 6).
    `vedic_sunrise_dt` is the exact sunrise starting the Vedic day (yesterday's sunrise if born before dawn).
    """
    elapsed_min = (dt_local - vedic_sunrise_dt).total_seconds() / 60.0
    if elapsed_min < 0:
        elapsed_min += 1440.0
    ghatis = elapsed_min / 24.0  # 1 Ghati = 24 minutes

    # Bhava Lagna: moves 1 sign (30 deg) every 5 ghatis (2 hours) => 6 deg/ghati
    bl = norm360(sun_lon_sunrise + ghatis * 6.0)
    # Hora Lagna: moves 1 sign (30 deg) every 2.5 ghatis (1 hour) => 12 deg/ghati
    hl = norm360(sun_lon_sunrise + ghatis * 12.0)
    # Ghati Lagna: moves 1 sign (30 deg) every 1 ghati (24 min) => 30 deg/ghati
    gl = norm360(sun_lon_sunrise + ghatis * 30.0)
    # Sree Lagna: Asc + (fraction of Moon's Nakshatra traversed * 360)
    nak_span = 360.0 / 27.0
    moon_frac = (norm360(moon_lon) % nak_span) / nak_span
    sl = norm360(asc_lon + moon_frac * 360.0)

    return {
        "Bhava Lagna": {"longitude": bl, "sign_index": int(bl // 30), "sign": SIGNS[int(bl // 30)]},
        "Hora Lagna":  {"longitude": hl, "sign_index": int(hl // 30), "sign": SIGNS[int(hl // 30)]},
        "Ghati Lagna": {"longitude": gl, "sign_index": int(gl // 30), "sign": SIGNS[int(gl // 30)]},
        "Sree Lagna":  {"longitude": sl, "sign_index": int(sl // 30), "sign": SIGNS[int(sl // 30)]},
    }


def compute_chara_karakas(planets: dict, scheme: int = 8) -> list:
    """
    Compute Chara Karakas (BPHS Ch. 32: 8-karaka scheme including Rahu measured backwards 30 - deg;
    or 7-karaka scheme for Sun..Saturn).
    """
    labels_8 = [
        ("AK", "Atmakaraka", "Self, Soul, King of Chart"),
        ("AmK", "Amatyakaraka", "Career, Minister, Advisors"),
        ("BK", "Bhratrikaraka", "Siblings, Guru, Courage"),
        ("MK", "Matrikaraka", "Mother, Education, Home"),
        ("PiK", "Pitrikaraka", "Father, Authority, Ancestors"),
        ("PK", "Putrakaraka", "Children, Creativity, Disciples"),
        ("GK", "Gnatikaraka", "Rivals, Diseases, Struggles"),
        ("DK", "Darakaraka", "Spouse, Marriage, Partnerships"),
    ]
    labels_7 = [labels_8[0], labels_8[1], labels_8[2], labels_8[3], labels_8[5], labels_8[6], labels_8[7]]

    candidates = []
    for p in PLANETS_7:
        candidates.append((planets[p]["degree_in_sign"], p))
    if scheme == 8:
        rahu_adv = 30.0 - planets["Rahu"]["degree_in_sign"]
        candidates.append((rahu_adv, "Rahu"))

    candidates.sort(key=lambda x: (round(x[0], 6), NAISARGIKA_BALA.get(x[1], 0.0)), reverse=True)
    labels = labels_8 if scheme == 8 else labels_7

    out = []
    for (adv, pname), (code, full, desc) in zip(candidates, labels):
        out.append({
            "code": code,
            "name": full,
            "planet": pname,
            "advancement_deg": round(adv, 4),
            "sign": SIGNS[planets[pname]["sign_index"]],
            "meaning": desc,
        })
    return out


def stronger_co_lord(sign_idx: int, planets: dict) -> str:
    """
    Determine stronger co-lord for Scorpio (Mars/Ketu) or Aquarius (Saturn/Rahu)
    per Jaimini Sutras & P.V.R. Narasimha Rao (Ch. 9 & Ch. 17):
      1. If one co-lord occupies the sign itself and the other does not, choose the one NOT in its own sign.
      2. Planet conjoined with more planets (in its sign) is stronger.
      3. Planet in exaltation / own sign dignity outranks ordinary placement.
      4. Higher degree advancement in sign (measured backwards 30 - deg for Rahu/Ketu).
    """
    if sign_idx not in SIGN_CO_LORDS:
        return SIGN_LORDS[sign_idx]
    p1, p2 = SIGN_CO_LORDS[sign_idx]
    s1 = planets[p1]["sign_index"]
    s2 = planets[p2]["sign_index"]

    # Rule 1: One in own sign_idx, the other outside -> pick the outside co-lord
    if (s1 == sign_idx) != (s2 == sign_idx):
        return p2 if s1 == sign_idx else p1

    # Rule 2: More conjoined planets
    c1 = sum(1 for p in PLANETS_9 if planets[p]["sign_index"] == s1)
    c2 = sum(1 for p in PLANETS_9 if planets[p]["sign_index"] == s2)
    if c1 != c2:
        return p1 if c1 > c2 else p2

    # Rule 3: Exaltation > Own Sign > Other (BPHS Ch. 46 v.164)
    def _dig_rank(pl: str, s_i: int) -> int:
        if PLANET_EXALTATION.get(pl, (-1, 0))[0] == s_i:
            return 2
        if s_i in PLANET_OWN_SIGNS.get(pl, []):
            return 1
        return 0

    r1, r2 = _dig_rank(p1, s1), _dig_rank(p2, s2)
    if r1 != r2:
        return p1 if r1 > r2 else p2

    # Rule 4: Sign Modality Strength (BPHS Vol. 2 Ch. 46 v.162-163): Dual(2) > Fixed(1) > Movable(0)
    mod1, mod2 = (s1 % 3), (s2 % 3)
    if mod1 != mod2:
        return p1 if mod1 > mod2 else p2

    # Rule 5: Degree advancement (PVR Ch. 15 p.203: nodes move backwards: 30 - deg)
    adv1 = 30.0 - planets[p1]["degree_in_sign"] if p1 in ("Rahu", "Ketu") else planets[p1]["degree_in_sign"]
    adv2 = 30.0 - planets[p2]["degree_in_sign"] if p2 in ("Rahu", "Ketu") else planets[p2]["degree_in_sign"]
    return p1 if adv1 >= adv2 else p2


# Backward-compatible alias
_stronger_co_lord = stronger_co_lord


def compute_arudha_padas(asc_sign: int, planets: dict) -> dict:
    """
    Compute all 12 Bhava Arudha Padas (AL, A2..A11, UL) with standard BPHS Ch. 29 exceptions:
    If pada falls in 1st or 7th from the house itself, shift 10 signs forward (i.e. +9 index).
    """
    names = {1: "AL", 12: "UL"}
    padas = {}
    for h in range(1, 13):
        h_sign = (asc_sign + h - 1) % 12
        lord = stronger_co_lord(h_sign, planets)
        l_sign = planets[lord]["sign_index"]
        dist = (l_sign - h_sign) % 12
        arudha = (l_sign + dist) % 12
        rel = (arudha - h_sign) % 12
        if rel == 0 or rel == 6:
            arudha = (arudha + 9) % 12
        code = names.get(h, f"A{h}")
        padas[code] = {
            "house": h,
            "lord": lord,
            "sign_index": arudha,
            "sign": SIGNS[arudha],
            "house_from_lagna": ((arudha - asc_sign) % 12) + 1,
        }
    return padas


def compute_all_kalavelas(
    dt_local: datetime.datetime, sunrise_dt: datetime.datetime, sunset_dt: datetime.datetime,
    lat_deg: float, lon_deg: float, tz_offset_hours: float, ayanamsa_mode: str = "lahiri",
    vedic_sunrise_dt: datetime.datetime = None, vedic_sunset_dt: datetime.datetime = None,
    next_sunrise_dt: datetime.datetime = None,
    ephemeris_backend: str = "builtin",
    kalavela_school: str = "standard",
) -> dict:
    """
    Compute all 5 BPHS Ch. 3 v.66-69 Kalavelas (Kala [Sun], Mrityu [Mars], Ardhaprahara [Mercury],
    Yamaghantaka [Jupiter], Gulika/Mandi [Saturn]).
    """
    if vedic_sunrise_dt is not None and vedic_sunset_dt is not None:
        v_sr, v_ss = vedic_sunrise_dt, vedic_sunset_dt
        nxt_sr = next_sunrise_dt if next_sunrise_dt is not None else (v_sr + datetime.timedelta(days=1))
    else:
        if dt_local < sunrise_dt:
            v_sr, v_ss, nxt_sr = sunrise_dt - datetime.timedelta(days=1), sunset_dt - datetime.timedelta(days=1), sunrise_dt
        else:
            v_sr, v_ss, nxt_sr = sunrise_dt, sunset_dt, sunrise_dt + datetime.timedelta(days=1)

    is_day = v_sr <= dt_local < v_ss
    sun_wd = (v_sr.date().weekday() + 1) % 7  # 0=Sun..6=Sat
    # Starting weekday planet for 1st of 8 parts: Day = sun_wd, Night = (sun_wd + 4) % 7 (5th weekday lord)
    start_pl = sun_wd if is_day else (sun_wd + 4) % 7
    # Weekday sequence indices: Sun=0, Moon=1, Mars=2, Mercury=3, Jupiter=4, Venus=5, Saturn=6
    kalavela_targets = [
        ("Kala", 0), ("Mrityu", 2), ("Ardhaprahara", 3), ("Yamaghantaka", 4), ("Gulika", 6),
    ]
    start_base = v_sr if is_day else v_ss
    span_sec = max(60.0, ((v_ss - v_sr) if is_day else (nxt_sr - v_ss)).total_seconds())
    seg_sec = span_sec / 8.0

    out = {}
    def _asc_at(dt_val):
        jd_k = datetime_to_jd(dt_val, tz_offset_hours)
        if ephemeris_backend == "swisseph_wasm":
            return resolve_ephemeris(jd_k, lat_deg, lon_deg, ayanamsa_mode=ayanamsa_mode, include_asc=True, backend="auto")["ascendant"]
        return compute_ascendant_and_mc(jd_k, lat_deg, lon_deg, ayanamsa_mode)

    ksch = (kalavela_school or "standard").strip().lower()
    for kname, target_idx in kalavela_targets:
        portion = ((target_idx - start_pl) % 7) + 1
        if ksch == "pvr":
            # PVR Ch. 4.3: Kala/Mrityu/Ardhaprahara/Yamaghantaka/Gulika at middle of segment; Mandi at beginning
            kdt = start_base + datetime.timedelta(seconds=(portion - 0.5) * seg_sec)
            kasc = _asc_at(kdt)
            out[kname] = {"longitude": kasc["longitude"], "sign_index": kasc["sign_index"], "sign": SIGNS[kasc["sign_index"]], "time": kdt.strftime("%H:%M:%S")}
            if kname == "Gulika":
                mdt = start_base + datetime.timedelta(seconds=(portion - 1.0) * seg_sec)
                masc = _asc_at(mdt)
                out["Mandi"] = {"longitude": masc["longitude"], "sign_index": masc["sign_index"], "sign": SIGNS[masc["sign_index"]], "time": mdt.strftime("%H:%M:%S")}
        else:
            # 'standard' (Uttara Kalamrita/Kerala: Gulika=start, Mandi=mid) or 'bphs_equated' (BPHS Ch.3 v.66-70 & Phaladeepika Ch.25: Gulika=Mandi=start)
            kdt = start_base + datetime.timedelta(seconds=(portion - 1.0) * seg_sec)
            kasc = _asc_at(kdt)
            out[kname] = {"longitude": kasc["longitude"], "sign_index": kasc["sign_index"], "sign": SIGNS[kasc["sign_index"]], "time": kdt.strftime("%H:%M:%S")}
            if kname == "Gulika":
                if ksch == "bphs_equated":
                    out["Mandi"] = dict(out["Gulika"])
                else:
                    mdt = start_base + datetime.timedelta(seconds=(portion - 0.5) * seg_sec)
                    masc = _asc_at(mdt)
                    out["Mandi"] = {"longitude": masc["longitude"], "sign_index": masc["sign_index"], "sign": SIGNS[masc["sign_index"]], "time": mdt.strftime("%H:%M:%S")}
    return out


def compute_extended_special_lagnas(
    dt_local: datetime.datetime, vedic_sunrise_dt: datetime.datetime,
    asc_lon: float, sun_lon_sunrise: float, moon_lon: float, planets: dict,
) -> dict:
    """
    Compute Bhava, Hora, Ghati, Sree, PLUS Pranapada (BPHS Ch. 3 v.71-74),
    Indu Lagna (wealth — Uttara Kalamrita), and Varnada Lagna (BPHS Ch. 5).
    """
    base = compute_special_lagnas(dt_local, vedic_sunrise_dt, asc_lon, sun_lon_sunrise, moon_lon)

    # 1. Pranapada Lagna (BPHS Ch. 3 v.71-74): vighatis / 15 signs added to Sun (movable: Sun, fixed: Sun+9th, dual: Sun+5th)
    elapsed_min = (dt_local - vedic_sunrise_dt).total_seconds() / 60.0
    if elapsed_min < 0:
        elapsed_min += 1440.0
    vighatis = elapsed_min * 2.5  # 1 min = 2.5 vighatis
    # BPHS Vol. 1 Ch. 3 v.71-74 (p. 47): Pranapada adds (vighatis / 15) signs to NATAL Sun longitude
    natal_sun_lon = planets["Sun"]["longitude"]
    sun_s = int(norm360(natal_sun_lon) // 30.0)
    sun_mod = sun_s % 3
    base_sun = natal_sun_lon if sun_mod == 0 else (norm360(natal_sun_lon + 240.0) if sun_mod == 1 else norm360(natal_sun_lon + 120.0))
    pp_lon = norm360(base_sun + (vighatis / 15.0) * 30.0)
    pp_s = int(pp_lon // 30)
    pp_h = ((pp_s - int(norm360(asc_lon) // 30)) % 12) + 1
    pp_ausp = pp_h in (2, 4, 5, 9, 10, 11)
    base["Pranapada"] = {
        "longitude": pp_lon, "sign_index": pp_s, "sign": SIGNS[pp_s], "house": pp_h, "auspicious_birth": pp_ausp,
        "verdict": "Auspicious (H2/4/5/9/10/11 — BPHS Ch. 3 v.74)" if pp_ausp else "Challenging / Karmic (H1/3/6/7/8/12 — BPHS Ch. 3 v.74)",
    }

    # 2. Indu Lagna (Wealth): Kala values of 9th lords from Lagna & Moon summed mod 12 counted from Moon
    kalas = {"Sun": 30, "Moon": 16, "Mars": 6, "Mercury": 8, "Jupiter": 10, "Venus": 12, "Saturn": 1}
    asc_s = int(norm360(asc_lon) // 30.0)
    moon_s = int(norm360(moon_lon) // 30.0)
    k_sum = kalas[SIGN_LORDS[(asc_s + 8) % 12]] + kalas[SIGN_LORDS[(moon_s + 8) % 12]]
    rem = k_sum % 12
    if rem == 0:
        rem = 12
    indu_s = (moon_s + rem - 1) % 12
    base["Indu Lagna"] = {"longitude": indu_s * 30.0 + 15.0, "sign_index": indu_s, "sign": SIGNS[indu_s]}

    # 3. Varnada Lagna (BPHS Ch. 5 / PVR Ch. 5.5)
    hl_s = base["Hora Lagna"]["sign_index"]
    def _vcount(s_idx: int) -> int:
        return (s_idx + 1) if (s_idx % 2 == 0) else (12 - s_idx)
    c1, c2 = _vcount(asc_s), _vcount(hl_s)
    same_parity = ((asc_s % 2) == (hl_s % 2))
    v_val = (c1 + c2) if same_parity else abs(c1 - c2)
    if v_val == 0:
        v_val = 12
    v_val = ((v_val - 1) % 12) + 1
    vl_s = (v_val - 1) if (asc_s % 2 == 0) else (12 - v_val) % 12
    base["Varnada Lagna"] = {"longitude": vl_s * 30.0 + 15.0, "sign_index": vl_s, "sign": SIGNS[vl_s]}
    return base


def compute_karakamsa_analysis(chara_karakas: list, vargas: dict, planets: dict) -> dict:
    """
    Compute Karakamsa (Navamsa sign of Atmakaraka, BPHS Vol. 1 Ch. 33) and Ishta Devata
    (12th house from Karakamsa in D-9 — strongest occupant or 12th lord).
    """
    ak = chara_karakas[0]["planet"]
    d9_planets = vargas["D-9"]["planets"]
    kk_sign = d9_planets[ak]
    h12_sign = (kk_sign + 11) % 12
    occ_12 = [p for p in PLANETS_9 if d9_planets[p] == h12_sign]
    ishta_planet = occ_12[0] if occ_12 else SIGN_LORDS[h12_sign]

    deity_map = {
        "Sun": "Lord Shiva / Lord Rama / Surya",
        "Moon": "Goddess Parvati / Gauri / Krishna",
        "Mars": "Lord Hanuman / Skanda (Kartikeya) / Narasimha",
        "Mercury": "Lord Vishnu / Sri Krishna",
        "Jupiter": "Lord Vishnu (Vamana / Trivikrama) / Sri Brihaspati",
        "Venus": "Goddess Mahalakshmi / Devi Parvati",
        "Saturn": "Lord Vishnu (Kurma) / Lord Shiva / Shani",
        "Rahu": "Goddess Durga / Varaha",
        "Ketu": "Lord Ganesha / Matsya",
    }
    occ_kk = [p for p in PLANETS_9 if d9_planets[p] == kk_sign]
    return {
        "atmakaraka": ak,
        "karakamsa_sign_index": kk_sign,
        "karakamsa_sign": SIGNS[kk_sign],
        "planets_in_karakamsa_d9": occ_kk,
        "twelfth_from_karakamsa": SIGNS[h12_sign],
        "planets_in_12th_d9": occ_12,
        "ishta_devata": {
            "planet": ishta_planet,
            "deity": deity_map.get(ishta_planet, "Lord Vishnu"),
            "basis": f"Occupant of 12th from Karakamsa ({SIGNS[h12_sign]}) in D-9" if occ_12 else f"Lord of 12th from Karakamsa ({SIGNS[h12_sign]}) in D-9",
        },
    }
