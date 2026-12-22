"""
Vedic Dasa Systems:
  - Vimshottari Dasa (120 years from birth: Mahadasa, Antardasa, Pratyantardasa - BPHS Ch. 46)
  - Ashtottari Dasa (108 years, 8 planets - BPHS Ch. 46 / PVR Ch. 17 Table 39)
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


def compute_chara_dasa(birth_dt: datetime.datetime, asc_sign: int, planets: dict, year_days: float = 365.2425, mode: str = "parasara") -> dict:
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
        # Parasara (BPHS Ch. 46 v.165): Exaltation +1, Debilitation -1; K.N. Rao mode omits ±1
        if (mode or "parasara").strip().lower() != "knrao":
            if PLANET_EXALTATION.get(lord, (-1, 0))[0] == l_sign:
                yrs = min(12, yrs + 1)
            elif PLANET_DEBILITATION.get(lord, (-1, 0))[0] == l_sign:
                yrs = max(1, yrs - 1)

        st = cursor
        en = _add_years(st, yrs, year_days)
        # Chara Antardasas (12 equal sub-periods of `yrs` months each, BPHS Ch. 51)
        ad_step = 1 if s in odd_footed else -1
        ad_cursor = st
        ad_months_days = (yrs / 12.0) * year_days
        chara_ads = []
        for k in range(1, 13):
            ad_s = (s + k * ad_step) % 12
            ad_en = ad_cursor + datetime.timedelta(days=ad_months_days)
            chara_ads.append({
                "sign": SIGNS[ad_s],
                "start": ad_cursor.strftime("%Y-%m-%d"),
                "end": ad_en.strftime("%Y-%m-%d"),
            })
            ad_cursor = ad_en

        periods.append({
            "sign": SIGNS[s],
            "sign_index": s,
            "lord": lord,
            "years": yrs,
            "cycle": 1,
            "start": st.strftime("%Y-%m-%d"),
            "end": en.strftime("%Y-%m-%d"),
            "antardasas": chara_ads,
        })
        cursor = en

    # 2nd cycle (PVR Ch. 18 p. 235): duration = 12 - cycle1_years (capped at 120y paramayush)
    first_cycle_total = sum(p["years"] for p in periods)
    horizon_dt = _add_years(birth_dt, 120.0, year_days)
    second_cycle = []
    for p1 in list(periods):
        if cursor >= horizon_dt:
            break
        yrs2 = 12 - p1["years"]
        if yrs2 <= 0:
            continue
        st = cursor
        en = min(_add_years(st, yrs2, year_days), horizon_dt)
        eff_y = round((en - st).total_seconds() / (86400.0 * year_days), 2)
        second_cycle.append({
            "sign": p1["sign"],
            "sign_index": p1["sign_index"],
            "lord": p1["lord"],
            "years": eff_y,
            "cycle": 2,
            "start": st.strftime("%Y-%m-%d"),
            "end": en.strftime("%Y-%m-%d"),
        })
        cursor = en

    return {
        "system": "Chara Dasa (K.N. Rao)" if (mode or "parasara").strip().lower() == "knrao" else "Chara Dasa (BPHS / Parasari)",
        "mode": "knrao" if (mode or "parasara").strip().lower() == "knrao" else "parasara",
        "direction": "Direct" if step == 1 else "Reverse",
        "first_cycle_years": first_cycle_total,
        "periods": periods,
        "second_cycle": second_cycle,
    }


# ---------------------------------------------------------------------------
# Ashtottari Dasa (108 Years, 8 Planets — BPHS Vol. 2 Ch. 46 & PVR Ch. 17 Table 39)
# ---------------------------------------------------------------------------
# Exact arcs starting from Ardra (66°40' = 200/3 deg):
# (planet, years, start_deg_from_ardra, arc_len_deg)
ASHTOTTARI_ORDER = [
    ("Sun",     6,  53.0 + 1.0 / 3.0),   # Ardra, Punarvasu, Pushya, Ashlesha (66°40' - 120°00')
    ("Moon",    15, 40.0),               # Magha, P.Phalguni, U.Phalguni      (120°00' - 160°00')
    ("Mars",    8,  53.0 + 1.0 / 3.0),   # Hasta, Chitra, Swati, Vishakha     (160°00' - 213°20')
    ("Mercury", 17, 40.0),               # Anuradha, Jyeshtha, Mula           (213°20' - 253°20')
    ("Saturn",  10, 40.0),               # P.Ashadha, U.Ashadha, Shravana     (253°20' - 293°20')
    ("Jupiter", 19, 40.0),               # Dhanishtha, Shatabhisha, P.Bhadra  (293°20' - 333°20')
    ("Rahu",    12, 53.0 + 1.0 / 3.0),   # U.Bhadra, Revati, Ashwini, Bharani (333°20' - 26°40')
    ("Venus",   21, 40.0),               # Krittika, Rohini, Mrigashira       (26°40'  - 66°40')
]


def check_ashtottari_applicability(asc_sign: int, planets: dict, panchanga: dict) -> dict:
    """
    Check classical BPHS Ch. 46 applicability conditions for Ashtottari Dasa:
      1. Rahu in Kendra (4, 7, 10) or Trikona (5, 9) from Lagna Lord (and NOT in Lagna).
      2. Daytime birth in Krishna Paksha OR Nighttime birth in Shukla Paksha.
    """
    from .constants import SIGN_LORDS
    lag_lord = SIGN_LORDS[asc_sign]
    rahu_s = planets["Rahu"]["sign_index"]
    ll_s = planets[lag_lord]["sign_index"]
    rahu_from_ll = ((rahu_s - ll_s) % 12) + 1
    cond_rahu = (rahu_s != asc_sign) and (rahu_from_ll in (4, 5, 7, 9, 10))

    paksha = panchanga["tithi"]["paksha"]
    is_day = panchanga["is_day_birth"]
    cond_paksha = (is_day and "Krishna" in paksha) or ((not is_day) and "Shukla" in paksha)

    reasons = []
    if cond_rahu:
        reasons.append(f"Rahu is in H{rahu_from_ll} from Lagna lord ({lag_lord}) and outside Lagna")
    if cond_paksha:
        reasons.append(f"{'Day' if is_day else 'Night'} birth during {paksha}")

    return {
        "applicable": cond_rahu or cond_paksha,
        "rahu_condition": cond_rahu,
        "paksha_condition": cond_paksha,
        "reasons": reasons,
    }


def compute_ashtottari_dasa(
    birth_dt: datetime.datetime,
    moon_lon: float,
    year_days: float = 365.2425,
    applicability: dict = None,
) -> dict:
    """
    Compute full 108-year Ashtottari Mahadasa & Antardasa timeline from birth
    (BPHS Vol. 2 Ch. 46 & P.V.R. Narasimha Rao Ch. 17 Table 39).
    """
    ardra_start = 66.0 + 2.0 / 3.0  # 66°40'
    offset_from_ardra = norm360(moon_lon - ardra_start)

    acc = 0.0
    start_idx = 0
    traversed_frac = 0.0
    for idx, (lord, yrs, span) in enumerate(ASHTOTTARI_ORDER):
        if offset_from_ardra < acc + span or idx == len(ASHTOTTARI_ORDER) - 1:
            start_idx = idx
            traversed_frac = max(0.0, min(1.0 - 1e-12, (offset_from_ardra - acc) / span))
            break
        acc += span

    first_lord, first_yrs, _ = ASHTOTTARI_ORDER[start_idx]
    balance_years = first_yrs * (1.0 - traversed_frac)
    md_cursor = _add_years(birth_dt, -(first_yrs * traversed_frac), year_days)
    horizon_dt = _add_years(birth_dt, 108.0, year_days)
    total_slots = 9 if traversed_frac > 1e-6 else 8

    mahadasas = []
    for i in range(total_slots):
        idx = (start_idx + i) % 8
        md_lord, md_yrs, _ = ASHTOTTARI_ORDER[idx]
        md_start = md_cursor
        md_end_full = _add_years(md_start, md_yrs, year_days)
        md_end = min(md_end_full, horizon_dt) if i == 8 else md_end_full

        antardasas = []
        ad_cursor = md_start
        for j in range(8):
            ad_idx = (idx + j) % 8
            ad_lord, ad_base_yrs, _ = ASHTOTTARI_ORDER[ad_idx]
            ad_yrs = (md_yrs * ad_base_yrs) / 108.0
            ad_start = ad_cursor
            ad_end_full = _add_years(ad_start, ad_yrs, year_days)
            ad_end = min(ad_end_full, md_end)
            if ad_end > birth_dt and ad_start < md_end:
                eff_s = max(ad_start, birth_dt)
                eff_y = (ad_end - eff_s).total_seconds() / (86400.0 * year_days)
                antardasas.append({
                    "lord": ad_lord,
                    "start": eff_s.strftime("%Y-%m-%d"),
                    "end": ad_end.strftime("%Y-%m-%d"),
                    "start_dt": eff_s,
                    "end_dt": ad_end,
                    "years": round(eff_y, 4),
                })
            ad_cursor = ad_end_full

        eff_md_s = max(md_start, birth_dt)
        eff_md_y = (md_end - eff_md_s).total_seconds() / (86400.0 * year_days)
        mahadasas.append({
            "lord": md_lord,
            "full_years": md_yrs,
            "effective_years": round(eff_md_y, 4),
            "is_remainder": (i == 8),
            "start": eff_md_s.strftime("%Y-%m-%d"),
            "end": md_end.strftime("%Y-%m-%d"),
            "start_dt": eff_md_s,
            "end_dt": md_end,
            "antardasas": antardasas,
        })
        md_cursor = md_end_full

    return {
        "system": "Ashtottari Dasa (108 years)",
        "birth_balance_lord": first_lord,
        "birth_balance_years": round(balance_years, 4),
        "span_start": birth_dt.strftime("%Y-%m-%d"),
        "span_end": horizon_dt.strftime("%Y-%m-%d"),
        "applicability": applicability or {"applicable": True, "reasons": []},
        "mahadasas": mahadasas,
    }


# ---------------------------------------------------------------------------
# Conditional Nakshatra Dasas (BPHS Vol. 2 Ch. 46)
# ---------------------------------------------------------------------------

def _calc_nak_dasa_cycle(birth_dt: datetime.datetime, moon_lon: float, start_nak_0: int, order: list, year_days: float = 365.2425) -> dict:
    nak_span = 360.0 / 27.0
    lon = norm360(moon_lon)
    nak_idx = min(26, max(0, int(lon // nak_span)))
    traversed = max(0.0, min(1.0 - 1e-12, (lon - nak_idx * nak_span) / nak_span))
    n = len(order)
    pos = (nak_idx - start_nak_0) % n
    first_lord, first_yrs = order[pos]
    cursor = _add_years(birth_dt, -(first_yrs * traversed), year_days)
    periods = []
    for i in range(n):
        lord, yrs = order[(pos + i) % n]
        en = _add_years(cursor, yrs, year_days)
        periods.append({"lord": lord, "years": yrs, "start": max(cursor, birth_dt).strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d")})
        cursor = en
    return {"balance_lord": first_lord, "balance_years": round(first_yrs * (1.0 - traversed), 2), "periods": periods}


def compute_conditional_nakshatra_dasas(
    birth_dt: datetime.datetime, asc_sign: int, asc_lon: float,
    planets: dict, panchanga: dict, vargas: dict, year_days: float = 365.2425,
) -> list:
    """Evaluate applicability & compute active BPHS Ch. 46 conditional Nakshatra Dasas."""
    from .constants import SIGN_LORDS
    moon_lon = planets["Moon"]["longitude"]
    l1 = SIGN_LORDS[asc_sign]
    l7 = SIGN_LORDS[(asc_sign + 6) % 12]
    l10 = SIGN_LORDS[(asc_sign + 9) % 12]
    h1_l = planets[l1]["house"]
    h7_l = planets[l7]["house"]
    h10_l = planets[l10]["house"]
    is_day = panchanga["is_day_birth"]
    paksha = panchanga["tithi"]["paksha"]
    d2_asc = vargas["D-2"]["asc_sign"]  # 3=Cancer(Moon Hora), 4=Leo(Sun Hora)

    specs = [
        (
            "Shodasottari Dasa (116y)",
            ("Krishna" in paksha and d2_asc == 3) or ("Shukla" in paksha and d2_asc == 4),
            "Krishna Paksha in Moon Hora OR Shukla Paksha in Sun Hora",
            7, [("Sun",11),("Mars",12),("Jupiter",13),("Saturn",14),("Ketu",15),("Moon",16),("Mercury",17),("Venus",18)],
        ),
        (
            "Dwisaptatisama Dasa (72y)",
            (h1_l == 7) or (h7_l == 1),
            "Lagna lord in 7th house OR 7th lord in Lagna",
            18, [("Sun",9),("Moon",9),("Mars",9),("Mercury",9),("Jupiter",9),("Venus",9),("Saturn",9),("Rahu",9)],
        ),
        (
            "Chaturashitisama Dasa (84y)",
            (h10_l == 10),
            "10th lord placed in the 10th house",
            14, [("Sun",12),("Moon",12),("Mars",12),("Mercury",12),("Jupiter",12),("Venus",12),("Saturn",12)],
        ),
        (
            "Shattrimshatsama Dasa (36y)",
            (is_day and planets["Sun"]["sign_index"] == asc_sign) or ((not is_day) and planets["Moon"]["sign_index"] == asc_sign),
            "Day birth with Sun in Lagna OR Night birth with Moon in Lagna",
            21, [("Moon",1),("Sun",2),("Jupiter",3),("Mars",4),("Mercury",5),("Saturn",6),("Venus",7),("Rahu",8)],
        ),
        (
            "Satabdika Dasa (100y)",
            (vargas["D-1"]["asc_sign"] == vargas["D-9"]["asc_sign"]),
            "Vargottama Lagna (same Lagna in D-1 and D-9)",
            26, [("Sun",5),("Moon",5),("Venus",10),("Mercury",10),("Jupiter",20),("Mars",20),("Saturn",30)],
        ),
    ]
    out = []
    for name, applicable, cond, start_n, order in specs:
        res = _calc_nak_dasa_cycle(birth_dt, moon_lon, start_n, order, year_days)
        out.append({"name": name, "applicable": applicable, "condition": cond, **res})
    return out
