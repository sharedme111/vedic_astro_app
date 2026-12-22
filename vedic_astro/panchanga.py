"""
Panchanga (Five Limbs of Vedic Time): Vara, Tithi, Nakshatra, Yoga, Karana, plus Planetary Hora.
Based on BPHS & P.V.R. Narasimha Rao (Vedic Astrology: An Integrated Approach, Ch. 5).
"""

import datetime
from .constants import (
    NAKSHATRAS, TITHI_NAMES, TITHI_LORDS, PANCHANGA_YOGAS,
    KARANA_MOVABLE, WEEKDAY_NAMES, WEEKDAY_SANSKRIT, WEEKDAY_LORDS, HORA_ORDER,
)
from .ephemeris import norm360


def compute_panchanga(
    dt_local: datetime.datetime,
    sunrise_dt: datetime.datetime,
    sunset_dt: datetime.datetime,
    sun_lon: float,
    moon_lon: float,
    vedic_sunrise_dt: datetime.datetime = None,
    vedic_sunset_dt: datetime.datetime = None,
) -> dict:
    """
    Compute all 5 Panchanga limbs + Hora for a given birth moment.
    `sunrise_dt`/`sunset_dt` are the calendar-day sunrise/sunset; if `vedic_sunrise_dt`
    and `vedic_sunset_dt` are provided (for exact before-sunrise Vedic-day boundaries),
    they are used for Vara, Hora, and Day/Night birth determination.
    """
    # Vedic day (Vara) runs from Sunrise to next Sunrise
    if vedic_sunrise_dt is not None:
        v_sr = vedic_sunrise_dt
        v_ss = vedic_sunset_dt if vedic_sunset_dt is not None else sunset_dt
        vedic_date = v_sr.date()
    else:
        vedic_date = dt_local.date()
        if dt_local < sunrise_dt:
            vedic_date = vedic_date - datetime.timedelta(days=1)
            v_sr = sunrise_dt - datetime.timedelta(days=1)
            v_ss = sunset_dt - datetime.timedelta(days=1)
        else:
            v_sr = sunrise_dt
            v_ss = sunset_dt

    wd_idx = vedic_date.weekday()  # 0=Mon .. 6=Sun
    vara_name = WEEKDAY_NAMES[wd_idx]
    vara_sanskrit = WEEKDAY_SANSKRIT[wd_idx]
    vara_lord = WEEKDAY_LORDS[wd_idx]

    # Tithi: (Moon - Sun) / 12 deg (1..30), clamped against float rounding at 360 deg
    diff = norm360(moon_lon - sun_lon)
    tithi_float = diff / 12.0
    tithi_num = min(30, max(1, int(tithi_float) + 1))
    tithi_pct_left = max(0.0, min(100.0, (1.0 - (tithi_float - int(tithi_float))) * 100.0))
    if tithi_num <= 15:
        paksha = "Shukla Paksha"
        tithi_in_paksha = tithi_num
        tithi_name = TITHI_NAMES[tithi_in_paksha - 1]
    else:
        paksha = "Krishna Paksha"
        tithi_in_paksha = tithi_num - 15
        tithi_name = "Amavasya" if tithi_num == 30 else TITHI_NAMES[tithi_in_paksha - 1]
    tithi_lord = "Rahu" if tithi_num == 30 else TITHI_LORDS[tithi_in_paksha - 1]

    # Nakshatra: Moon / (360/27 = 13.333333 deg)
    nak_span = 360.0 / 27.0
    nak_float = norm360(moon_lon) / nak_span
    nak_idx = min(26, max(0, int(nak_float)))
    nak_frac = max(0.0, min(1.0 - 1e-12, nak_float - nak_idx))
    pada = min(4, max(1, int(nak_frac * 4.0) + 1))
    nak_name, nak_lord, nak_deity, nak_guna = NAKSHATRAS[nak_idx]

    # Yoga: (Sun + Moon) / (360/27)
    yoga_float = norm360(sun_lon + moon_lon) / nak_span
    yoga_idx = min(26, max(0, int(yoga_float)))
    yoga_name = PANCHANGA_YOGAS[yoga_idx]

    # Karana: half-tithi (diff / 6 deg, 1..60)
    karana_num = min(60, max(1, int(diff / 6.0) + 1))
    if karana_num == 1:
        karana_name = "Kimstughna"
    elif karana_num == 58:
        karana_name = "Shakuni"
    elif karana_num == 59:
        karana_name = "Chatushpada"
    elif karana_num == 60:
        karana_name = "Naga"
    else:
        karana_name = KARANA_MOVABLE[(karana_num - 2) % 7]

    # Planetary Hora: Equal 60m (Shadbala) + Unequal 12-part Solar Hora (Panchang)
    elapsed_sec = (dt_local - v_sr).total_seconds()
    if elapsed_sec < 0:
        elapsed_sec += 86400.0
    hora_index = int(elapsed_sec // 3600.0) % 24
    start_hora_pos = HORA_ORDER.index(vara_lord)
    hora_lord = HORA_ORDER[(start_hora_pos + hora_index) % 7]

    is_day_birth = v_sr <= dt_local < v_ss
    if is_day_birth:
        day_span = max(60.0, (v_ss - v_sr).total_seconds())
        unequal_idx = min(11, max(0, int((dt_local - v_sr).total_seconds() / (day_span / 12.0))))
    else:
        nxt_sr = v_sr + datetime.timedelta(days=1)
        night_span = max(60.0, (nxt_sr - v_ss).total_seconds())
        unequal_idx = 12 + min(11, max(0, int((dt_local - v_ss).total_seconds() / (night_span / 12.0))))
    unequal_hora_lord = HORA_ORDER[(start_hora_pos + unequal_idx) % 7]

    return {
        "vara": {"name": vara_name, "sanskrit": vara_sanskrit, "lord": vara_lord},
        "tithi": {
            "number": tithi_num,
            "paksha": paksha,
            "name": f"{paksha.split()[0]} {tithi_name}",
            "lord": tithi_lord,
            "percent_remaining": round(tithi_pct_left, 2),
        },
        "nakshatra": {
            "index": nak_idx + 1,
            "name": nak_name,
            "pada": pada,
            "lord": nak_lord,
            "deity": nak_deity,
            "guna": nak_guna,
            "percent_remaining": round((1.0 - nak_frac) * 100.0, 2),
        },
        "yoga": {"index": yoga_idx + 1, "name": yoga_name},
        "karana": {"number": karana_num, "name": karana_name},
        "hora": {"index": hora_index + 1, "lord": hora_lord, "solar_unequal_index": unequal_idx + 1, "solar_unequal_lord": unequal_hora_lord},
        "is_day_birth": is_day_birth,
        "sunrise": sunrise_dt.strftime("%H:%M:%S"),
        "sunset": sunset_dt.strftime("%H:%M:%S"),
        "vedic_sunrise": v_sr.strftime("%Y-%m-%d %H:%M:%S"),
    }
