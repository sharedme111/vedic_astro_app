"""
Pure-Python Astronomical Ephemeris built from scratch (zero external dependencies).
Computes:
  - Julian Day (UT) & Julian Centuries (T from J2000.0)
  - Ayanamsa (Lahiri / Chitrapaksha, Raman, KP, True Citra)
  - High-precision Tropical & Sidereal (Nirayana) longitudes for:
      Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu
  - Planetary speeds & Retrograde (Vakra) detection
  - Ascendant (Lagna), Midheaven (MC), and Local Sidereal Time
  - Sunrise and Sunset times (NOAA / Meeus solar algorithm)
"""

import math
import datetime

DEG2RAD = math.pi / 180.0
RAD2DEG = 180.0 / math.pi


def norm360(deg: float) -> float:
    """Normalize an angle in degrees to [0, 360)."""
    return deg % 360.0


def norm180(deg: float) -> float:
    """Normalize an angle in degrees to [-180, 180)."""
    x = deg % 360.0
    return x - 360.0 if x >= 180.0 else x


def dms_str(deg: float) -> str:
    """Format degrees as DD°MM'SS"."""
    deg = norm360(deg)
    d = int(deg)
    m_f = (deg - d) * 60.0
    m = int(m_f)
    s = int(round((m_f - m) * 60.0))
    if s == 60:
        s = 0
        m += 1
    if m == 60:
        m = 0
        d = (d + 1) % 360
    return f"{d:02d}°{m:02d}'{s:02d}\""


def sign_dms_str(lon: float, sign_names=None) -> str:
    """Format zodiacal longitude as e.g. '14°18\'22\" Sc' with exact arcsecond carry across sign boundaries."""
    from .constants import SIGN_SHORT
    names = sign_names or SIGN_SHORT
    total_sec = int(round(norm360(lon) * 3600.0)) % (360 * 3600)
    sign_idx = total_sec // (30 * 3600)
    rem = total_sec % (30 * 3600)
    d = rem // 3600
    m = (rem % 3600) // 60
    s = rem % 60
    return f"{d:02d}°{m:02d}'{s:02d}\" {names[sign_idx]}"


def validate_coordinates(lat_deg: float, lon_deg: float):
    """Validate geographic latitude [-90, 90] and longitude [-180, 180]."""
    if not (-90.0 <= lat_deg <= 90.0):
        raise ValueError(f"Latitude must be between -90 and 90 degrees, got {lat_deg}")
    if not (-180.0 <= lon_deg <= 180.0):
        raise ValueError(f"Longitude must be between -180 and 180 degrees, got {lon_deg}")


def julian_day(year: int, month: int, day: int, ut_hours: float = 0.0) -> float:
    """Compute Julian Day Number (UT) for Gregorian/Julian calendar date."""
    y, m = year, month
    if m <= 2:
        y -= 1
        m += 12
    # Gregorian calendar reform: Oct 15, 1582
    is_gregorian = (year, month, day) >= (1582, 10, 15)
    if is_gregorian:
        a = y // 100
        b = 2 - a + (a // 4)
    else:
        b = 0
    jd = int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + day + ut_hours / 24.0 + b - 1524.5
    return jd



def parse_birth_datetime(date_str: str, time_str: str) -> datetime.datetime:
    """
    Parse YYYY-MM-DD and H:M / HH:MM / H:M:S / HH:MM:SS / HH:MM:SS.fff cleanly.
    Raises ValueError with a clear message on invalid date or time.
    """
    d_raw = (date_str or "").strip()
    t_raw = (time_str or "").strip()
    if not d_raw:
        raise ValueError("Birth date is required (YYYY-MM-DD).")
    if not t_raw:
        t_raw = "00:00:00"
    # Strip fractional seconds if browser sends HH:MM:SS.fff
    if "." in t_raw:
        t_raw = t_raw.split(".", 1)[0]
    parts = t_raw.split(":")
    if len(parts) == 2:
        h, m, s = int(parts[0]), int(parts[1]), 0
    elif len(parts) == 3:
        h, m, s = int(parts[0]), int(parts[1]), int(parts[2])
    else:
        raise ValueError(f"Invalid birth time '{time_str}'. Use HH:MM or HH:MM:SS (24-hour).")
    if not (0 <= h <= 23 and 0 <= m <= 59 and 0 <= s <= 59):
        raise ValueError(f"Birth time out of range: '{time_str}'.")
    d_obj = datetime.datetime.strptime(d_raw, "%Y-%m-%d").date()
    return datetime.datetime(d_obj.year, d_obj.month, d_obj.day, h, m, s)


def datetime_to_jd(dt_local: datetime.datetime, tz_offset_hours: float) -> float:
    """Convert local datetime and UTC offset (hours, e.g. +5.5 for IST) to JD (UT)."""
    ut_dt = dt_local - datetime.timedelta(hours=tz_offset_hours)
    ut_hours = ut_dt.hour + ut_dt.minute / 60.0 + (ut_dt.second + ut_dt.microsecond / 1e6) / 3600.0
    return julian_day(ut_dt.year, ut_dt.month, ut_dt.day, ut_hours)


def delta_t_seconds(year_decimal: float) -> float:
    """Approximate Delta-T (TT - UT) in seconds (Espenak & Meeus polynomial)."""
    y = year_decimal
    if 1900 <= y < 2005:
        t = y - 2000.0
        if y >= 1986:
            return 63.86 + 0.3345 * t - 0.060374 * t**2 + 0.0017275 * t**3 + 0.000651814 * t**4 + 0.00002373599 * t**5
        elif y >= 1961:
            t1 = y - 1975.0
            return 45.45 + 1.067 * t1 - (t1**2) / 260.0 - (t1**3) / 718.0
        elif y >= 1941:
            t1 = y - 1950.0
            return 29.07 + 0.407 * t1 - (t1**2) / 233.0 + (t1**3) / 2547.0
        elif y >= 1920:
            t1 = y - 1920.0
            return 21.20 + 0.84493 * t1 - 0.076100 * t1**2 + 0.0020936 * t1**3
        else:
            t1 = y - 1900.0
            return -2.79 + 1.494119 * t1 - 0.0598939 * t1**2 + 0.0061966 * t1**3 - 0.000197 * t1**4
    elif 2005 <= y <= 2050:
        t = y - 2000.0
        return 62.92 + 0.32217 * t + 0.005589 * t**2
    else:
        u = (y - 1820.0) / 100.0
        return -20.0 + 32.0 * u * u


def mean_obliquity(T: float) -> float:
    """Mean obliquity of the ecliptic in degrees (Laskar / IAU)."""
    arcsec = 84381.448 - 46.8150 * T - 0.00059 * T**2 + 0.001813 * T**3
    return arcsec / 3600.0


def nutation_lon_obl(T: float):
    """Nutation in longitude (dpsi) and obliquity (deps) in degrees (Meeus Ch. 22)."""
    omega = norm360(125.04452 - 1934.136261 * T) * DEG2RAD
    L_sun = norm360(280.4665 + 36000.7698 * T) * DEG2RAD
    L_moon = norm360(218.3165 + 481267.8813 * T) * DEG2RAD
    dpsi_arcsec = -17.20 * math.sin(omega) - 1.32 * math.sin(2 * L_sun) - 0.23 * math.sin(2 * L_moon) + 0.21 * math.sin(2 * omega)
    deps_arcsec = 9.20 * math.cos(omega) + 0.57 * math.cos(2 * L_sun) + 0.10 * math.cos(2 * L_moon) - 0.09 * math.cos(2 * omega)
    return dpsi_arcsec / 3600.0, deps_arcsec / 3600.0


def ayanamsa(jd: float, mode: str = "lahiri") -> float:
    """
    Calculate Ayanamsa (precession offset between Tropical and Sidereal zodiac) in degrees.
    Supported modes: 'lahiri' (Chitrapaksha, default), 'raman', 'kp', 'fagan_bradley'.
    """
    T = (jd - 2451545.0) / 36525.0
    dpsi, _ = nutation_lon_obl(T)
    # General precession in longitude (IAU 1976 / Lieske) relative to J2000.0
    # At J2000.0 (2000-01-01 12:00 TT):
    # Official Indian Astronomical Ephemeris / Swiss Ephemeris Lahiri mean ayanamsa at J2000.0 = 23°51'25.5324" = 23.8570923°
    precession_from_j2000 = (5029.0966 * T + 1.11113 * T**2 - 0.000006 * T**3) / 3600.0
    m = mode.lower().strip()
    if m in ("lahiri", "chitrapaksha"):
        return 23.8570923 + precession_from_j2000 + dpsi
    elif m == "raman":
        # B.V. Raman Ayanamsa at J2000.0 ~ 22.4117°
        return 22.4117 + precession_from_j2000
    elif m in ("kp", "krishnamurti"):
        # Krishnamurti Ayanamsa is ~6' less than Lahiri
        return 23.7570 + precession_from_j2000 + dpsi
    elif m in ("fagan", "fagan_bradley"):
        return 24.7364 + precession_from_j2000 + dpsi
    else:
        return 23.8570923 + precession_from_j2000 + dpsi


# ---------------------------------------------------------------------------
# Solar & Lunar Longitudes (Meeus Ch. 25 & Ch. 47)
# ---------------------------------------------------------------------------

def sun_tropical_longitude(T: float):
    """Apparent geocentric tropical longitude of the Sun (degrees) and Earth-Sun distance R (AU)."""
    L0 = norm360(280.46646 + 36000.76983 * T + 0.0003032 * T**2)
    M = norm360(357.52911 + 35999.05029 * T - 0.0001537 * T**2)
    Mr = M * DEG2RAD
    e = 0.016708634 - 0.000042037 * T - 0.0000001267 * T**2
    C = (
        (1.914602 - 0.004817 * T - 0.000014 * T**2) * math.sin(Mr)
        + (0.019993 - 0.000101 * T) * math.sin(2 * Mr)
        + 0.000289 * math.sin(3 * Mr)
    )
    true_lon = L0 + C
    v = (M + C) * DEG2RAD
    R = (1.000001018 * (1 - e * e)) / (1 + e * math.cos(v))
    omega = norm360(125.04 - 1934.136 * T) * DEG2RAD
    apparent_lon = norm360(true_lon - 0.00569 - 0.00478 * math.sin(omega))
    return apparent_lon, R


# Meeus Table 47.A: Periodic terms for Moon's longitude (D, M, M', F, coeff in 0.000001 deg)
_MOON_LON_TERMS = [
    (0, 0, 1, 0, 6288774),
    (2, 0, -1, 0, 1274027),
    (2, 0, 0, 0, 658314),
    (0, 0, 2, 0, 213618),
    (0, 1, 0, 0, -185116),
    (0, 0, 0, 2, -114332),
    (2, 0, -2, 0, 58793),
    (2, -1, -1, 0, 57066),
    (2, 0, 1, 0, 53322),
    (2, -1, 0, 0, 45758),
    (0, 1, -1, 0, -40923),
    (1, 0, 0, 0, -34720),
    (0, 1, 1, 0, -30383),
    (2, 0, 0, -2, 15327),
    (0, 0, 1, 2, -12528),
    (0, 0, 1, -2, 10980),
    (4, 0, -1, 0, 10675),
    (0, 0, 3, 0, 10034),
    (4, 0, -2, 0, 8548),
    (2, 1, -1, 0, -7888),
    (2, 1, 0, 0, -6766),
    (1, 0, -1, 0, -5163),
    (1, 1, 0, 0, 4987),
    (2, -1, 1, 0, 4036),
    (2, 0, 2, 0, 3994),
    (4, 0, 0, 0, 3861),
    (2, 0, -3, 0, 3665),
    (0, 1, -2, 0, -2689),
    (2, 0, -1, 2, -2602),
    (2, -1, -2, 0, 2390),
    (1, 0, 1, 0, -2348),
    (2, -2, 0, 0, 2236),
    (0, 1, 2, 0, -2120),
    (0, 2, 0, 0, -2069),
    (2, -2, -1, 0, 2048),
    (2, 0, 1, -2, -1773),
    (2, 0, 0, 2, -1595),
    (4, -1, -1, 0, 1215),
    (0, 0, 2, 2, -1110),
    (3, 0, -1, 0, -892),
    (2, 1, 1, 0, -810),
    (4, -1, -2, 0, 759),
    (0, 2, -1, 0, -713),
    (2, 2, -1, 0, -700),
    (2, 1, -2, 0, 691),
    (2, -1, 0, -2, 596),
    (4, 0, 1, 0, 549),
    (0, 0, 4, 0, 537),
    (4, -1, 0, 0, 520),
    (1, 0, -2, 0, -487),
    (2, 1, 0, -2, -399),
    (0, 0, 2, -2, -381),
    (1, 1, 1, 0, 351),
    (3, 0, -2, 0, -340),
    (4, 0, -3, 0, 330),
    (2, -1, 2, 0, 327),
    (0, 2, 1, 0, -323),
    (1, 1, -1, 0, 299),
    (2, 0, 3, 0, 294),
]


def moon_tropical_lon_lat(T: float) -> tuple:
    """
    Compute apparent geocentric tropical longitude and ecliptic latitude (beta) of the Moon
    in degrees (Meeus Ch. 47 periodic series: longitude <1', latitude <0.02°).
    """
    Lp = norm360(218.3164477 + 481267.88123421 * T - 0.0015786 * T**2 + T**3 / 538841.0 - T**4 / 65194000.0)
    D  = norm360(297.8501921 + 445267.1114034 * T - 0.0018819 * T**2 + T**3 / 545868.0 - T**4 / 113065000.0)
    M  = norm360(357.5291092 + 35999.0502909 * T - 0.0001536 * T**2 + T**3 / 24490000.0)
    Mp = norm360(134.9633964 + 477198.8675055 * T + 0.0087414 * T**2 + T**3 / 69699.0 - T**4 / 14712000.0)
    F  = norm360(93.2720950  + 483202.0175233 * T - 0.0036539 * T**2 - T**3 / 3526000.0 + T**4 / 863310000.0)
    A1 = norm360(119.75 + 131.849 * T)
    A2 = norm360(53.09 + 479264.290 * T)
    E  = 1.0 - 0.002516 * T - 0.0000074 * T**2

    sum_l = 0.0
    for d_c, m_c, mp_c, f_c, amp in _MOON_LON_TERMS:
        arg = (d_c * D + m_c * M + mp_c * Mp + f_c * F) * DEG2RAD
        term = amp * math.sin(arg)
        if abs(m_c) == 1:
            term *= E
        elif abs(m_c) == 2:
            term *= E * E
        sum_l += term

    sum_l += 3958.0 * math.sin(A1 * DEG2RAD)
    sum_l += 1962.0 * math.sin((Lp - F) * DEG2RAD)
    sum_l += 318.0 * math.sin(A2 * DEG2RAD)

    dpsi, _ = nutation_lon_obl(T)
    lon_deg = norm360(Lp + sum_l / 1e6 + dpsi)

    # Meeus Ch. 47 Table 47.B main Moon ecliptic latitude terms (units of 1e-6 deg)
    _lat_terms = (
        (0, 0,  0,  1,  5128122), (0, 0,  1,  1,   280602), (0, 0,  1, -1,   277693),
        (2, 0,  0, -1,   173237), (2, 0, -1,  1,    55413), (2, 0, -1, -1,    46271),
        (2, 0,  0,  1,    32573), (0, 0,  2,  1,    17198), (2, 0,  1, -1,     9266),
        (0, 0,  2, -1,     8822), (2,-1,  0, -1,     8216), (2, 0, -2, -1,     4324),
        (2, 0,  1,  1,     4200), (2, 1,  0, -1,    -3359), (2,-1, -1,  1,     2463),
    )
    sum_b = 0.0
    for d_c, m_c, mp_c, f_c, amp in _lat_terms:
        arg = (d_c * D + m_c * M + mp_c * Mp + f_c * F) * DEG2RAD
        term = amp * math.sin(arg)
        if abs(m_c) == 1:
            term *= E
        sum_b += term
    lat_deg = sum_b / 1e6
    return lon_deg, lat_deg


def moon_tropical_longitude(T: float) -> float:
    """Compute apparent geocentric tropical longitude of the Moon in degrees (Meeus Ch. 47)."""
    return moon_tropical_lon_lat(T)[0]


def lunar_nodes_tropical(T: float, true_node: bool = False):
    """Tropical longitude of Rahu (ascending node) and Ketu (descending node)."""
    mean_node = norm360(125.0445479 - 1934.1362891 * T + 0.0020754 * T**2 + T**3 / 467441.0 - T**4 / 60616000.0)
    if true_node:
        D = norm360(297.8501921 + 445267.1114034 * T) * DEG2RAD
        M = norm360(357.5291092 + 35999.0502909 * T) * DEG2RAD
        Mp = norm360(134.9633964 + 477198.8675055 * T) * DEG2RAD
        F = norm360(93.2720950 + 483202.0175233 * T) * DEG2RAD
        corr = (
            -1.4979 * math.sin(2 * (D - F))
            - 0.1500 * math.sin(M)
            - 0.1226 * math.sin(2 * D)
            + 0.1176 * math.sin(2 * F)
            - 0.0801 * math.sin(2 * (Mp - F))
        )
        rahu = norm360(mean_node + corr)
    else:
        rahu = mean_node
    dpsi, _ = nutation_lon_obl(T)
    rahu = norm360(rahu + dpsi)
    ketu = norm360(rahu + 180.0)
    return rahu, ketu


# ---------------------------------------------------------------------------
# Planetary Positions via Keplerian Elements (JPL Standish 1800-2050 + Meeus)
# ---------------------------------------------------------------------------
# Format: (a0, a_dot, e0, e_dot, I0, I_dot, L0, L_dot, wbar0, wbar_dot, node0, node_dot)
# Rates are per Julian century T from J2000.0, angles in degrees, a in AU.
_PLANET_ELEMENTS = {
    "Mercury": (
        0.38709927, 0.00000037,
        0.20563593, 0.00001906,
        7.00497902, -0.00594749,
        252.25032350, 149472.67411175,
        77.45779628, 0.16047689,
        48.33076593, -0.12534081,
    ),
    "Venus": (
        0.72333566, 0.00000390,
        0.00677672, -0.00004107,
        3.39467605, -0.00078890,
        181.97909950, 58517.81538729,
        131.60246718, 0.00268329,
        76.67984255, -0.27769418,
    ),
    "Earth": (
        1.00000261, 0.00000562,
        0.01671123, -0.00004392,
        -0.00001531, -0.01294668,
        100.46457166, 35999.37244981,
        102.93768193, 0.32327364,
        0.0, 0.0,
    ),
    "Mars": (
        1.52371034, 0.00001847,
        0.09339410, 0.00007882,
        1.84969142, -0.00813131,
        -4.55343205, 19140.30268499,
        -23.94362959, 0.44441088,
        49.55953891, -0.29257343,
    ),
    "Jupiter": (
        5.20288700, -0.00011607,
        0.04838624, -0.00013253,
        1.30439695, -0.00183714,
        34.39644051, 3034.74612775,
        14.72847983, 0.21252668,
        100.47390909, 0.20469106,
    ),
    "Saturn": (
        9.53667594, -0.00125060,
        0.05386179, -0.00050991,
        2.48599187, 0.00193609,
        49.95424423, 1222.49362201,
        92.59887831, -0.41897216,
        113.66242448, -0.28867794,
    ),
}


def _solve_kepler(M_rad: float, e: float) -> float:
    """Solve Kepler's Equation E - e*sin(E) = M using Newton-Raphson."""
    E = M_rad + e * math.sin(M_rad)
    for _ in range(12):
        dE = (E - e * math.sin(E) - M_rad) / (1.0 - e * math.cos(E))
        E -= dE
        if abs(dE) < 1e-11:
            break
    return E


def planet_mean_sidereal_longitude(planet: str, jd_ut: float, ayanamsa_mode: str = "lahiri") -> float:
    """Compute mean heliocentric sidereal longitude (Madhya Graha) for BPHS Ch. 27 Chesta Kendra."""
    year_dec = 2000.0 + (jd_ut - 2451545.0) / 365.25
    jd_tt = jd_ut + delta_t_seconds(year_dec) / 86400.0
    T = (jd_tt - 2451545.0) / 36525.0
    ayan = ayanamsa(jd_tt, ayanamsa_mode)
    if planet == "Sun":
        L0 = norm360(280.46646 + 36000.76983 * T + 0.0003032 * T**2)
        return norm360(L0 - ayan)
    if planet in _PLANET_ELEMENTS:
        _, _, _, _, _, _, L0, Ld, _, _, _, _ = _PLANET_ELEMENTS[planet]
        prec = (5029.0966 * T + 1.11113 * T**2) / 3600.0
        return norm360(L0 + Ld * T + prec - ayan)
    return 0.0


def _heliocentric_xyz_date(planet: str, T: float, prec_deg: float):
    """
    Compute heliocentric ecliptic rectangular coordinates (x, y, z) in AU in the EQUINOX OF DATE.
    Uses JPL Standish elements for Earth/Mercury/Venus/Mars (precessed from J2000 to date),
    and Paul Schlyter / Meeus Ch. 31 elements + mutual Great Inequality perturbations
    for Jupiter and Saturn (~1 arcminute accuracy across 1900-2100).
    """
    if planet not in ("Jupiter", "Saturn"):
        a0, ad, e0, ed, I0, Id, L0, Ld, wb0, wbd, om0, omd = _PLANET_ELEMENTS[planet]
        a = a0 + ad * T
        e = e0 + ed * T
        inc = (I0 + Id * T) * DEG2RAD
        L = norm360(L0 + Ld * T)
        wbar = norm360(wb0 + wbd * T)
        omega = norm360(om0 + omd * T)
        w = (wbar - omega) * DEG2RAD
        M = norm180(L - wbar)

        E = _solve_kepler(M * DEG2RAD, e)
        xp = a * (math.cos(E) - e)
        yp = a * math.sqrt(1.0 - e * e) * math.sin(E)

        cw, sw = math.cos(w), math.sin(w)
        co, so = math.cos(omega * DEG2RAD), math.sin(omega * DEG2RAD)
        ci, si = math.cos(inc), math.sin(inc)

        x = (cw * co - sw * so * ci) * xp + (-sw * co - cw * so * ci) * yp
        y = (cw * so + sw * co * ci) * xp + (-sw * so + cw * co * ci) * yp
        z = (sw * si) * xp + (cw * si) * yp

        pr = prec_deg * DEG2RAD
        cp, sp = math.cos(pr), math.sin(pr)
        return x * cp - y * sp, x * sp + y * cp, z

    d = T * 36525.0 + 1.5  # days since 2000 Jan 0.0 (JD 2451543.5)
    Mj = norm360(19.8950 + 0.0830853001 * d)
    Ms = norm360(316.9670 + 0.0334442282 * d)
    if planet == "Jupiter":
        N = norm360(100.4542 + 2.76854e-5 * d) * DEG2RAD
        inc = (1.3030 - 1.557e-7 * d) * DEG2RAD
        w = norm360(273.8777 + 1.64505e-5 * d) * DEG2RAD
        a = 5.20256
        e = 0.048498 + 4.469e-9 * d
        M = Mj
    else:
        N = norm360(113.6634 + 2.38980e-5 * d) * DEG2RAD
        inc = (2.4886 - 1.081e-7 * d) * DEG2RAD
        w = norm360(339.3939 + 2.97661e-5 * d) * DEG2RAD
        a = 9.55475
        e = 0.055546 - 9.499e-9 * d
        M = Ms

    E = _solve_kepler(M * DEG2RAD, e)
    xv = a * (math.cos(E) - e)
    yv = a * math.sqrt(1.0 - e * e) * math.sin(E)
    v = math.atan2(yv, xv)
    r = math.sqrt(xv * xv + yv * yv)
    xh = r * (math.cos(N) * math.cos(v + w) - math.sin(N) * math.sin(v + w) * math.cos(inc))
    yh = r * (math.sin(N) * math.cos(v + w) + math.cos(N) * math.sin(v + w) * math.cos(inc))
    zh = r * (math.sin(v + w) * math.sin(inc))
    lon_h = math.atan2(yh, xh)
    lat_h = math.atan2(zh, math.sqrt(xh * xh + yh * yh))

    Mjr = Mj * DEG2RAD
    Msr = Ms * DEG2RAD
    if planet == "Jupiter":
        lon_h += (
            -0.332 * math.sin(2 * Mjr - 5 * Msr - 67.6 * DEG2RAD)
            - 0.056 * math.sin(2 * Mjr - 2 * Msr + 21.0 * DEG2RAD)
            + 0.042 * math.sin(3 * Mjr - 5 * Msr + 21.0 * DEG2RAD)
            - 0.036 * math.sin(Mjr - 2 * Msr)
            + 0.022 * math.cos(Mjr - Msr)
            + 0.023 * math.sin(2 * Mjr - 3 * Msr + 52.0 * DEG2RAD)
            - 0.016 * math.sin(Mjr - 5 * Msr - 69.0 * DEG2RAD)
        ) * DEG2RAD
    else:
        lon_h += (
            +0.812 * math.sin(2 * Mjr - 5 * Msr - 67.6 * DEG2RAD)
            - 0.229 * math.cos(2 * Mjr - 4 * Msr - 2.0 * DEG2RAD)
            + 0.119 * math.sin(Mjr - 2 * Msr - 3.0 * DEG2RAD)
            + 0.046 * math.sin(2 * Mjr - 6 * Msr - 69.0 * DEG2RAD)
            + 0.014 * math.sin(Mjr - 3 * Msr + 32.0 * DEG2RAD)
        ) * DEG2RAD
        lat_h += (
            -0.020 * math.cos(2 * Mjr - 4 * Msr - 2.0 * DEG2RAD)
            + 0.018 * math.sin(2 * Mjr - 6 * Msr - 49.0 * DEG2RAD)
        ) * DEG2RAD

    return (
        r * math.cos(lat_h) * math.cos(lon_h),
        r * math.cos(lat_h) * math.sin(lon_h),
        r * math.sin(lat_h),
    )


def planet_tropical_lon_lat(planet: str, T: float) -> tuple:
    """Compute apparent geocentric tropical (longitude, ecliptic latitude) of Mercury..Saturn in equinox of date."""
    prec = (5029.0966 * T + 1.11113 * T**2) / 3600.0
    xe, ye, ze = _heliocentric_xyz_date("Earth", T, prec)
    xp, yp, zp = _heliocentric_xyz_date(planet, T, prec)
    dx, dy, dz = xp - xe, yp - ye, zp - ze
    dist = math.sqrt(dx * dx + dy * dy + dz * dz)

    tau_days = 0.0057755183 * dist
    T_light = T - tau_days / 36525.0
    prec_l = (5029.0966 * T_light + 1.11113 * T_light**2) / 3600.0
    xp, yp, zp = _heliocentric_xyz_date(planet, T_light, prec_l)
    dx, dy, dz = xp - xe, yp - ye, zp - ze

    lon_date = norm360(math.atan2(dy, dx) * RAD2DEG)
    lat_deg = math.atan2(dz, math.hypot(dx, dy)) * RAD2DEG
    dpsi, _ = nutation_lon_obl(T)
    return norm360(lon_date + dpsi), lat_deg


def planet_tropical_longitude(planet: str, T: float) -> float:
    """Compute apparent geocentric tropical longitude of Mercury..Saturn in equinox of date."""
    return planet_tropical_lon_lat(planet, T)[0]


def saturn_sidereal_longitude(jd_ut: float, ayanamsa_mode: str = "lahiri") -> float:
    """Fast Saturn-only sidereal longitude (no central diff, no other planets) for Sade Sati scans."""
    year_dec = 2000.0 + (jd_ut - 2451545.0) / 365.25
    jd_tt = jd_ut + delta_t_seconds(year_dec) / 86400.0
    T = (jd_tt - 2451545.0) / 36525.0
    trop = planet_tropical_lon_lat("Saturn", T)[0]
    return norm360(trop - ayanamsa(jd_tt, ayanamsa_mode))


def compute_all_planets(jd_ut: float, ayanamsa_mode: str = "lahiri", true_node: bool = False):
    """
    Compute sidereal longitudes, tropical longitudes, daily speeds (deg/day),
    and retrograde flags for all 9 Vedic grahas.
    """
    # Convert JD(UT) to approximate Julian Year for Delta-T
    year_dec = 2000.0 + (jd_ut - 2451545.0) / 365.25
    jd_tt = jd_ut + delta_t_seconds(year_dec) / 86400.0
    T = (jd_tt - 2451545.0) / 36525.0
    ayan = ayanamsa(jd_tt, ayanamsa_mode)

    # Central finite difference (t - 0.05d .. t + 0.05d) for exact stationary-retrograde timing
    half_dt = 0.05
    T_prev = (jd_tt - half_dt - 2451545.0) / 36525.0
    T_next = (jd_tt + half_dt - 2451545.0) / 36525.0
    ayan_prev = ayanamsa(jd_tt - half_dt, ayanamsa_mode)
    ayan_next = ayanamsa(jd_tt + half_dt, ayanamsa_mode)

    def _get_trop(name: str, t_val: float) -> float:
        if name == "Sun":
            return sun_tropical_longitude(t_val)[0]
        elif name == "Moon":
            return moon_tropical_longitude(t_val)
        elif name == "Rahu":
            return lunar_nodes_tropical(t_val, true_node=true_node)[0]
        elif name == "Ketu":
            return lunar_nodes_tropical(t_val, true_node=true_node)[1]
        else:
            return planet_tropical_longitude(name, t_val)

    results = {}
    for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"):
        if p == "Moon":
            trop, lat_deg = moon_tropical_lon_lat(T)
        elif p in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
            trop, lat_deg = planet_tropical_lon_lat(p, T)
        else:
            trop, lat_deg = _get_trop(p, T), 0.0
        trop_prev = _get_trop(p, T_prev)
        trop_next = _get_trop(p, T_next)
        sid = norm360(trop - ayan)
        sid_prev = norm360(trop_prev - ayan_prev)
        sid_next = norm360(trop_next - ayan_next)
        speed = norm180(sid_next - sid_prev) / (2.0 * half_dt)
        is_retro = False if p in ("Sun", "Moon") else (speed < 0.0)
        results[p] = {
            "planet": p,
            "longitude": sid,
            "tropical_longitude": trop,
            "latitude": round(lat_deg, 5),
            "sign_index": int(sid // 30.0),
            "degree_in_sign": sid % 30.0,
            "speed": speed,
            "retrograde": is_retro,
        }
    return results, ayan


# Mean daily sidereal motions (deg/day) for the 8 BPHS Ch. 27 Gati / Cheshta states
_MEAN_DAILY_SPEED = {
    "Sun": 0.9856,
    "Moon": 13.1764,
    "Mars": 0.5240,
    "Mercury": 1.3830,
    "Jupiter": 0.0831,
    "Venus": 1.2000,
    "Saturn": 0.0335,
}


# Exact BPHS Vol. 1 Ch. 27 v.21-23 (pp. 284-285) Virupa allotments for the 8 planetary motions
BPHS_MOTION_VIRUPAS = {
    "Vakra": 60.0, "Anuvakra": 30.0, "Vikala": 15.0, "Manda": 30.0,
    "Mandatara": 15.0, "Sama": 7.5, "Chara": 45.0, "Atichara": 30.0,
}


def classify_planetary_motion(planet: str, speed: float, degree_in_sign: float, retrograde: bool = None) -> dict:
    """
    Classify planetary motion into the 8 classical BPHS Ch. 27 Gati (Cheshta) states:
      Vakra (Retrograde), Anuvakra (Retrograde near previous-sign boundary),
      Vikala (Stationary / Stambha), Mandatara (Very Slow), Manda (Slow),
      Sama (Mean Speed), Chara (Fast), Atichara (Very Fast / Accelerated).
    """
    is_ret = (speed < 0.0) if retrograde is None else bool(retrograde)
    if planet in ("Sun", "Moon"):
        avg = _MEAN_DAILY_SPEED[planet]
        if speed > avg * 1.04:
            st, lbl = "Chara", "Chara (Fast Direct)"
        elif speed < avg * 0.96:
            st, lbl = "Manda", "Manda (Slow Direct)"
        else:
            st, lbl = "Sama", "Sama (Mean Direct)"
        return {"state": st, "label": lbl, "is_stationary": False, "speed_deg_day": round(speed, 5), "bphs_motion_virupas": BPHS_MOTION_VIRUPAS.get(st, 7.5)}

    if planet in ("Rahu", "Ketu"):
        if is_ret:
            return {"state": "Vakra", "label": "Vakra (Retrograde Node)", "is_stationary": abs(speed) < 0.002, "speed_deg_day": round(speed, 5), "bphs_motion_virupas": None}
        return {"state": "Sama", "label": "Direct (True Node)", "is_stationary": abs(speed) < 0.002, "speed_deg_day": round(speed, 5), "bphs_motion_virupas": None}

    avg = _MEAN_DAILY_SPEED.get(planet, 0.5)
    # Near-stationary band (Stambha / Vikala): |speed| <= 6% of mean daily motion
    if abs(speed) <= 0.06 * avg:
        return {"state": "Vikala", "label": "Vikala / Stambha (Stationary)", "is_stationary": True, "speed_deg_day": round(speed, 5), "bphs_motion_virupas": 15.0}
    if is_ret or speed < 0.0:
        if degree_in_sign < 3.0:
            return {"state": "Anuvakra", "label": "Anuvakra (Retro Near Border)", "is_stationary": False, "speed_deg_day": round(speed, 5), "bphs_motion_virupas": 30.0}
        return {"state": "Vakra", "label": "Vakra (Retrograde)", "is_stationary": False, "speed_deg_day": round(speed, 5), "bphs_motion_virupas": 60.0}
    ratio = speed / avg
    if ratio < 0.50:
        st, lbl = "Mandatara", "Mandatara (Very Slow)"
    elif ratio < 0.85:
        st, lbl = "Manda", "Manda (Slow)"
    elif ratio <= 1.15:
        st, lbl = "Sama", "Sama (Mean Speed)"
    elif ratio <= 1.45:
        st, lbl = "Chara", "Chara (Fast)"
    else:
        st, lbl = "Atichara", "Atichara (Very Fast)"
    return {"state": st, "label": lbl, "is_stationary": False, "speed_deg_day": round(speed, 5), "bphs_motion_virupas": BPHS_MOTION_VIRUPAS.get(st, 7.5)}


# ---------------------------------------------------------------------------
# Sidereal Time, Ascendant (Lagna), MC, and Sunrise/Sunset
# ---------------------------------------------------------------------------

def gmst_degrees(jd_ut: float) -> float:
    """Greenwich Mean Sidereal Time in degrees (Meeus Ch. 12)."""
    T = (jd_ut - 2451545.0) / 36525.0
    gmst = (
        280.46061837
        + 360.98564736629 * (jd_ut - 2451545.0)
        + 0.000387933 * T**2
        - (T**3) / 38710000.0
    )
    return norm360(gmst)


def compute_ascendant_and_mc(jd_ut: float, lat_deg: float, lon_deg: float, ayanamsa_mode: str = "lahiri"):
    """
    Compute Sidereal Ascendant (Lagna) and Midheaven (MC) in degrees.
    lat_deg: North positive (+), South negative (-).
    lon_deg: East positive (+), West negative (-).
    """
    validate_coordinates(lat_deg, lon_deg)
    year_dec = 2000.0 + (jd_ut - 2451545.0) / 365.25
    jd_tt = jd_ut + delta_t_seconds(year_dec) / 86400.0
    T = (jd_tt - 2451545.0) / 36525.0

    dpsi, deps = nutation_lon_obl(T)
    eps = (mean_obliquity(T) + deps) * DEG2RAD

    # Apparent Local Sidereal Time (RAMC)
    gast = norm360(gmst_degrees(jd_ut) + dpsi * math.cos(eps))
    lst_deg = norm360(gast + lon_deg)
    ramc = lst_deg * DEG2RAD
    # Guard exact poles (±90 deg) against tan(pi/2) singularity
    phi = max(-89.9999, min(89.9999, lat_deg)) * DEG2RAD

    # Tropical Ascendant:
    # tan(Asc) = cos(RAMC) / (-(sin(RAMC)*cos(eps) + tan(phi)*sin(eps)))
    y = math.cos(ramc)
    x = -(math.sin(ramc) * math.cos(eps) + math.tan(phi) * math.sin(eps))
    asc_trop = norm360(math.atan2(y, x) * RAD2DEG)

    # Tropical Midheaven (MC): tan(MC) = tan(RAMC) / cos(eps)
    mc_trop = norm360(math.atan2(math.sin(ramc), math.cos(ramc) * math.cos(eps)) * RAD2DEG)

    ayan = ayanamsa(jd_tt, ayanamsa_mode)
    asc_sid = norm360(asc_trop - ayan)
    mc_sid = norm360(mc_trop - ayan)

    return {
        "longitude": asc_sid,
        "tropical_longitude": asc_trop,
        "sign_index": int(asc_sid // 30.0),
        "degree_in_sign": asc_sid % 30.0,
        "mc_longitude": mc_sid,
        "lst_hours": lst_deg / 15.0,
        "ayanamsa": ayan,
    }


def compute_sunrise_sunset(
    year: int, month: int, day: int,
    lat_deg: float, lon_deg: float, tz_offset_hours: float
):
    """
    Compute local Sunrise and Sunset datetime objects (standard upper-limb refraction -0.8333 deg)
    using NOAA / Meeus solar equations.
    """
    validate_coordinates(lat_deg, lon_deg)
    jd_noon_ut = julian_day(year, month, day, 12.0 - tz_offset_hours)
    T = (jd_noon_ut - 2451545.0) / 36525.0

    # Solar declination & equation of time (Meeus)
    L0 = norm360(280.46646 + 36000.76983 * T) * DEG2RAD
    M = norm360(357.52911 + 35999.05029 * T) * DEG2RAD
    e = 0.016708634 - 0.000042037 * T
    eps = mean_obliquity(T) * DEG2RAD
    y_var = math.tan(eps / 2.0) ** 2

    eq_time_min = 4.0 * RAD2DEG * (
        y_var * math.sin(2 * L0)
        - 2 * e * math.sin(M)
        + 4 * e * y_var * math.sin(M) * math.cos(2 * L0)
        - 0.5 * y_var * y_var * math.sin(4 * L0)
        - 1.25 * e * e * math.sin(2 * M)
    )

    sun_lon_trop, _ = sun_tropical_longitude(T)
    decl = math.asin(math.sin(eps) * math.sin(sun_lon_trop * DEG2RAD))
    lat_rad = max(-89.9999, min(89.9999, lat_deg)) * DEG2RAD
    zenith = 90.8333 * DEG2RAD  # Upper limb + atmospheric refraction

    cos_ha = (math.cos(zenith) / (math.cos(lat_rad) * math.cos(decl))) - math.tan(lat_rad) * math.tan(decl)
    cos_ha = max(-1.0, min(1.0, cos_ha))
    ha_deg = math.acos(cos_ha) * RAD2DEG

    solar_noon_min = 720.0 - 4.0 * lon_deg - eq_time_min + tz_offset_hours * 60.0
    sunrise_min = solar_noon_min - ha_deg * 4.0
    sunset_min = solar_noon_min + ha_deg * 4.0

    base = datetime.datetime(year, month, day, 0, 0, 0)
    sunrise_dt = base + datetime.timedelta(minutes=sunrise_min)
    sunset_dt = base + datetime.timedelta(minutes=sunset_min)
    return sunrise_dt, sunset_dt
