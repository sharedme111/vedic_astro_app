"""
Brihat Parasara Hora Sastra (BPHS) Vol. 2 (G.S. Kapoor / Ranjan) — Chapters 46 to 51 Engine.

Implements verbatim, unambiguous rules and worked examples from:
  - Ch. 46 (Kala Dasa v.44-49, Chakra Dasa v.50-51, Kalachakra Gati/Deha/Jeeva/House effects v.96-154,
            Sthira Dasa & Brahma Graha v.168-173, Yogardha Dasa v.174, Karaka Dasa v.178,
            Mandooka Dasa v.179-180, Trikona Dasa v.183-184, Lagnadi Rasi Dasa v.188-190,
            Sandhya & Pachaka Dasa v.204-206, Tara Dasa v.207-209)
  - Ch. 47 (Drekkana delivery timing v.3-4 incl. retrograde & Rahu/Ketu reversal)
  - Ch. 48 (House-Lord Dasa tendencies & Kendra-Trikona Dusthana upgrades v.2-20)
  - Ch. 49 (Kalachakra planetary-lord Dasa effects v.1-5)
  - Ch. 50 (Badhaka houses for Movable signs v.20-21, 7 Dasa Quality Classes Sampoorna..Adhama v.78-83,
            Shirshodaya/Ubhayodaya/Prishtodaya delivery timing v.88)
  - Ch. 51 (Rasi Antardasa order + Paka/Bhoga [Dwara/Bahya] Rasis v.7-12,
            Pinda/Amsa/Nisarga Pachaka Antardasa fractions 1, 1/2, 1/3, 1/4, 1/7 v.13-16)
"""

import datetime
from .constants import (
    SIGNS, SIGN_LORDS, SIGN_MODALITIES, SIGN_RISING,
    PLANETS_7, PLANETS_9, VIMSHOTTARI_ORDER,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_OWN_SIGNS,
    NATURAL_FRIENDS, NATURAL_ENEMIES,
)
from .ephemeris import norm360
from .dasas import compute_chara_dasa
from .strengths import planet_dignity, graha_drishti_houses, check_combustion


def _add_years(dt: datetime.datetime, years: float, year_days: float = 365.2425) -> datetime.datetime:
    return dt + datetime.timedelta(days=years * year_days)


def _sthira_years(s_idx: int) -> int:
    """BPHS Ch. 46 v.168: Movable=7, Fixed=8, Dual=9."""
    m = s_idx % 3
    return 7 if m == 0 else (8 if m == 1 else 9)


def _stronger_sign_bphs46(s1: int, s2: int, planets: dict) -> int:
    """BPHS Ch. 46 v.161-163 sign-strength hierarchy: planet count > Dual/Fixed/Movable > natural."""
    c1 = sum(1 for p in PLANETS_9 if planets[p]["sign_index"] == s1)
    c2 = sum(1 for p in PLANETS_9 if planets[p]["sign_index"] == s2)
    if c1 != c2:
        return s1 if c1 > c2 else s2
    # Dual (2) > Fixed (1) > Movable (0)
    if (s1 % 3) != (s2 % 3):
        return s1 if (s1 % 3) > (s2 % 3) else s2
    return s1


# ---------------------------------------------------------------------------
# Chapter 46 — 10 Additional Verbatim Classical Dasa Systems
# ---------------------------------------------------------------------------

def compute_kala_dasa_bphs46(
    birth_dt: datetime.datetime,
    vedic_sunrise_dt: datetime.datetime,
    vedic_sunset_dt: datetime.datetime,
    next_sunrise_dt: datetime.datetime,
    year_days: float = 365.2425,
) -> dict:
    """
    Kala Dasa (BPHS Vol. 2 Ch. 46 v.44-49, pp. 527-528):
      - Morning Sandhya (Khanda): 5 ghatis before to 5 ghatis after sunrise (10 gh).
      - Evening Sandhya (Sudha):  5 ghatis before to 5 ghatis after sunset (10 gh).
      - Day (Poorna/Mugdha): 20 gh between morning & evening Sandhyas; Night: 20 gh between evening & next morning.
      - Sandhya base = (past_ghatis * 4) / 15 years; Day/Night base = (past_ghatis * 2) / 15 years.
      - Planets Sun(1)..Ketu(9) receive base * serial_number years.
    """
    gh_min = 24.0
    sr_minus_5 = vedic_sunrise_dt - datetime.timedelta(minutes=5 * gh_min)
    sr_plus_5  = vedic_sunrise_dt + datetime.timedelta(minutes=5 * gh_min)
    ss_minus_5 = vedic_sunset_dt  - datetime.timedelta(minutes=5 * gh_min)
    ss_plus_5  = vedic_sunset_dt  + datetime.timedelta(minutes=5 * gh_min)
    nsr_minus_5 = next_sunrise_dt - datetime.timedelta(minutes=5 * gh_min)

    if sr_minus_5 <= birth_dt < sr_plus_5:
        seg = "Khanda (Morning Sandhya)"
        past_gh = (birth_dt - sr_minus_5).total_seconds() / (gh_min * 60.0)
        base_yrs = (past_gh * 4.0) / 15.0
    elif sr_plus_5 <= birth_dt < ss_minus_5:
        seg = "Day (Poorna/Mugdha)"
        past_gh = (birth_dt - sr_plus_5).total_seconds() / (gh_min * 60.0)
        base_yrs = (past_gh * 2.0) / 15.0
    elif ss_minus_5 <= birth_dt < ss_plus_5:
        seg = "Sudha (Evening Sandhya)"
        past_gh = (birth_dt - ss_minus_5).total_seconds() / (gh_min * 60.0)
        base_yrs = (past_gh * 4.0) / 15.0
    elif ss_plus_5 <= birth_dt < nsr_minus_5:
        seg = "Night (Mugdha/Poorna)"
        past_gh = (birth_dt - ss_plus_5).total_seconds() / (gh_min * 60.0)
        base_yrs = (past_gh * 2.0) / 15.0
    else:
        seg = "Khanda (Next Morning Sandhya)"
        past_gh = max(0.0, (birth_dt - nsr_minus_5).total_seconds() / (gh_min * 60.0))
        base_yrs = (past_gh * 4.0) / 15.0

    cursor = birth_dt
    periods = []
    for idx, pl in enumerate(PLANETS_9, 1):
        yrs = base_yrs * idx
        en = _add_years(cursor, yrs, year_days)
        periods.append({
            "planet": pl, "multiplier": idx, "years": round(yrs, 4),
            "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d"),
        })
        cursor = en
    return {
        "system": "Kala Dasa (BPHS Ch. 46 v.44-49)",
        "segment": seg,
        "past_ghatis": round(past_gh, 4),
        "base_unit_years": round(base_yrs, 4),
        "periods": periods,
    }


def compute_chakra_dasa_bphs46(
    birth_dt: datetime.datetime, asc_sign: int, planets: dict,
    is_day_birth: bool, in_sandhya: bool = False, year_days: float = 365.2425,
) -> dict:
    """Chakra Dasa (BPHS Vol. 2 Ch. 46 v.50-51, pp. 528-529): 10y/sign zodiacally from Lagna (Night), Lagna Lord's sign (Day), or H2 (Sandhya)."""
    if in_sandhya:
        start_s, basis = (asc_sign + 1) % 12, "Sandhya birth -> 2nd house sign"
    elif is_day_birth:
        l1 = SIGN_LORDS[asc_sign]
        start_s, basis = planets[l1]["sign_index"], f"Day birth -> Lagna lord {l1}'s sign"
    else:
        start_s, basis = asc_sign, "Night birth -> Ascendant sign"
    cursor, periods = birth_dt, []
    for i in range(12):
        s_i = (start_s + i) % 12
        en = _add_years(cursor, 10.0, year_days)
        periods.append({"sign": SIGNS[s_i], "sign_index": s_i, "years": 10, "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d")})
        cursor = en
    return {"system": "Chakra Dasa (BPHS Ch. 46 v.50-51)", "basis": basis, "periods": periods}


def compute_brahma_graha_and_sthira_dasa_bphs46(
    birth_dt: datetime.datetime, asc_sign: int, planets: dict, year_days: float = 365.2425,
) -> dict:
    """
    Brahma Graha & Sthira Dasa (BPHS Vol. 2 Ch. 46 v.168-173, pp. 556-559):
      - Brahma Graha: stronger of Lagna/7th -> among lords of 6th, 8th, 12th from it, those occupying
        odd signs within 6 signs (or 8th lord in 8th); highest degree wins (Rahu = 30 - deg).
      - Sthira Dasa: 7y (Movable), 8y (Fixed), 9y (Dual) from Brahma Graha's sign (odd forward, even reverse).
    """
    anchor_s = _stronger_sign_bphs46(asc_sign, (asc_sign + 6) % 12, planets)
    cand_lords = [SIGN_LORDS[(anchor_s + off) % 12] for off in (5, 7, 11)]  # 6th, 8th, 12th lords
    l8_anc = SIGN_LORDS[(anchor_s + 7) % 12]
    h8_anc = (anchor_s + 7) % 12

    qualified = []
    if planets[l8_anc]["sign_index"] == h8_anc:
        qualified.append(l8_anc)
    for pl in cand_lords:
        ps = planets[pl]["sign_index"]
        # BPHS Vol. 2 Ch. 46 v.171 ('पृष्ठस्थितो') & p. 559: counting BACKWARDS up to 6 signs from anchor_s AND in an odd sign
        d_bwd = (anchor_s - ps) % 12
        if (ps % 2 == 0) and (d_bwd <= 5):
            if pl not in qualified:
                qualified.append(pl)
    if not qualified:
        qualified = list(dict.fromkeys(cand_lords))

    def _adv(pl_n):
        d = planets[pl_n]["longitude"] % 30.0
        return (30.0 - d) if pl_n == "Rahu" else d

    brahma = max(qualified, key=_adv)
    start_s = planets[brahma]["sign_index"]
    step = 1 if (start_s % 2 == 0) else -1
    cursor, periods = birth_dt, []
    for i in range(12):
        s_i = (start_s + step * i) % 12
        yrs = _sthira_years(s_i)
        en = _add_years(cursor, yrs, year_days)
        periods.append({"sign": SIGNS[s_i], "sign_index": s_i, "years": yrs, "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d")})
        cursor = en
    return {
        "system": "Sthira Dasa (BPHS Ch. 46 v.168-173)",
        "brahma_graha": brahma,
        "brahma_sign": SIGNS[start_s],
        "direction": "Forward" if step == 1 else "Reverse",
        "periods": periods,
    }


def compute_yogardha_dasa_bphs46(
    birth_dt: datetime.datetime, asc_sign: int, planets: dict, year_days: float = 365.2425,
) -> dict:
    """Yogardha Dasa (BPHS Vol. 2 Ch. 46 v.174, p. 560): Half of (Chara + Sthira) years from stronger of Lagna/7th."""
    chara = compute_chara_dasa(birth_dt, asc_sign, planets, year_days=year_days, mode="bphs")
    chara_map = {p["sign_index"]: p["years"] for p in chara["periods"]}
    start_s = _stronger_sign_bphs46(asc_sign, (asc_sign + 6) % 12, planets)
    step = 1 if (start_s % 2 == 0) else -1
    cursor, periods = birth_dt, []
    for i in range(12):
        s_i = (start_s + step * i) % 12
        yrs = (chara_map[s_i] + _sthira_years(s_i)) / 2.0
        en = _add_years(cursor, yrs, year_days)
        periods.append({"sign": SIGNS[s_i], "sign_index": s_i, "years": yrs, "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d")})
        cursor = en
    return {"system": "Yogardha Dasa (BPHS Ch. 46 v.174)", "start_sign": SIGNS[start_s], "periods": periods}


def compute_karaka_dasa_bphs46(
    birth_dt: datetime.datetime, asc_sign: int, planets: dict, chara_karakas: list, year_days: float = 365.2425,
) -> dict:
    """Karaka Dasa (BPHS Vol. 2 Ch. 46 v.178, pp. 563-564): AK..DK in order; years = signs from Lagna to Karaka (12 if in Lagna)."""
    cursor, periods = birth_dt, []
    for ck in chara_karakas:
        pl = ck["planet"]
        ps = planets[pl]["sign_index"]
        diff = (ps - asc_sign) % 12
        yrs = 12 if diff == 0 else diff
        en = _add_years(cursor, yrs, year_days)
        periods.append({
            "karaka": ck["code"], "planet": pl, "years": yrs,
            "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d"),
        })
        cursor = en
    return {"system": "Karaka Dasa (BPHS Ch. 46 v.178)", "periods": periods}


def compute_mandooka_dasa_bphs46(
    birth_dt: datetime.datetime, asc_sign: int, planets: dict, year_days: float = 365.2425,
) -> dict:
    """Mandooka / Trikuta Dasa (BPHS Vol. 2 Ch. 46 v.179-180, pp. 564-565): Frog-leap every 3rd sign with Sthira years (7/8/9)."""
    start_s = _stronger_sign_bphs46(asc_sign, (asc_sign + 6) % 12, planets)
    step = 1 if (start_s % 2 == 0) else -1
    seq = [(start_s + step * (base + 3 * k)) % 12 for base in (0, 1, 2) for k in range(4)]
    cursor, periods = birth_dt, []
    for s_i in seq:
        yrs = _sthira_years(s_i)
        en = _add_years(cursor, yrs, year_days)
        periods.append({"sign": SIGNS[s_i], "sign_index": s_i, "years": yrs, "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d")})
        cursor = en
    return {"system": "Mandooka Dasa (BPHS Ch. 46 v.179-180)", "start_sign": SIGNS[start_s], "periods": periods}


def compute_trikona_dasa_bphs46(
    birth_dt: datetime.datetime, asc_sign: int, planets: dict, year_days: float = 365.2425,
) -> dict:
    """Trikona Dasa (BPHS Vol. 2 Ch. 46 v.183-184, pp. 566-567): Strongest of H1/H5/H9 trine jumps with Chara years."""
    trines = [asc_sign, (asc_sign + 4) % 12, (asc_sign + 8) % 12]
    start_s = _stronger_sign_bphs46(_stronger_sign_bphs46(trines[0], trines[1], planets), trines[2], planets)
    step = 1 if (start_s % 2 == 0) else -1
    seq = [(start_s + step * (base + 4 * k)) % 12 for base in range(4) for k in range(3)]
    chara = compute_chara_dasa(birth_dt, asc_sign, planets, year_days=year_days, mode="bphs")
    chara_map = {p["sign_index"]: p["years"] for p in chara["periods"]}
    cursor, periods = birth_dt, []
    for s_i in seq:
        yrs = chara_map[s_i]
        en = _add_years(cursor, yrs, year_days)
        periods.append({"sign": SIGNS[s_i], "sign_index": s_i, "years": yrs, "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d")})
        cursor = en
    return {"system": "Trikona Dasa (BPHS Ch. 46 v.183-184)", "start_sign": SIGNS[start_s], "periods": periods}


def compute_lagnadi_rasi_dasa_bphs46(
    birth_dt: datetime.datetime, asc_lon: float, moon_lon: float, year_days: float = 365.2425,
) -> dict:
    """Lagnadi Rasi Dasa (BPHS Vol. 2 Ch. 46 v.188-190, pp. 569-570): (Bhayat/Bhabhog)*360 + Asc lon -> Sthira years."""
    nak_span = 360.0 / 27.0
    m_lon = norm360(moon_lon)
    nak_frac = (m_lon % nak_span) / nak_span
    seed_lon = norm360(asc_lon + nak_frac * 360.0)
    start_s = int(seed_lon // 30.0)
    rem_frac = (30.0 - (seed_lon % 30.0)) / 30.0
    step = 1 if (start_s % 2 == 0) else -1
    cursor, periods = birth_dt, []
    for i in range(12):
        s_i = (start_s + step * i) % 12
        full_y = _sthira_years(s_i)
        yrs = round(full_y * rem_frac, 4) if i == 0 else full_y
        en = _add_years(cursor, yrs, year_days)
        periods.append({"sign": SIGNS[s_i], "sign_index": s_i, "years": yrs, "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d")})
        cursor = en
    return {"system": "Lagnadi Rasi Dasa (BPHS Ch. 46 v.188-190)", "start_sign": SIGNS[start_s], "periods": periods}


def compute_sandhya_and_pachaka_dasa_bphs46(
    birth_dt: datetime.datetime, asc_sign: int, paramayush: float = 120.0, year_days: float = 365.2425,
) -> dict:
    """
    Sandhya Dasa & Pachaka Dasa (BPHS Vol. 2 Ch. 46 v.204-206, pp. 573-574):
      - Sandhya Dasa = Paramayush / 12 per sign zodiacally from Lagna (10y for 120y).
      - Pachaka sub-periods within each Sandhya sign: 1st = 6/31, next 3 = 3/31 each, remaining 8 = 2/31 each.
    """
    s_yrs = paramayush / 12.0
    p_fracs = [6.0 / 31.0] + [3.0 / 31.0] * 3 + [2.0 / 31.0] * 8
    cursor, periods = birth_dt, []
    for i in range(12):
        s_i = (asc_sign + i) % 12
        en = _add_years(cursor, s_yrs, year_days)
        p_cur, pachakas = cursor, []
        for j, frac in enumerate(p_fracs):
            ps_i = (s_i + j) % 12
            py = s_yrs * frac
            p_en = _add_years(p_cur, py, year_days)
            pachakas.append({"sign": SIGNS[ps_i], "years": round(py, 4), "start": p_cur.strftime("%Y-%m-%d"), "end": p_en.strftime("%Y-%m-%d")})
            p_cur = p_en
        periods.append({"sign": SIGNS[s_i], "years": round(s_yrs, 4), "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d"), "pachakas": pachakas})
        cursor = en
    return {"system": "Sandhya & Pachaka Dasa (BPHS Ch. 46 v.204-206)", "periods": periods}


def compute_tara_dasa_bphs46(
    birth_dt: datetime.datetime, asc_sign: int, planets: dict, shadbala: dict = None, year_days: float = 365.2425,
) -> dict:
    """Tara Dasa (BPHS Vol. 2 Ch. 46 v.207-209, p. 575): Applicable when planet(s) occupy Kendras; Vimsottari spans from strongest Kendra planet."""
    kendra_pls = [p for p in PLANETS_7 if (((planets[p]["sign_index"] - asc_sign) % 12) + 1) in (1, 4, 7, 10)]
    if not kendra_pls:
        return {"system": "Tara Dasa (BPHS Ch. 46 v.207-209)", "applicable": False, "periods": []}
    strongest = max(kendra_pls, key=lambda p: shadbala[p]["total_virupas"] if (shadbala and p in shadbala) else 0.0)
    vim_names = [x[0] for x in VIMSHOTTARI_ORDER]
    start_idx = vim_names.index(strongest)
    taras = ["Janma", "Sampat", "Vipat", "Kshema", "Pratyak", "Sadhaka", "Vadha", "Mitra", "Atimitra"]
    cursor, periods = birth_dt, []
    for i in range(9):
        pl, yrs = VIMSHOTTARI_ORDER[(start_idx + i) % 9]
        en = _add_years(cursor, yrs, year_days)
        periods.append({"planet": pl, "tara": taras[i], "years": yrs, "start": cursor.strftime("%Y-%m-%d"), "end": en.strftime("%Y-%m-%d")})
        cursor = en
    return {"system": "Tara Dasa (BPHS Ch. 46 v.207-209)", "applicable": True, "start_planet": strongest, "periods": periods}


# ---------------------------------------------------------------------------
# Chapters 46 (v.96–154) & 49 — Kalachakra Effects (Deha/Jeeva, Gati, Amsa, Lords)
# ---------------------------------------------------------------------------

_KCD_AMSA_TRAITS = {
    0: "Brave and bold/unconventional (Aries Amsa — v.120)",
    1: "Wealthy (Taurus Amsa — v.120)",
    2: "Learned / knowledgeable (Gemini Amsa — v.120)",
    3: "Kingly / leadership status (Cancer Amsa — v.120)",
    4: "Respected by government / authority (Leo Amsa — v.121)",
    5: "Scholarly / pandit (Virgo Amsa — v.121)",
    6: "Minister or senior adviser (Libra Amsa — v.121)",
    7: "Financial strain unless relieved (Scorpio Amsa — v.121)",
    8: "Endowed with wisdom (Sagittarius Amsa — v.122 Sanskrit)",
    9: "Unconventional/sinful impulses to guard (Capricorn Amsa — v.122 Sanskrit)",
    10: "Businessperson / trader (Aquarius Amsa — v.122)",
    11: "Wealthy with grains and abundance (Pisces Amsa — v.122)",
}

_KCD_LORD_EFFECTS_CH49 = {
    "Sun":     "Blood/pitta health vigilance (Ch. 49 v.2)",
    "Moon":    "Gain of wealth, clothes, fame and progeny (Ch. 49 v.2)",
    "Mars":    "Bilious fever, gout or wounds (Ch. 49 v.3)",
    "Mercury": "Acquisition of wealth and children (Ch. 49 v.3)",
    "Jupiter": "Increase in children, wealth and enjoyments (Ch. 49 v.4)",
    "Venus":   "Learning, marriage, house and abundance (Ch. 49 v.4)",
    "Saturn":  "Struggles, distress or loss of kin unless dignified (Ch. 49 v.5)",
}


def evaluate_kalachakra_effects_bphs46_49(kalachakra: dict, planets: dict) -> dict:
    """Evaluate BPHS Vol. 2 Ch. 46 (v.120-128 Deha/Jeeva & Amsa) & Ch. 49 (v.1-5 lord effects)."""
    deha_s = SIGNS.index(kalachakra["deha"])
    jeeva_s = SIGNS.index(kalachakra["jeeva"])
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    nat_bens = {"Mercury", "Jupiter", "Venus"}

    deha_occ = [p for p in PLANETS_9 if planets[p]["sign_index"] == deha_s]
    jeeva_occ = [p for p in PLANETS_9 if planets[p]["sign_index"] == jeeva_s]
    mal_dj = [p for p in (deha_occ + jeeva_occ) if p in nat_mals]
    ben_dj = [p for p in (deha_occ + jeeva_occ) if p in nat_bens]

    dj_verdict = (
        f"Malefic(s) {', '.join(mal_dj)} on Deha/Jeeva axis: health/vitality vigilance required (Ch. 46 v.123-127)."
        if mal_dj and not ben_dj else
        (f"Benefic(s) {', '.join(ben_dj)} on Deha/Jeeva axis: wealth, comforts & health protection (Ch. 46 v.128)."
         if ben_dj and not mal_dj else
         ("Mixed benefic & malefic presence on Deha/Jeeva axis (Ch. 46 v.128)." if (mal_dj and ben_dj) else "Unoccupied Deha/Jeeva signs."))
    )
    first_s = kalachakra["periods"][0]["sign_index"] if kalachakra.get("periods") else 0
    return {
        "deha_sign": kalachakra["deha"],
        "deha_occupants": deha_occ,
        "jeeva_sign": kalachakra["jeeva"],
        "jeeva_occupants": jeeva_occ,
        "deha_jeeva_verdict": dj_verdict,
        "birth_amsa_trait": _KCD_AMSA_TRAITS.get(first_s, ""),
        "lord_effects_ch49": {s_i: _KCD_LORD_EFFECTS_CH49[SIGN_LORDS[s_i]] for s_i in range(12)},
        "source": "BPHS Vol. 2 Ch. 46 v.120-128 & Ch. 49 v.1-5",
    }


# ---------------------------------------------------------------------------
# Chapters 47, 48 & 50 — Dasa Timing, 7 Quality Classes, Badhaka & House-Lord Rules
# ---------------------------------------------------------------------------

def evaluate_dasa_timing_and_quality_bphs47_50(
    asc_sign: int, planets: dict, vargas: dict, shadbala: dict,
) -> dict:
    """
    Verbatim BPHS Vol. 2 Ch. 47 (v.3-4 Drekkana delivery timing), Ch. 48 (v.2-20 house-lord Dasa nature),
    and Ch. 50 (v.20-21 Movable Badhaka, v.78-83 7 Dasa Quality Classes, v.88 Sign-rising timing).
    """
    l = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    trikona_lords = {l[1], l[5], l[9]}
    kendra_lords = {l[1], l[4], l[7], l[10]}
    dusthana_lords = {l[6], l[8], l[12]}

    by_planet = {}
    for p in PLANETS_9:
        lon = norm360(planets[p]["longitude"])
        s_i = int(lon // 30.0)
        deg = lon % 30.0
        drek = min(3, int(deg // 10.0) + 1)
        is_ret = bool(planets[p].get("retrograde", False)) or (p in ("Rahu", "Ketu"))

        # Ch. 47 v.3-4: Drekkana timing (reversed for retrograde & nodes)
        if not is_ret:
            drek_timing = {1: "Start (1st third)", 2: "Middle (2nd third)", 3: "End (3rd third)"}[drek]
        else:
            drek_timing = {3: "Start (1st third — Retro/Node reversed)", 2: "Middle (2nd third)", 1: "End (3rd third — Retro/Node reversed)"}[drek]

        # Ch. 50 v.88: Sign-rising delivery timing
        rmode = SIGN_RISING[s_i]
        rise_timing = (
            "Start of Dasa (Shirshodaya)" if rmode == "Seershodaya"
            else ("Middle of Dasa (Ubhayodaya)" if rmode == "Ubhayodaya" else "End of Dasa (Prishtodaya)")
        )

        # Ch. 50 v.78-83: 7 Classical Dasa Quality Classes (Sampoorna..Adhama)
        dig = planet_dignity(p, planets)
        sb_r = shadbala[p]["strength_ratio"] if (shadbala and p in shadbala) else 1.0
        ex_s, ex_d = PLANET_EXALTATION.get(p, (-1, 0.0))
        db_s, db_d = PLANET_DEBILITATION.get(p, (-1, 0.0))
        ex_lon = ex_s * 30.0 + ex_d
        db_lon = db_s * 30.0 + db_d
        dist_from_ex = norm360(lon - ex_lon)
        d9_s = vargas["D-9"]["planets"][p] if (vargas and "D-9" in vargas) else s_i
        d9_debil_or_en = (d9_s == db_s) or (SIGN_LORDS[d9_s] in NATURAL_ENEMIES.get(p, set()))

        if s_i == ex_s and abs(deg - ex_d) <= 3.0 and sb_r >= 1.0:
            q_cls = "Sampoorna (Deep Exaltation + Strong — Ch. 50 v.78)"
        elif s_i == ex_s:
            q_cls = "Poorna (Exalted — Ch. 50 v.79)"
        elif s_i == db_s and abs(deg - db_d) <= 3.0:
            q_cls = "Rikta (Deep Debilitation — Ch. 50 v.80)"
        elif d9_debil_or_en and ("Debilitated" in dig or "Enemy" in dig):
            q_cls = "Adhama (Debilitated/Enemy Rasi & Navamsa — Ch. 50 v.82-83)"
        elif "Friend" in dig or "Own" in dig or "Moolatrikona" in dig:
            q_cls = "Madhya (Friendly/Own Dignity — Ch. 50 v.81)"
        elif dist_from_ex < 180.0:
            q_cls = "Avarohini (Descending from Exaltation toward Debilitation — Ch. 50 v.81)"
        else:
            q_cls = "Arohini (Ascending from Debilitation toward Exaltation — Ch. 50 v.82)"

        # Ch. 48 v.14-15: Dusthana lord upgraded if conjoined/aspected by Trikona lord
        dusthana_upgraded = False
        if p in dusthana_lords:
            p_h = ((s_i - asc_sign) % 12) + 1
            dusthana_upgraded = any(
                (planets[tl]["sign_index"] == s_i) or (p_h in graha_drishti_houses(tl, ((planets[tl]["sign_index"] - asc_sign) % 12) + 1))
                for tl in (trikona_lords - {p})
            )

        by_planet[p] = {
            "drekkana_timing_ch47": drek_timing,
            "sign_rising_timing_ch50": rise_timing,
            "dasa_quality_class_ch50": q_cls,
            "dusthana_upgraded_by_trikona_ch48_v14": dusthana_upgraded,
        }

    # Ch. 50 v.20-21: Badhaka sign for Movable signs = 11th sign
    badhaka_movable_map = {0: "Aquarius", 3: "Taurus", 6: "Leo", 9: "Scorpio"}
    return {
        "by_planet": by_planet,
        "movable_lagna_badhaka_ch50_v20": badhaka_movable_map.get(asc_sign),
        "source": "BPHS Vol. 2 Ch. 47 v.3-4, Ch. 48 v.14-15, Ch. 50 v.20-21 & v.78-88",
    }


# ---------------------------------------------------------------------------
# Chapter 51 — Rasi Antardasa Order, Paka/Bhoga Rasis & Pinda Pachaka Fractions
# ---------------------------------------------------------------------------

def compute_rasi_antardasa_order_bphs51(dasa_sign: int, first_dasa_sign: int) -> dict:
    """
    BPHS Vol. 2 Ch. 51 v.7-12 (pp. 622-624):
      - Movable: sequential 12 signs; Fixed: every 6th sign (+5/-5 mod 12);
        Dual: Kendras from sign, then Kendras from 5th, then Kendras from 9th.
      - Odd sign -> Forward; Even sign -> Reverse.
      - Paka (Dwara) = dasa_sign; Bhoga (Bahya) = sign at same distance from dasa_sign as dasa_sign is from first_dasa_sign.
    """
    is_odd = (dasa_sign % 2 == 0)
    step = 1 if is_odd else -1
    mod = dasa_sign % 3
    if mod == 0:  # Movable
        order = [(dasa_sign + step * k) % 12 for k in range(12)]
    elif mod == 1:  # Fixed: every 6th sign (step * 5)
        order = [(dasa_sign + step * 5 * k) % 12 for k in range(12)]
    else:  # Dual: Kendras from 1st, 5th, 9th
        order = []
        for t_off in (0, 4, 8):
            anc = (dasa_sign + step * t_off) % 12
            for k_off in (0, 3, 6, 9):
                order.append((anc + step * k_off) % 12)

    dist = (dasa_sign - first_dasa_sign) % 12
    bhoga_s = (dasa_sign + dist) % 12
    return {
        "paka_dwara_rasi": SIGNS[dasa_sign],
        "bhoga_bahya_rasi": SIGNS[bhoga_s],
        "antardasa_order": [SIGNS[x] for x in order],
        "source": "BPHS Vol. 2 Ch. 51 v.7-12",
    }


def compute_pinda_pachaka_antardasas_bphs51(dasa_lord: str, md_years: float, planets: dict) -> list:
    """
    Pinda / Amsa / Nisarga Pachaka Antardasas (BPHS Vol. 2 Ch. 51 v.13-16, pp. 625-626):
      - Dasa lord = 1, Conjunct = 1/2, Trikona (5/9) = 1/3, Chaturasra (4/8) = 1/4, 7th = 1/7.
      - Proportional sub-period = md_years * (weight / sum_weights).
    """
    base_s = planets[dasa_lord]["sign_index"]
    weights = [(dasa_lord, 1.0, "Self (1/1)")]
    rel_map = {1: (0.5, "Conjunct (1/2)"), 5: (1.0/3.0, "5th Trine (1/3)"), 9: (1.0/3.0, "9th Trine (1/3)"),
               4: (0.25, "4th Chaturasra (1/4)"), 8: (0.25, "8th Chaturasra (1/4)"), 7: (1.0/7.0, "7th (1/7)")}
    for p in PLANETS_7:
        if p == dasa_lord:
            continue
        rel = ((planets[p]["sign_index"] - base_s) % 12) + 1
        if rel in rel_map:
            w, lbl = rel_map[rel]
            weights.append((p, w, lbl))
    tot_w = sum(w for _, w, _ in weights)
    return [
        {"planet": p, "pachaka_role": lbl, "weight": round(w, 4), "years": round(md_years * (w / tot_w), 4)}
        for p, w, lbl in weights
    ]

# ---------------------------------------------------------------------------
# Chapters 52–60 — Vimsottari Antardasa Rules, Exceptions & Remedial Measures
# ---------------------------------------------------------------------------

_CH52_60_REMEDIES = {
    "Sun":     "Mrityunjaya Japa / Aditya Hridaya Patha & Surya Puja (BPHS Ch. 52 v.3, Ch. 56 v.57)",
    "Moon":    "Charity of a white cow / female buffalo; Durga & Lakshmi Japa (BPHS Ch. 52 v.14, Ch. 54 v.76)",
    "Mars":    "Subrahmanya / Rudra Japa, Vrishotsarga & charity of a red bull (BPHS Ch. 52 v.22, Ch. 54 v.7-8)",
    "Rahu":    "Durga Saptashati / Naga Puja, Mrityunjaya Japa & charity of a goat/black cow (BPHS Ch. 52 v.31, Ch. 54 v.14)",
    "Jupiter": "Shiva Sahasranama Japa & charity of gold or a tawny (Kapila) cow (BPHS Ch. 52 v.39, Ch. 53 v.31)",
    "Saturn":  "Mrityunjaya Japa, sesame (Tila) Havana & charity of a black cow/buffalo (BPHS Ch. 52 v.47, Ch. 59 v.64)",
    "Mercury": "Recitation of Vishnu Sahasranama & charity of grains / silver idol (BPHS Ch. 52 v.57, Ch. 56 v.31)",
    "Ketu":    "Durga Saptashati / Mrityunjaya Japa & charity of a goat (BPHS Ch. 52 v.64, Ch. 53 v.52)",
    "Venus":   "Durga Patha / Rudra Japa & charity of a white/tawny cow or female buffalo (BPHS Ch. 52 v.73, Ch. 53 v.64)",
}


def evaluate_antardasa_bphs52_60(
    asc_sign: int, planets: dict, md_lord: str, ad_lord: str,
) -> dict:
    """
    Evaluate an active Vimsottari Mahadasa-Antardasa pair per BPHS Vol. 2 Ch. 52–60:
      - AD lord house & dignity from Lagna;
      - AD lord house from MD lord (Kendra/Trikona/H2/H3/H11 favorable vs. H6/H8/H12 challenging);
      - Explicit Ch. 54 v.30-32 exception: Saturn AD in Mars MD is adverse even in Kendra/H5/H11 from Mars;
      - Explicit Ch. 54 v.40 exception: Mercury AD conjoined Mars MD causes rivals/travel/quarrels;
      - Maraka flag (AD lord owns H2/H7, or Rahu/Ketu occupies H2/H7) + exact Ch. 52–60 remedial measure.
    """
    s_md = planets[md_lord]["sign_index"]
    s_ad = planets[ad_lord]["sign_index"]
    h_ad_lagna = ((s_ad - asc_sign) % 12) + 1
    h_ad_from_md = ((s_ad - s_md) % 12) + 1
    ad_dig = planet_dignity(ad_lord, planets)
    ad_comb = check_combustion(ad_lord, planets)["combust"]

    l2 = SIGN_LORDS[(asc_sign + 1) % 12]
    l7 = SIGN_LORDS[(asc_sign + 6) % 12]
    is_maraka = (ad_lord in (l2, l7)) or (ad_lord in ("Rahu", "Ketu") and h_ad_lagna in (2, 7))

    special_exceptions = []
    if md_lord == "Mars" and ad_lord == "Saturn" and h_ad_from_md in (1, 4, 5, 7, 10, 11):
        special_exceptions.append("Ch. 54 v.30-32 Exception: Saturn AD in Mars MD yields foreign travel/strain/reputation hurdles even from Kendra/H5/H11 from Mars.")
    if md_lord == "Mars" and ad_lord == "Mercury" and s_ad == s_md:
        special_exceptions.append("Ch. 54 v.40 Exception: Mercury AD conjoined Mars MD triggers rivals, foreign travel & friction with kin.")

    good_lagna = (h_ad_lagna in (1, 4, 5, 7, 9, 10, 11) or any(k in ad_dig for k in ("Exalted", "Own", "Moolatrikona"))) and (not ad_comb)
    bad_lagna = (h_ad_lagna in (6, 8, 12) or "Debilitated" in ad_dig or ad_comb)
    bad_from_md = (h_ad_from_md in (6, 8, 12)) or bool(special_exceptions)
    good_from_md = (h_ad_from_md in (1, 2, 3, 4, 5, 7, 9, 10, 11)) and (not special_exceptions)

    if good_lagna and good_from_md and not bad_lagna:
        verdict = "Auspicious (Well-placed from both Lagna and Dasa Lord)"
    elif bad_lagna and bad_from_md:
        verdict = "Challenging (Dusthana/Afflicted from both Lagna and Dasa Lord — remedial care advised)"
    else:
        verdict = "Mixed (Partial support between Lagna placement and Dasa-lord relation)"

    return {
        "mahadasa": md_lord,
        "antardasa": ad_lord,
        "ad_house_from_lagna": h_ad_lagna,
        "ad_house_from_md": h_ad_from_md,
        "ad_dignity": ad_dig,
        "is_maraka_ad": is_maraka,
        "special_exceptions": special_exceptions,
        "verdict": verdict,
        "remedial_measure": _CH52_60_REMEDIES.get(ad_lord, "Mrityunjaya Japa"),
        "source": f"BPHS Vol. 2 Ch. {52 + ['Sun','Moon','Mars','Rahu','Jupiter','Saturn','Mercury','Ketu','Venus'].index(md_lord)}",
    }


# ---------------------------------------------------------------------------
# Chapters 64 (v.56–58) & 65 (v.1–32) — Kalachakra AD Friendship & 12-Amsa x 9-Rasi Table
# ---------------------------------------------------------------------------

_CH65_AMSA_RASI_EFFECTS = {
    0:  [("Aries", "Blood pollution distress"), ("Taurus", "Increase in grain production"), ("Gemini", "Dawn of knowledge"),
         ("Cancer", "Increase in wealth"), ("Leo", "Danger from enemies"), ("Virgo", "Happiness from wife"),
         ("Libra", "Ministership"), ("Scorpio", "Danger of death"), ("Sagittarius", "Gains of wealth")],
    1:  [("Capricorn", "Unethical tendencies"), ("Aquarius", "Profits in business"), ("Pisces", "Success in all ventures"),
         ("Scorpio", "Danger from fire"), ("Libra", "Honors from authority"), ("Virgo", "Danger from enemies"),
         ("Cancer", "Distress to wife"), ("Leo", "Eye troubles"), ("Gemini", "Danger from poison")],
    2:  [("Taurus", "Gains of wealth"), ("Aries", "Fever"), ("Pisces", "Affectionate ties with maternal uncle"),
         ("Aquarius", "Increase in enemies"), ("Capricorn", "Danger from thieves"), ("Sagittarius", "Progress in education"),
         ("Aries", "Assaults from enemies"), ("Taurus", "Quarrels"), ("Gemini", "Happiness")],
    3:  [("Cancer", "Enjoyments"), ("Leo", "Danger from authority"), ("Virgo", "Happiness from kinsmen"),
         ("Libra", "Good reputation"), ("Scorpio", "Distress from father"), ("Sagittarius", "Gain of knowledge & wealth"),
         ("Capricorn", "Public disgrace"), ("Aquarius", "Loss in business"), ("Pisces", "Travels to distant lands")],
    4:  [("Scorpio", "Quarrels & distress"), ("Libra", "Gain of wealth & happiness"), ("Virgo", "Increase in wealth & grains"),
         ("Cancer", "Danger from animals"), ("Leo", "Both happiness & sorrows"), ("Gemini", "Increase in enemies"),
         ("Taurus", "Gain of property & happiness"), ("Aries", "Distress"), ("Pisces", "Long journey")],
    5:  [("Aquarius", "Gain of wealth"), ("Capricorn", "Increase in wealth"), ("Sagittarius", "Happiness from brothers"),
         ("Aries", "Happiness from mother"), ("Taurus", "Happiness from sons"), ("Gemini", "Danger from enemies"),
         ("Cancer", "Affectionate relation with wife"), ("Leo", "Increase in ill health"), ("Virgo", "Birth of a son")],
    6:  [("Libra", "Gain of wealth"), ("Scorpio", "Happiness from brothers"), ("Sagittarius", "Happiness from brothers & uncles"),
         ("Capricorn", "Distress to mother"), ("Aquarius", "Profits in business"), ("Pisces", "Gain of property & happiness"),
         ("Scorpio", "Distress to wife"), ("Libra", "Danger from water"), ("Virgo", "Increase in property & happiness")],
    7:  [("Cancer", "Loss of wealth"), ("Leo", "Danger from government"), ("Gemini", "Gain of lands"),
         ("Taurus", "Increase in wealth"), ("Aries", "Blood pollution distress"), ("Pisces", "Happiness"),
         ("Aquarius", "Profits in business"), ("Capricorn", "Loss of wealth"), ("Sagittarius", "Gain of property & happiness")],
    8:  [("Aries", "Gain of wealth"), ("Taurus", "Gain of lands"), ("Gemini", "Success in all ventures"),
         ("Cancer", "Gain of property & happiness"), ("Leo", "All comforts"), ("Virgo", "Quarrels"),
         ("Libra", "Profits in business"), ("Scorpio", "Danger from diseases"), ("Sagittarius", "Happiness to sons")],
    9:  [("Capricorn", "Birth of a son"), ("Aquarius", "Increase in wealth"), ("Pisces", "Well-being"),
         ("Scorpio", "Danger from animals"), ("Libra", "Gain of wealth"), ("Virgo", "Danger from enemies"),
         ("Cancer", "Gain of wealth"), ("Leo", "Danger from enemies"), ("Gemini", "Danger from poison")],
    10: [("Taurus", "Increase in wealth"), ("Aries", "Eye troubles"), ("Pisces", "Travels to distant lands"),
         ("Aquarius", "Increase in wealth"), ("Capricorn", "Success in all ventures"), ("Sagittarius", "Increase in knowledge"),
         ("Aries", "Loss of happiness"), ("Taurus", "Danger of death"), ("Gemini", "Gains of property & happiness")],
    11: [("Cancer", "Increase in wealth"), ("Leo", "Assistance from authority"), ("Virgo", "Increase in wealth & grains"),
         ("Libra", "Profits in business"), ("Scorpio", "Distress from fever"), ("Sagittarius", "Increase in knowledge & wealth"),
         ("Capricorn", "Antagonism with wife"), ("Aquarius", "Danger from water"), ("Pisces", "All kinds of enjoyments")],
}


def evaluate_kalachakra_amsa_and_ad_bphs64_65(moon_lon: float, md_sign: int, ad_sign: int) -> dict:
    """
    Evaluate BPHS Vol. 2 Ch. 64 v.56-58 (AD lord friendship with MD lord overrides natural benefic/malefic)
    and Ch. 65 v.1-32 (12-Amsa x 9-Rasi sequence effects from Moon's Navamsa).
    """
    lon = norm360(moon_lon)
    d9_amsa = int(lon // (30.0 / 9.0)) % 12  # 0=Aries Amsa .. 11=Pisces Amsa (Ch. 46 v.87-88)
    md_lord = SIGN_LORDS[md_sign]
    ad_lord = SIGN_LORDS[ad_sign]
    if ad_lord == md_lord or ad_lord in NATURAL_FRIENDS.get(md_lord, set()):
        ad_mod = f"Favorable (AD lord {ad_lord} is same as / friend of MD lord {md_lord} — Ch. 64 v.57-58)"
    elif ad_lord in NATURAL_ENEMIES.get(md_lord, set()):
        ad_mod = f"Unfavorable (AD lord {ad_lord} is enemy of MD lord {md_lord} — even if natural benefic — Ch. 64 v.58)"
    else:
        ad_mod = f"Neutral (AD lord {ad_lord} is neutral to MD lord {md_lord} — Ch. 64 v.56-58)"
    return {
        "birth_navamsa_amsa": SIGNS[d9_amsa],
        "ch65_rasi_dasa_effects": _CH65_AMSA_RASI_EFFECTS[d9_amsa],
        "ad_friendship_modifier_ch64": ad_mod,
        "source": "BPHS Vol. 2 Ch. 64 v.56-58 & Ch. 65 v.1-32",
    }
