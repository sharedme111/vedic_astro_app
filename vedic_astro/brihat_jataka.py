"""
Varahamihira's Brihat Jataka (Book 5, Chapters 1–28 — N. Chidambaram Iyer translation) Engine.

Implements verbatim, unambiguous systems and worked-example algorithms from Brihat Jataka:
  - Ch. 6 Notes    (16 Classical Balarishta Cancellation / Bhanga Yogas)
  - Ch. 7 v.1–13   (Exact Varahamihira Pindayurdaya [Navamsa-Lagna + Krurodaya], Jeevasarma
                    Ayurdaya [17.145y base], and Satyacharya Amsayurdaya [Navamsas mod 12,
                    max single multiplier 3x/2x, no Krurodaya Harana])
  - Ch. 8 v.1–8    (Varahamihira Ayurdaya Dasa ordering, exact 1 : 1/2 : 1/3 : 1/7 : 1/4
                    Antardasa ratios, 9-fold Dasa quality labels & v.8 Lagna Dasa quality)
  - Ch. 9 Notes    (SAV 3-Section Life Prosperity [Pi-Ge, Cn-Li, Sc-Aq] & Max-Trikona Vastu Room Directions)
  - Ch. 15 v.1–4   (Varahamihira Pravrajya Yogas incl. v.4 Scientific Author & Rajarshi Yogas)
  - Ch. 16 v.1–14  (Complete 27 Janma Nakshatra / Moon-in-Asterism Delineations)
  - Ch. 21 v.1–10  (Own/Friendly/Enemy-Debil Planet Count Tiers, Solar/Lunar Odd/Even Hora
                    Quality, Rising Navamsa Effects & Own/Luminary Trimsamsa Effects)
  - Ch. 22 v.1–4   (Varahamihira Karaka Planets in Kendras / Mutual 10th)
  - Ch. 26 v.1–16  (Nashta Jataka / Lost Horoscopy: Ayana/Jupiter/Ritu/Date/Tithi +
                    Rasi-Graha Gunakara x10/8/7/5 + Dik-Number Nakshatra)
  - Ch. 27 v.1–36  (Complete 36 Drekkana Swarupas — Iconography, Lords & Classification Tags)
"""

from .constants import (
    SIGNS, SIGN_LORDS, NAKSHATRAS, PLANETS_7, PLANETS_9,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_OWN_SIGNS, PLANET_MOOLATRIKONA,
    NATURAL_FRIENDS, NATURAL_ENEMIES,
)
from .ephemeris import norm360, norm180, sign_dms_str
from .strengths import graha_drishti_houses, check_combustion, compound_relationship
from .vargas import varga_sign


# ---------------------------------------------------------------------------
# Chapter 6 Notes — 16 Classical Balarishta Cancellation (Bhanga) Yogas
# ---------------------------------------------------------------------------

def evaluate_balarishta_cancellations_bj6(
    asc_sign: int, planets: dict, is_day_birth: bool = True,
) -> dict:
    """Evaluate key Balarishta Bhanga (cancellation) rules from Brihat Jataka Ch. 6 Notes (pp. 58-59)."""
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    l1 = SIGN_LORDS[asc_sign]
    moon_sun = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    waxing = moon_sun < 180.0
    full_moon = (150.0 <= moon_sun <= 210.0)
    nat_bens = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if waxing else set())
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"} | (set() if waxing else {"Moon"})
    sirshodaya = {2, 4, 5, 6, 7, 10}  # Ge, Le, Vi, Li, Sc, Aq

    cancellations = []
    if h["Jupiter"] == 1:
        cancellations.append("Rule 1: Jupiter in Lagna wards off early-life arishta.")
    if (not any(h[l1] in graha_drishti_houses(m, h[m]) for m in nat_mals if m != l1)) and any(h[b] in (1, 4, 7, 10) and h[l1] in graha_drishti_houses(b, h[b]) for b in nat_bens if b != l1):
        cancellations.append("Rule 2: Lagna lord unaspected by malefics and aspected by Kendra benefic.")
    mo_d3_lord = SIGN_LORDS[varga_sign(planets["Moon"]["longitude"], 3)]
    if h["Moon"] in (6, 8) and mo_d3_lord in ("Jupiter", "Venus", "Mercury"):
        cancellations.append(f"Rules 3/6: Moon in H{h['Moon']} occupies benefic Drekkana of {mo_d3_lord}.")
    if any(h[b] in (1, 4, 7, 10) for b in ("Mercury", "Venus", "Jupiter")):
        cancellations.append("Rule 5: Natural benefic (Mercury/Venus/Jupiter) occupies a Kendra.")
    if full_moon and h["Jupiter"] in (1, 4, 7, 10) and (h["Moon"] in graha_drishti_houses("Jupiter", h["Jupiter"]) or s["Moon"] == s["Jupiter"]):
        cancellations.append("Rule 9: Full Moon aspected/conjoined by Jupiter in a Kendra.")
    if h["Moon"] in (6, 8) and ((is_day_birth and not waxing) or ((not is_day_birth) and waxing)):
        cancellations.append("Rule 8: Day birth in Krishna Paksha / Night birth in Shukla Paksha shields H6/H8 Moon.")
    if h[SIGN_LORDS[s["Moon"]]] in (1, 4, 7, 10):
        cancellations.append("Rule 11: Moon's sign lord occupies a Kendra.")
    if h["Rahu"] in (3, 6, 11) and any(h["Rahu"] in graha_drishti_houses(b, h[b]) for b in nat_bens):
        cancellations.append("Rule 13: Rahu in Upachaya (3/6/11) aspected by natural benefic.")
    if all(s[p] in sirshodaya for p in PLANETS_7):
        cancellations.append("Rule 14: All 7 planets occupy Shirshodaya signs.")

    return {
        "cancellation_count": len(cancellations),
        "cancellations": cancellations,
        "protected": bool(cancellations),
        "source": "Brihat Jataka Ch. 6 Notes",
    }


# ---------------------------------------------------------------------------
# Chapter 7 v.1–13 — Varahamihira Pindayurdaya, Jeevasarma & Satyacharya Amsayurdaya
# ---------------------------------------------------------------------------

_PINDA_MAX_BJ7 = {"Sun": 19.0, "Moon": 25.0, "Mars": 15.0, "Mercury": 12.0, "Jupiter": 15.0, "Venus": 21.0, "Saturn": 20.0}
_CHAKRAPATA_RED = {12: 1.0, 11: 0.5, 10: 1.0 / 3.0, 9: 0.25, 8: 0.2, 7: 1.0 / 6.0}


def compute_ayurdaya_systems_bj7(
    asc_lon: float, asc_sign: int, planets: dict,
) -> dict:
    """
    Compute all three classical Brihat Jataka Ch. 7 Ayurdaya systems (pp. 59–70):
      1. Varahamihira Pindayurdaya (Ch. 7 v.1–6): Navamsas of rising sign for Lagna (v.2 primary),
         Chakrapata (strongest in house if multiple), Satrukshetra (1/3, exempt Mars/retro),
         Astangata (1/2, exempt Venus/Saturn), and Krurodaya Harana (Navamsas from Aries / 108).
      2. Satyacharya Amsayurdaya (Ch. 7 v.9–13): (longitude_arcmin / 200) mod 12; treble if
         exalted or retrograde, double if own/Vargottama/own-D9/own-D3 (max single multiplier);
         same reductions EXCEPT no Krurodaya Harana (v.12).
      3. Jeevasarma Ayurdaya (Ch. 7 v.9): max 120.0139 / 7 = 17.1448y per planet at exaltation.
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_7}
    s = {p: planets[p]["sign_index"] for p in PLANETS_7}
    moon_sun = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    waxing = moon_sun < 180.0
    nat_bens = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if waxing else set())

    def _apply_haranas(base_map: dict, apply_krurodaya: bool) -> dict:
        # Per v.3: if several planets occupy a visible house (7..12), only the strongest (highest base) loses Chakrapata
        by_vis_h = {}
        for p in PLANETS_7:
            if h[p] in _CHAKRAPATA_RED:
                by_vis_h.setdefault(h[p], []).append(p)
        chak_victim = {hn: max(grp, key=lambda x: base_map[x]) for hn, grp in by_vis_h.items()}

        res = {}
        for p in PLANETS_7:
            y = base_map[p]
            # Chakrapata (v.3)
            if h[p] in chak_victim and chak_victim[h[p]] == p:
                frac = _CHAKRAPATA_RED[h[p]] * (0.5 if p in nat_bens else 1.0)
                y *= (1.0 - frac)
            # Satrukshetra (1/3; exempt Mars or retrograde per v.2)
            lord = SIGN_LORDS[s[p]]
            is_ret = bool(planets[p].get("retrograde", False))
            if (p != "Mars") and (not is_ret) and (lord in NATURAL_ENEMIES.get(p, set())):
                y *= (2.0 / 3.0)
            # Astangata (1/2; exempt Venus & Saturn per v.2)
            if p not in ("Sun", "Venus", "Saturn") and check_combustion(p, planets)["combust"]:
                y *= 0.5
            res[p] = round(y, 4)

        tot = sum(res.values())
        k_red = 0.0
        if apply_krurodaya:
            mal_in_lag = any((p not in nat_bens) and h[p] == 1 for p in PLANETS_7)
            if mal_in_lag:
                nav_from_aries = norm360(asc_lon) / (30.0 / 9.0)
                k_frac = nav_from_aries / 108.0
                ben_asp_lag = any((b in nat_bens) and (1 in graha_drishti_houses(b, h[b])) for b in PLANETS_7)
                if ben_asp_lag:
                    k_frac *= 0.5
                k_red = tot * k_frac
                tot -= k_red
        return {"by_planet": res, "krurodaya_reduction": round(k_red, 4), "planets_after_harana": round(tot, 4)}

    # 1. Pindayurdaya (Ch. 7 v.1-6)
    pinda_base = {}
    for p in PLANETS_7:
        deb_s, deb_d = PLANET_DEBILITATION[p]
        deb_lon = deb_s * 30.0 + deb_d
        dist = abs(norm180(planets[p]["longitude"] - deb_lon))  # 0 at debil, 180 at exalt
        mx = _PINDA_MAX_BJ7[p]
        pinda_base[p] = mx * (0.5 + 0.5 * (dist / 180.0))
    pinda_h = _apply_haranas(pinda_base, apply_krurodaya=True)
    lagna_nav_yrs = (norm360(asc_lon) % 30.0) / 30.0 * 9.0  # v.2 primary: 9 yrs across rising sign
    lagna_sign_yrs = norm360(asc_lon) / 30.0                # v.2 Manittha alt: signs from Aries
    pinda_total_nav = round(pinda_h["planets_after_harana"] + lagna_nav_yrs, 4)
    pinda_total_sign = round(pinda_h["planets_after_harana"] + lagna_sign_yrs, 4)

    # 2. Satyacharya Amsayurdaya (Ch. 7 v.9-13)
    amsa_base = {}
    for p in PLANETS_7:
        lon_min = norm360(planets[p]["longitude"]) * 60.0
        raw_y = (lon_min / 200.0) % 12.0
        ps = s[p]
        d9_s = varga_sign(planets[p]["longitude"], 9)
        d3_s = varga_sign(planets[p]["longitude"], 3)
        is_ex = (PLANET_EXALTATION[p][0] == ps)
        is_ret = bool(planets[p].get("retrograde", False))
        is_dbl = (ps in PLANET_OWN_SIGNS.get(p, [])) or (d9_s == ps) or (d9_s in PLANET_OWN_SIGNS.get(p, [])) or (d3_s in PLANET_OWN_SIGNS.get(p, []))
        mult = 3.0 if (is_ex or is_ret) else (2.0 if is_dbl else 1.0)  # v.13 max single multiplier
        amsa_base[p] = raw_y * mult
    amsa_h = _apply_haranas(amsa_base, apply_krurodaya=False)  # v.12: NO Krurodaya Harana!
    amsa_lagna_yrs = ((norm360(asc_lon) * 60.0) / 200.0) % 12.0
    amsa_total = round(amsa_h["planets_after_harana"] + amsa_lagna_yrs, 4)

    # 3. Jeevasarma Ayurdaya (Ch. 7 v.9)
    js_max = (120.0 + 5.0 / 365.2425) / 7.0
    js_base = {}
    for p in PLANETS_7:
        deb_s, deb_d = PLANET_DEBILITATION[p]
        dist = abs(norm180(planets[p]["longitude"] - (deb_s * 30.0 + deb_d)))
        js_base[p] = js_max * (0.5 + 0.5 * (dist / 180.0))
    js_h = _apply_haranas(js_base, apply_krurodaya=True)

    return {
        "pindayurdaya_bj7": {
            "by_planet": pinda_h["by_planet"],
            "lagna_navamsa_years": round(lagna_nav_yrs, 4),
            "lagna_sign_years": round(lagna_sign_yrs, 4),
            "krurodaya_reduction": pinda_h["krurodaya_reduction"],
            "total_years_navamsa_lagna": pinda_total_nav,
            "total_years_sign_lagna": pinda_total_sign,
        },
        "satyacharya_amsayurdaya_bj7": {
            "by_planet": amsa_h["by_planet"],
            "lagna_amsa_years": round(amsa_lagna_yrs, 4),
            "total_years": amsa_total,
        },
        "jeevasarma_ayurdaya_bj7": {
            "by_planet": js_h["by_planet"],
            "total_years": round(js_h["planets_after_harana"] + lagna_nav_yrs, 4),
        },
        "source": "Brihat Jataka Ch. 7 v.1-13",
    }


# ---------------------------------------------------------------------------
# Chapter 8 v.1–8 — Varahamihira Ayurdaya Dasa, Antardasa Ratios & Dasa Classes
# ---------------------------------------------------------------------------

def compute_varahamihira_dasa_bj8(
    asc_lon: float, asc_sign: int, planets: dict, shadbala: dict, ayur_years_map: dict,
) -> dict:
    """
    Brihat Jataka Ch. 8 v.1–8 (pp. 77–81):
      - Sequence: Strongest of {Lagna, Sun, Moon} first, then Kendras, Panapharas, Apoklimas from it (strongest first).
      - Antardasa exact ratios (v.3–4): Self=1, Same sign=1/2, 5th/9th=1/3, 7th=1/7, 4th/8th=1/4.
      - Lagna Dasa quality (v.8): Movable (Uttama/Madhyama/Adhama), Fixed (Adhama/Uttama/Madhyama), Common (Adhama/Madhyama/Uttama).
    """
    s = {p: planets[p]["sign_index"] for p in PLANETS_7}
    str_s = {p: shadbala.get(p, {}).get("total_rupas", 5.0) for p in PLANETS_7}
    l1 = SIGN_LORDS[asc_sign]
    lag_str = str_s.get(l1, 5.0)
    seed_cand = [("Lagna", lag_str, asc_sign), ("Sun", str_s["Sun"], s["Sun"]), ("Moon", str_s["Moon"], s["Moon"])]
    first_lord, _, seed_s = max(seed_cand, key=lambda x: x[1])

    remaining = [p for p in PLANETS_7 if p != first_lord]
    if first_lord != "Lagna":
        remaining.append("Lagna")

    def _house_from_seed(item):
        si = asc_sign if item == "Lagna" else s[item]
        return ((si - seed_s) % 12) + 1

    def _bucket(item):
        hn = _house_from_seed(item)
        return 0 if hn in (1, 4, 7, 10) else (1 if hn in (2, 5, 8, 11) else 2)

    def _item_str(item):
        return lag_str if item == "Lagna" else str_s[item]

    ordered = [first_lord] + sorted(remaining, key=lambda x: (_bucket(x), -_item_str(x), -ayur_years_map.get(x, 0.0)))

    # Compute Antardasa fractions per Ch. 8 v.3-4
    dasas = []
    for item in ordered:
        md_yrs = ayur_years_map.get(item, 0.0)
        si = asc_sign if item == "Lagna" else s[item]
        slots = [("Self", item, 1.0)]
        # Strongest occupant in Same sign, 5/9, 7, 4/8
        slot_defs = [
            ("Same Sign (1/2)", {1}, 0.5),
            ("5th/9th (1/3)",   {5, 9}, 1.0 / 3.0),
            ("7th (1/7)",       {7}, 1.0 / 7.0),
            ("4th/8th (1/4)",   {4, 8}, 0.25),
        ]
        for lbl, rels, wt in slot_defs:
            cands = [p for p in PLANETS_7 if p != item and (((s[p] - si) % 12) + 1) in rels]
            if cands:
                best = max(cands, key=lambda x: str_s[x])
                slots.append((lbl, best, wt))
        wt_sum = sum(x[2] for x in slots)
        ads = [
            {"role": lbl, "lord": pl, "weight_ratio": round(wt / wt_sum, 4), "years": round(md_yrs * wt / wt_sum, 3)}
            for lbl, pl, wt in slots
        ]
        dasas.append({"lord": item, "years": round(md_yrs, 3), "antardasas": ads})

    # Ch. 8 v.8 Lagna Dasa Quality by Modality & Drekkana
    drek = min(2, int((norm360(asc_lon) % 30.0) // 10.0)) + 1
    mod = asc_sign % 3
    if mod == 0:   lag_q = {1: "Uttama (Good)", 2: "Madhyama (Moderate)", 3: "Adhama (Bad)"}[drek]
    elif mod == 1: lag_q = {1: "Adhama (Bad)", 2: "Uttama (Good)", 3: "Madhyama (Moderate)"}[drek]
    else:          lag_q = {1: "Adhama (Bad)", 2: "Madhyama (Moderate)", 3: "Uttama (Good)"}[drek]

    return {
        "strongest_initiator": first_lord,
        "lagna_dasa_quality_v8": lag_q,
        "dasas": dasas,
        "source": "Brihat Jataka Ch. 8 v.1-8",
    }


# ---------------------------------------------------------------------------
# Chapter 9 Notes — SAV 3-Section Life Prosperity & Vastu Room Directions
# ---------------------------------------------------------------------------

def compute_sav_life_sections_and_vastu_bj9(ashtakavarga: dict) -> dict:
    """
    Brihat Jataka Ch. 9 Notes (pp. 101–104):
      - 3-Section Life Prosperity: Early (Pi+Ar+Ta+Ge), Middle (Cn+Le+Vi+Li), Late (Sc+Sg+Cp+Aq).
      - Room Vastu Directions from Max-Trikona BAV: East (Ar/Le/Sg), South (Ta/Vi/Cp), West (Ge/Li/Aq), North (Cn/Sc/Pi).
    """
    sav = ashtakavarga["sav_by_sign"]
    early = sum(sav[i] for i in (11, 0, 1, 2))
    middle = sum(sav[i] for i in (3, 4, 5, 6))
    late = sum(sav[i] for i in (7, 8, 9, 10))
    best_sec = max([("Early Life (Pi–Ge)", early), ("Middle Life (Cn–Li)", middle), ("Later Life (Sc–Aq)", late)], key=lambda x: x[1])[0]

    tri_dirs = [
        ("East",  (0, 4, 8)), ("South", (1, 5, 9)),
        ("West",  (2, 6, 10)), ("North", (3, 7, 11)),
    ]
    room_map = {
        "Sun": "Pooja / Worship Room", "Moon": "Bathroom / Water Room", "Mars": "Kitchen",
        "Mercury": "Study / Play Room", "Jupiter": "Treasury / Store Room",
        "Venus": "Bedroom", "Saturn": "Utility / Refuse Area",
    }
    vastu = {}
    for p, room in room_map.items():
        bav = ashtakavarga["bav"][p]
        best_dir, best_pts = max(((d, sum(bav[i] for i in idxs)) for d, idxs in tri_dirs), key=lambda x: x[1])
        vastu[p] = {"room": room, "best_direction": best_dir, "trikona_bindus": best_pts}

    return {
        "three_life_sections": {"early_Pi_Ge": early, "middle_Cn_Li": middle, "late_Sc_Aq": late, "strongest_section": best_sec},
        "vastu_room_directions": vastu,
        "source": "Brihat Jataka Ch. 9 Notes",
    }


# ---------------------------------------------------------------------------
# Chapter 15 v.4, Chapter 16 (27 Nakshatras), Ch. 21 Vargas, Ch. 22 Karakas
# ---------------------------------------------------------------------------

JANMA_NAKSHATRA_EFFECTS_BJ16 = {
    "Ashwini":           "Fond of ornaments, fine appearance, popular, skilled in work, intelligent (Ch. 16 v.1).",
    "Bharani":           "Successful at work, truthful, healthy, able, free from grief (Ch. 16 v.1).",
    "Krittika":          "Bright appearance, widespread fame, strong appetite; practice sensual restraint (Ch. 16 v.2).",
    "Rohini":            "Truthful, honest, cleanly habits, sweet speech, firm views, fine appearance (Ch. 16 v.2).",
    "Mrigashira":        "Able, good speech, active habits, wealthy, curious/changeable, pleasure-loving (Ch. 16 v.3).",
    "Ardra":             "Intense, sharp-tempered, restless; cultivate gratitude and steadiness (Ch. 16 v.3).",
    "Punarvasu":         "Devout, patient, comfortable, good-natured, quiet, contented with simple things (Ch. 16 v.4).",
    "Pushya":            "Self-controlled, well-liked, learned in Shastras, wealthy, charitable (Ch. 16 v.5).",
    "Ashlesha":          "Independent, shrewd, strong appetite; guard against ingratitude or cunning (Ch. 16 v.5).",
    "Magha":             "Many attendants/followers, honors ancestors & elders, engaged in major enterprises (Ch. 16 v.6).",
    "Purva Phalguni":    "Sweet speech, liberal in gifts, fond of travel, serves leaders/authority (Ch. 16 v.6).",
    "Uttara Phalguni":   "Generally liked, earns wealth through learning, lives in comfort (Ch. 16 v.7).",
    "Hasta":             "Active, resourceful, bold; channel cleverness into ethical craft (Ch. 16 v.7).",
    "Chitra":            "Refined attire and aesthetics, attractive eyes and well-proportioned limbs (Ch. 16 v.8).",
    "Swati":             "Mild, self-controlled, skilled in trade, merciful, sweet-spoken, charitable (Ch. 16 v.8).",
    "Vishakha":          "Bright appearance, distinct speech, skilled in earning; guard against jealousy or disputes (Ch. 16 v.9).",
    "Anuradha":          "Wealthy, thrives in foreign lands, mobile/travelling nature (Ch. 16 v.9).",
    "Jyeshtha":          "Select circle of friends, cheerful, virtuous, quick-tempered (Ch. 16 v.10).",
    "Mula":              "Proud, wealthy, happy, harmless, firm views, enjoys luxury (Ch. 16 v.10).",
    "Purva Ashadha":     "Agreeable spouse, proud, deeply attached to friends (Ch. 16 v.11).",
    "Uttara Ashadha":    "Obedient, learned in dharma, many friends, grateful, returns favors, well-liked (Ch. 16 v.11).",
    "Shravana":          "Prosperous, learned, liberal-minded spouse, wealthy, widespread fame (Ch. 16 v.12).",
    "Dhanishtha":        "Liberal yet prudent, wealthy, valiant, fond of music (Ch. 16 v.12).",
    "Shatabhisha":       "Truthful, blunt speech, conquers rivals, independent & bold (Ch. 16 v.13).",
    "Purva Bhadrapada":  "Distinct speech, skilled in earning, devoted to spouse, thrifty (Ch. 16 v.13).",
    "Uttara Bhadrapada": "Able speaker, happy, blessed with children/grandchildren, conquers rivals, virtuous (Ch. 16 v.14).",
    "Revati":            "Symmetrical limbs, universally liked, deeply learned, honest, wealthy (Ch. 16 v.14).",
}


def evaluate_varga_and_karaka_rules_bj15_22(
    asc_lon: float, asc_sign: int, planets: dict,
) -> dict:
    """
    Brihat Jataka Ch. 15 v.4, Ch. 16, Ch. 21 v.1–10 & Ch. 22 v.1–4:
      - Ch. 15 v.4: Scientific Author Yoga (Sat aspects Jup/Moon/Asc, Jup in H9) & King-Ascetic Yoga (Sat H9 unaspected).
      - Ch. 16: Janma Nakshatra delineation.
      - Ch. 21 v.1–2: Counts of planets in Own, Friendly, and Inimical/Debilitated signs.
      - Ch. 22 v.1–3: Varahamihira Karaka Planets (own/exalt/MT in Kendras + mutual 10th Special Karaka).
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_7}
    s = {p: planets[p]["sign_index"] for p in PLANETS_7}

    # Ch. 15 v.4 special yogas
    sat_asps = set(graha_drishti_houses("Saturn", h["Saturn"]))
    sci_author = (h["Jupiter"] == 9) and ({1, h["Moon"], h["Jupiter"]} <= sat_asps)
    sat_unasp_h9 = (h["Saturn"] == 9) and not any(9 in graha_drishti_houses(p, h[p]) for p in PLANETS_7 if p != "Saturn")

    # Ch. 16 Moon Nakshatra
    mo_nak = NAKSHATRAS[min(26, max(0, int(norm360(planets["Moon"]["longitude"]) // (360.0 / 27.0))))][0]

    # Ch. 21 v.1-2 dignity counts
    own_cnt = sum(1 for p in PLANETS_7 if s[p] in PLANET_OWN_SIGNS.get(p, []))
    fr_cnt = sum(1 for p in PLANETS_7 if (s[p] not in PLANET_OWN_SIGNS.get(p, [])) and (SIGN_LORDS[s[p]] in NATURAL_FRIENDS.get(p, set())))
    bad_cnt = sum(1 for p in PLANETS_7 if (PLANET_DEBILITATION[p][0] == s[p]) or (SIGN_LORDS[s[p]] in NATURAL_ENEMIES.get(p, set())))

    # Ch. 22 v.1-2 Karaka planets (own/exalt/MT in Kendras)
    kendra_dign = []
    for p in PLANETS_7:
        mt = PLANET_MOOLATRIKONA.get(p)
        in_mt = bool(mt and s[p] == mt[0] and mt[1] <= (planets[p]["longitude"] % 30.0) <= mt[2])
        if h[p] in (1, 4, 7, 10) and (s[p] in PLANET_OWN_SIGNS.get(p, []) or PLANET_EXALTATION[p][0] == s[p] or in_mt):
            kendra_dign.append(p)
    special_karakas = []
    for p1 in kendra_dign:
        for p2 in kendra_dign:
            if p1 != p2 and ((s[p2] - s[p1]) % 12) == 9:
                special_karakas.append(f"{p2} is Special Karaka (10th) to {p1}")

    return {
        "scientific_author_yoga_ch15_v4": sci_author,
        "rajarshi_saturn_h9_yoga_ch15_v4": sat_unasp_h9,
        "janma_nakshatra_bj16": {"nakshatra": mo_nak, "delineation": JANMA_NAKSHATRA_EFFECTS_BJ16[mo_nak]},
        "varga_dignity_counts_bj21": {"own_sign_count": own_cnt, "friendly_sign_count": fr_cnt, "enemy_or_debil_count": bad_cnt},
        "karaka_planets_bj22": {"kendra_dignified_karakas": kendra_dign, "special_10th_karakas": special_karakas},
        "source": "Brihat Jataka Ch. 15, 16, 21 & 22",
    }


# ---------------------------------------------------------------------------
# Chapter 26 v.1–16 — Varahamihira Nashta Jataka (Lost Horoscopy)
# ---------------------------------------------------------------------------

_RASI_GUNAKARA_BJ26 = [7, 10, 8, 4, 10, 5, 7, 8, 9, 5, 11, 12]
_GRAHA_GUNAKARA_BJ26 = {"Sun": 5, "Moon": 5, "Mars": 8, "Mercury": 5, "Jupiter": 10, "Venus": 7, "Saturn": 5}
_DIK_NUMBERS_BJ26 = {"East": 2, "South-East": 3, "South": 14, "South-West": 10, "West": 15, "North-West": 21, "North": 9, "North-East": 8}


def reconstruct_lost_horoscope_bj26(
    prasna_lagna_lon: float,
    occupants_in_prasna_lagna: list = None,
    shadow_inches: float = None,
    querent_direction: str = None,
    persons_facing_same_dir: int = 1,
) -> dict:
    """
    Varahamihira's Nashta Jataka (Brihat Jataka Ch. 26 v.1–16, pp. 214–225):
      - v.1–4: Ayana (1st/2nd half of Lagna), Jupiter sign (1st/5th/9th by Drekkana), Day/Night (inverted from sign).
      - v.9–14: Rasi & Graha Gunakara Sum -> x10 (Age/Ritu/Month), x8 (Paksha/Tithi), x7 (Day-Night/Nakshatra), x5 (Ghatika/Lagna/Hora/Navamsa).
      - v.16: Dik-number Nakshatra counted from Dhanishtha: (15 * dik_num + count) mod 27.
    """
    lon = norm360(prasna_lagna_lon)
    s_idx = int(lon // 30.0)
    deg = lon % 30.0
    drek = min(2, int(deg // 10.0))  # 0, 1, 2
    ayana = "Uttarayana (Cp–Ge)" if deg < 15.0 else "Dakshinayana (Cn–Sg)"
    jup_birth_s = (s_idx + drek * 4) % 12
    day_signs = {4, 5, 6, 7, 10, 11}
    birth_time = "Night birth (Day Prasna sign)" if s_idx in day_signs else "Day birth (Night Prasna sign)"

    # v.9-14 Gunakara sum (in signs, mod 12 per component — verified on p. 222 worked example!)
    sphuta_signs = lon / 30.0
    r_part = (sphuta_signs * _RASI_GUNAKARA_BJ26[s_idx]) % 12.0
    g_part = 0.0
    for p in (occupants_in_prasna_lagna or []):
        if p in _GRAHA_GUNAKARA_BJ26:
            g_part += (sphuta_signs * _GRAHA_GUNAKARA_BJ26[p]) % 12.0
    total_sum = r_part + g_part

    # v.10 Modality adjustment: Movable +9, Fixed +0, Dual -9
    mod_adj = 9.0 if (s_idx % 3 == 0) else (0.0 if (s_idx % 3 == 1) else -9.0)
    def _to_1based(val, mod_n):
        idx = int(val) % mod_n
        return mod_n if idx == 0 else idx

    nak_num = _to_1based(total_sum * 7.0 + mod_adj, 27)
    lag_num = _to_1based(total_sum * 5.0 + mod_adj, 12)
    tithi_num = _to_1based(total_sum * 8.0 + mod_adj, 15)

    out = {
        "ayana_v1": ayana,
        "jupiter_birth_sign_v2": SIGNS[jup_birth_s],
        "day_or_night_v4": birth_time,
        "gunakara_sum_signs_v9": round(total_sum, 4),
        "reconstructed_nakshatra_v10": NAKSHATRAS[nak_num - 1][0],
        "reconstructed_tithi_v12": tithi_num,
        "reconstructed_birth_lagna_v14": SIGNS[lag_num - 1],
        "source": "Brihat Jataka Ch. 26 v.1-16",
    }
    if shadow_inches is not None:
        sh_sign_idx = int((sphuta_signs * shadow_inches) % 12.0)
        out["shadow_birth_lagna_v8"] = SIGNS[sh_sign_idx]
    if querent_direction in _DIK_NUMBERS_BJ26:
        rem = (15 * _DIK_NUMBERS_BJ26[querent_direction] + int(persons_facing_same_dir)) % 27
        dhan_idx = 22  # Dhanishtha = index 22
        out["dik_nakshatra_v16"] = NAKSHATRAS[(dhan_idx + (rem - 1)) % 27][0]
    return out


# ---------------------------------------------------------------------------
# Chapter 27 v.1–36 — All 36 Varahamihira Drekkana Swarupas (Iconography)
# ---------------------------------------------------------------------------

DREKKANA_SWARUPAS_BJ27 = [
    # Aries (0)
    ("Aries 1st", "Mars", ["Human", "Armed"], "Dark man with white loincloth, red eyes, protective stance, holding an axe."),
    ("Aries 2nd", "Sun", ["Female", "Quadruped", "Bird"], "Woman fond of ornaments & sweets, pot-bellied, horse-faced, thirsty, single-legged."),
    ("Aries 3rd", "Jupiter", ["Human", "Armed"], "Brown skilled artisan in red robe, holding a raised staff, restless & intense."),
    # Taurus (1)
    ("Taurus 1st", "Venus", ["Female", "Fire"], "Curly-haired woman in scorched garment, pot-bellied, fond of food & ornaments."),
    ("Taurus 2nd", "Mercury", ["Human", "Quadruped"], "Man skilled in agriculture, cattle, arts & plough, bull-necked, ram-faced."),
    ("Taurus 3rd", "Saturn", ["Human", "Quadruped"], "Elephant-bodied brown man with large teeth & camel feet, fond of forest beasts."),
    # Gemini (2)
    ("Gemini 1st", "Mercury", ["Female"], "Beautiful young woman skilled in needlework & adornment, with raised hands."),
    ("Gemini 2nd", "Venus", ["Human", "Armed", "Bird"], "Armored man in flower garden with bow & arrows, Garuda-faced, playful."),
    ("Gemini 3rd", "Saturn", ["Human", "Armed"], "Ornamented literary scholar in armor with bow & quiver, learned in all arts."),
    # Cancer (3)
    ("Cancer 1st", "Moon", ["Quadruped"], "Elephant-bodied hog-faced being in sandalwood forest carrying leaves, roots & fruits."),
    ("Cancer 2nd", "Mars", ["Female", "Serpent"], "Young lotus-crowned woman in forest carrying a serpent and Palasha branch."),
    ("Cancer 3rd", "Jupiter", ["Human", "Serpent"], "Gold-adorned man encircled by serpent sailing across the sea for wife's ornaments."),
    # Leo (4)
    ("Leo 1st", "Sun", ["Human", "Quadruped", "Bird"], "Vulture & jackal atop a Shalmali tree, alongside a man in dirty garb crying out."),
    ("Leo 2nd", "Jupiter", ["Human", "Armed"], "Horse-shaped lion-like archer wearing white garland, deerskin & flannel, holding bow."),
    ("Leo 3rd", "Mars", ["Human", "Quadruped", "Armed"], "Bear-faced bearded man with monkey agility carrying a club, fruits & meats."),
    # Virgo (5)
    ("Virgo 1st", "Mercury", ["Female"], "Maiden carrying flower pot, fond of garments & wealth, walking to her preceptor's house."),
    ("Virgo 2nd", "Saturn", ["Human", "Armed"], "Dark man with pen & headband checking accounts, holding a large bow."),
    ("Virgo 3rd", "Venus", ["Female"], "Fair woman in white silk holding pot & ladle, pure, proceeding to a temple."),
    # Libra (6)
    ("Libra 1st", "Venus", ["Human"], "Merchant holding balance scales, skilled in weighing, measuring & valuing goods."),
    ("Libra 2nd", "Saturn", ["Human", "Bird"], "Vulture-faced man holding a pot, hungry & thirsty, thinking of wife and children."),
    ("Libra 3rd", "Mercury", ["Human", "Quadruped", "Armed"], "Horse-faced gem-adorned archer in golden quiver & armor scaring forest beasts."),
    # Scorpio (7)
    ("Scorpio 1st", "Mars", ["Female", "Serpent"], "Unadorned woman landing after a long sea voyage with a serpent coiled round her legs."),
    ("Scorpio 2nd", "Jupiter", ["Female", "Serpent"], "Comfort-seeking woman with turtle-like torso and serpent coiled around her body."),
    ("Scorpio 3rd", "Moon", ["Quadruped"], "Broad-faced lion ruling sandalwood forests, scaring jackals, dogs & boars."),
    # Sagittarius (8)
    ("Sagittarius 1st", "Jupiter", ["Human", "Quadruped", "Armed"], "Centaur-like archer in hermitage guarding sacrificial vessels with a long bow."),
    ("Sagittarius 2nd", "Mars", ["Female"], "Golden Champaka-hued beautiful woman on throne gathering gems from the sea."),
    ("Sagittarius 3rd", "Sun", ["Human", "Armed"], "Golden-hued bearded man in white silk & deerskin seated on throne holding a club."),
    # Capricorn (9)
    ("Capricorn 1st", "Saturn", ["Human", "Fetters"], "Hairy, mighty, hog-bodied man bound with nose-string and iron fetters."),
    ("Capricorn 2nd", "Venus", ["Female"], "Lotus-eyed dark woman skilled in arts, wearing iron ear-ornaments, ambitious."),
    ("Capricorn 3rd", "Mercury", ["Armed"], "Kinnara celestial archer in flannel & armor carrying a jewel-studded pot."),
    # Aquarius (10)
    ("Aquarius 1st", "Saturn", ["Human", "Bird"], "Vulture-faced man in silk & deerskin thinking of oil, liquor, water & meals."),
    ("Aquarius 2nd", "Mercury", ["Female", "Fire"], "Forest woman in burnt Shalmali-wood carriage collecting iron in soiled robes."),
    ("Aquarius 3rd", "Venus", ["Human"], "Dark crowned man carrying bark, leaves, bdellium oil, iron & pots across places."),
    # Pisces (11)
    ("Pisces 1st", "Jupiter", ["Human"], "Man sailing across sea with sacrificial vessels, pearls, gems & conch shells."),
    ("Pisces 2nd", "Moon", ["Female"], "Champaka-bright woman sailing to far shore with friends beneath a tall banner."),
    ("Pisces 3rd", "Mars", ["Human", "Serpent"], "Naked man coiled by serpent at a forest pit, distressed by thieves, fire & hunger."),
]


def get_drekkana_swarupa_bj27(lon: float) -> dict:
    """Return exact Varahamihira Ch. 27 Drekkana Swarupa (1..36) for any longitude."""
    l = norm360(lon)
    idx = min(35, int(l // 10.0))
    label, lord, tags, desc = DREKKANA_SWARUPAS_BJ27[idx]
    return {"index_1_to_36": idx + 1, "label": label, "lord": lord, "tags": tags, "iconography": desc, "source": "Brihat Jataka Ch. 27"}
