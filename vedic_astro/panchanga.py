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
) -> dict:
    """Compute all 5 Panchanga limbs + Hora for a given birth moment."""
    # Vedic day (Vara) runs from Sunrise to next Sunrise
    vedic_date = dt_local.date()
    if dt_local < sunrise_dt:
        vedic_date = vedic_date - datetime.timedelta(days=1)
    wd_idx = vedic_date.weekday()  # 0=Mon .. 6=Sun
    vara_name = WEEKDAY_NAMES[wd_idx]
    vara_sanskrit = WEEKDAY_SANSKRIT[wd_idx]
    vara_lord = WEEKDAY_LORDS[wd_idx]

    # Tithi: (Moon - Sun) / 12 deg (1..30)
    diff = norm360(moon_lon - sun_lon)
    tithi_float = diff / 12.0
    tithi_num = int(tithi_float) + 1  # 1..30
    tithi_pct_left = (1.0 - (tithi_float - int(tithi_float))) * 100.0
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
    nak_idx = int(nak_float) % 27
    nak_frac = nak_float - int(nak_float)
    pada = int(nak_frac * 4.0) + 1
    nak_name, nak_lord, nak_deity, nak_guna = NAKSHATRAS[nak_idx]

    # Yoga: (Sun + Moon) / (360/27)
    yoga_float = norm360(sun_lon + moon_lon) / nak_span
    yoga_idx = int(yoga_float) % 27
    yoga_name = PANCHANGA_YOGAS[yoga_idx]

    # Karana: half-tithi (diff / 6 deg, 1..60)
    karana_num = int(diff / 6.0) + 1  # 1..60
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

    # Planetary Hora (1st Hora of day is ruled by Vara lord; 24 equal hours from Sunrise)
    elapsed_sec = (dt_local - sunrise_dt).total_seconds()
    if elapsed_sec < 0:
        elapsed_sec += 86400.0
    hora_index = int(elapsed_sec // 3600.0) % 24
    start_hora_pos = HORA_ORDER.index(vara_lord)
    hora_lord = HORA_ORDER[(start_hora_pos + hora_index) % 7]

    is_day_birth = sunrise_dt <= dt_local < sunset_dt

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
        "hora": {"index": hora_index + 1, "lord": hora_lord},
        "is_day_birth": is_day_birth,
        "sunrise": sunrise_dt.strftime("%H:%M:%S"),
        "sunset": sunset_dt.strftime("%H:%M:%S"),
    }
