"""
Vedic Dasa Systems:
  - Vimshottari Dasa (120 years from birth: Mahadasa, Antardasa, Pratyantardasa - BPHS Ch. 46)
  - Yogini Dasa (36 years, 8 Yoginis - BPHS Ch. 46)
  - Parasari/Jaimini Chara Dasa (Rasi Dasa - BPHS Ch. 46 / PVR Narasimha Rao Ch. 17)
"""

import datetime
from .constants import (
    SIGNS, VIMSHOTTARI_ORDER, PLANET_EXALTATION, PLANET_DEBILITATION,
)
from .ephemeris import norm360
from .special_points import stronger_co_lord


def _add_years(dt: datetime.datetime, years: float, year_days: float = 365.2425) -> datetime.datetime:
    return dt + datetime.timedelta(days=years * year_days)


def compute_vimshottari(
    birth_dt: datetime.datetime,
    moon_lon: float,
    year_days: float = 365.2425,
    include_pratyantardasa: bool = False,
) -> dict:
    """
    Compute full 120-year Vimshottari Mahadasa & Antardasa (and optional Pratyantardasa)
    timeline covering the complete 120 years from birth.
    """
    nak_span = 360.0 / 27.0
    moon_lon = norm360(moon_lon)
    nak_idx = min(26, max(0, int(moon_lon // nak_span)))
    traversed_frac = max(0.0, min(1.0 - 1e-12, (moon_lon - nak_idx * nak_span) / nak_span))
    remaining_frac = 1.0 - traversed_frac

    start_idx = nak_idx % 9
    first_lord, first_years = VIMSHOTTARI_ORDER[start_idx]
    balance_years = first_years * remaining_frac

    # Exact theoretical start of the birth Mahadasa (prior to birth) & 120-year horizon
    md_cursor = _add_years(birth_dt, -(first_years - balance_years), year_days)
    horizon_dt = _add_years(birth_dt, 120.0, year_days)
    mahadasas = []

    # 10th wrapping remainder Mahadasa completes the exact 120-year window from birth
    total_slots = 10 if traversed_frac > 1e-6 else 9

    for i in range(total_slots):
        idx = (start_idx + i) % 9
        md_lord, md_yrs = VIMSHOTTARI_ORDER[idx]
        md_start = md_cursor
        md_end_full = _add_years(md_start, md_yrs, year_days)
        md_end = min(md_end_full, horizon_dt) if i == 9 else md_end_full

        antardasas = []
        ad_cursor = md_start
        for j in range(9):
            ad_idx = (idx + j) % 9
            ad_lord, ad_base_yrs = VIMSHOTTARI_ORDER[ad_idx]
            ad_yrs = (md_yrs * ad_base_yrs) / 120.0
            ad_start = ad_cursor
            ad_end_full = _add_years(ad_start, ad_yrs, year_days)
            ad_end = min(ad_end_full, md_end)

            if ad_end > birth_dt and ad_start < md_end:
                eff_ad_start = max(ad_start, birth_dt)
                eff_ad_yrs = (ad_end - eff_ad_start).total_seconds() / (86400.0 * year_days)
                ad_entry = {
                    "lord": ad_lord,
                    "start": eff_ad_start.strftime("%Y-%m-%d"),
                    "end": ad_end.strftime("%Y-%m-%d"),
                    "start_dt": eff_ad_start,
                    "end_dt": ad_end,
                    "years": round(eff_ad_yrs, 4),
                }

                if include_pratyantardasa:
                    pads = []
                    pad_cursor = ad_start
                    for k in range(9):
                        pad_idx = (ad_idx + k) % 9
                        pad_lord, pad_base_yrs = VIMSHOTTARI_ORDER[pad_idx]
                        pad_yrs = (ad_yrs * pad_base_yrs) / 120.0
                        pad_start = pad_cursor
                        pad_end = min(_add_years(pad_start, pad_yrs, year_days), ad_end)
                        if pad_end > birth_dt and pad_start < ad_end:
                            eff_pad_start = max(pad_start, birth_dt)
                            pads.append({
                                "lord": pad_lord,
                                "start": eff_pad_start.strftime("%Y-%m-%d"),
                                "end": pad_end.strftime("%Y-%m-%d"),
                                "days": round((pad_end - eff_pad_start).total_seconds() / 86400.0, 1),
                            })
                        pad_cursor = _add_years(pad_start, pad_yrs, year_days)
                    ad_entry["pratyantardasas"] = pads

                antardasas.append(ad_entry)
            ad_cursor = ad_end_full

        eff_md_start = max(md_start, birth_dt)
        eff_md_yrs = (md_end - eff_md_start).total_seconds() / (86400.0 * year_days)
        mahadasas.append({
            "lord": md_lord,
            "full_years": md_yrs,
            "effective_years": round(eff_md_yrs, 4),
            "is_remainder": (i == 9),
            "start": eff_md_start.strftime("%Y-%m-%d"),
            "end": md_end.strftime("%Y-%m-%d"),
            "start_dt": eff_md_start,
            "end_dt": md_end,
            "antardasas": antardasas,
        })
        md_cursor = md_end_full

    return {
        "system": "Vimshottari Dasa (120 years)",
        "birth_balance_lord": first_lord,
        "birth_balance_years": round(balance_years, 4),
        "span_start": birth_dt.strftime("%Y-%m-%d"),
        "span_end": horizon_dt.strftime("%Y-%m-%d"),
        "mahadasas": mahadasas,
    }


def find_running_dasa(vimshottari: dict, target_dt: datetime.datetime = None) -> dict:
    """Return the currently running Mahadasa and Antardasa for target_dt (default: now)."""
    if target_dt is None:
        target_dt = datetime.datetime.now()
    for md in vimshottari["mahadasas"]:
        if md["start_dt"] <= target_dt < md["end_dt"]:
            for ad in md["antardasas"]:
                if ad["start_dt"] <= target_dt < ad["end_dt"]:
                    return {
                        "date": target_dt.strftime("%Y-%m-%d"),
                        "mahadasa": md["lord"],
                        "mahadasa_period": f"{md['start']} to {md['end']}",
                        "antardasa": ad["lord"],
                        "antardasa_period": f"{ad['start']} to {ad['end']}",
                    }
    return {
        "date": target_dt.strftime("%Y-%m-%d"),
        "mahadasa": "Outside 120y range",
        "mahadasa_period": f"{vimshottari.get('span_start', '')} to {vimshottari.get('span_end', '')}",
        "antardasa": "",
        "antardasa_period": "",
    }


# Yogini Dasa (36 years, BPHS Ch. 46)
YOGINI_ORDER = [
    ("Mangala",  "Moon",    1),
    ("Pingala",  "Sun",     2),
    ("Dhanya",   "Jupiter", 3),
    ("Bhramari", "Mars",    4),
    ("Bhadrika", "Mercury", 5),
    ("Ulka",     "Saturn",  6),
    ("Siddha",   "Venus",   7),
    ("Sankata",  "Rahu",    8),
]


def compute_yogini_dasa(birth_dt: datetime.datetime, moon_lon: float, cycles: int = 3, year_days: float = 365.2425) -> dict:
    """Compute Yogini Dasa (36-year cycle x 3 = 108 years). Formula: (Nakshatra_1_27 + 3) % 8."""
    nak_span = 360.0 / 27.0
    moon_lon = norm360(moon_lon)
    nak_idx = min(26, max(0, int(moon_lon // nak_span)))  # 0..26
    traversed = max(0.0, min(1.0 - 1e-12, (moon_lon - nak_idx * nak_span) / nak_span))
    remaining = 1.0 - traversed

    # 1-indexed nakshatra: (nak_num + 3) mod 8; 1=Mangala(0)..0=Sankata(7)
    y_num = (nak_idx + 1 + 3) % 8
    start_idx = 7 if y_num == 0 else (y_num - 1)
    first_name, first_planet, first_yrs = YOGINI_ORDER[start_idx]

    cursor = _add_years(birth_dt, -(first_yrs * traversed), year_days)
    periods = []
    for i in range(8 * cycles):
        idx = (start_idx + i) % 8
        yname, ylord, yrs = YOGINI_ORDER[idx]
        st = cursor
        en = _add_years(st, yrs, year_days)
        periods.append({
            "yogini": yname,
            "lord": ylord,
            "years": yrs,
            "start": max(st, birth_dt).strftime("%Y-%m-%d"),
            "end": en.strftime("%Y-%m-%d"),
        })
        cursor = en

    return {
        "system": "Yogini Dasa (36-year cycle)",
        "start_yogini": first_name,
        "balance_years": round(first_yrs * remaining, 4),
        "periods": periods,
    }


def compute_chara_dasa(birth_dt: datetime.datetime, asc_sign: int, planets: dict, year_days: float = 365.2425) -> dict:
    """
    Compute Parasari / Jaimini Chara Dasa (Rasi Dasa, BPHS Ch. 46 / PVR Narasimha Rao Ch. 17).
    Direction is based on 9th sign from Lagna:
      Direct if 9th sign is in {Aries, Taurus, Gemini, Libra, Scorpio, Sagittarius} (Vishamapada);
      Reverse if 9th sign is in {Cancer, Leo, Virgo, Capricorn, Aquarius, Pisces} (Samapada).
    """
    odd_footed = {0, 1, 2, 6, 7, 8}
    ninth_sign = (asc_sign + 8) % 12
    step = 1 if ninth_sign in odd_footed else -1

    cursor = birth_dt
    periods = []
    for i in range(12):
        s = (asc_sign + i * step) % 12
        lord = stronger_co_lord(s, planets)
        l_sign = planets[lord]["sign_index"]
        # Count forward for Vishamapada signs, backward for Samapada signs
        if l_sign == s:
            yrs = 12
        else:
            if s in odd_footed:
                yrs = (l_sign - s) % 12
            else:
                yrs = (s - l_sign) % 12
        # Exaltation +1, Debilitation -1 (BPHS / K.N. Rao)
        if PLANET_EXALTATION.get(lord, (-1, 0))[0] == l_sign:
            yrs = min(12, yrs + 1)
        elif PLANET_DEBILITATION.get(lord, (-1, 0))[0] == l_sign:
            yrs = max(1, yrs - 1)

        st = cursor
        en = _add_years(st, yrs, year_days)
        periods.append({
            "sign": SIGNS[s],
            "sign_index": s,
            "lord": lord,
            "years": yrs,
            "start": st.strftime("%Y-%m-%d"),
            "end": en.strftime("%Y-%m-%d"),
        })
        cursor = en

    return {
        "system": "Chara Dasa (Jaimini / Parasari Rasi Dasa)",
        "direction": "Direct" if step == 1 else "Reverse",
        "periods": periods,
    }
