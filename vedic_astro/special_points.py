"""
Special Lagnas, Upagrahas, Kalavelas (Gulika/Mandi), Chara Karakas (Jaimini/Parasara),
and Arudha Padas (AL, UL, A2..A11).
Based on BPHS Ch. 3, 25, 29, 32 and P.V.R. Narasimha Rao Ch. 6, 8, 9.
"""

import datetime
from .constants import (
    SIGNS, SIGN_LORDS, SIGN_CO_LORDS, PLANETS_7, PLANETS_9,
    PLANET_EXALTATION, PLANET_OWN_SIGNS,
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

    candidates.sort(key=lambda x: x[0], reverse=True)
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
