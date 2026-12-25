"""
P.V.R. Narasimha Rao — Vedic Astrology: An Integrated Approach (Part 1, Chapters 1–15) Engine.

Implements verbatim, unambiguous rules and worked-example algorithms from:
  - Ch. 7.3.5 & Ch. 13.4.2 (Paaka Lagna & Family-Member Divisional Lagnas in D-3, D-7, D-12)
  - Ch. 9.5 (PVR Graha Arudhas with 1st/7th -> 10th exception, verified on Chart 1 Ex. 30)
  - Ch. 11.6 & Ch. 13.5 (20 additional classical yogas including Tapaswi, Vishnu, Siva,
                         Trilochana, Chandikaa, Bhaarathi, Amsaavatara, Devendra, Indra,
                         Ravi, Bhaaskara, Kulavardhana, Gandharva, Go, Vidyut, Chapa,
                         Pushkala, Makuta, Jaya, Guru-Mangala)
  - Ch. 14.3–14.5 (Table 32 Shiva-motion 8th house, Rudra, Trishoola Rasis, Maheswara with
                   all 3 exceptions, Table 34 Paramaayush Reckoner, 8th-Lord Longevity Method)
  - Ch. 15.5.1–15.5.2 (Exact 5-step Stronger Co-Lord & 6-step Stronger Rasi comparators)
"""

from .constants import (
    SIGNS, SIGN_LORDS, SIGN_MODALITIES, PLANETS_7, PLANETS_9,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_OWN_SIGNS, PLANET_MOOLATRIKONA,
)
from .strengths import graha_drishti_houses, rasi_drishti_signs, planet_dignity


def _adv_in_sign(p: str, planets: dict) -> float:
    d = float(planets[p].get("degree_in_sign", planets[p]["longitude"] % 30.0))
    return (30.0 - d) if p in ("Rahu", "Ketu") else d


def stronger_co_lord_pvr15(sign_idx: int, planets: dict) -> str:
    """
    Exact 5-step Stronger Co-Lord comparator (PVR Ch. 15.5.1, pp. 201-203):
      Basic rule: If one co-lord occupies sign_idx and the other does not, take the OTHER planet.
      1. More conjoined planets (in its sign).
      2. Higher count of {Jupiter, Mercury, dispositor} conjoining or aspecting by Rasi Drishti.
      3. Exalted planet beats non-exalted.
      4. Natural sign strength: Dual (2) > Fixed (1) > Movable (0).
      5. Higher advancement in sign (30 - deg for Rahu/Ketu).
    """
    co_map = {7: ("Mars", "Ketu"), 10: ("Saturn", "Rahu")}
    if sign_idx not in co_map:
        return SIGN_LORDS[sign_idx]
    p1, p2 = co_map[sign_idx]
    s1, s2 = planets[p1]["sign_index"], planets[p2]["sign_index"]

    if (s1 == sign_idx) != (s2 == sign_idx):
        return p2 if s1 == sign_idx else p1

    c1 = sum(1 for q in PLANETS_9 if q != p1 and planets[q]["sign_index"] == s1)
    c2 = sum(1 for q in PLANETS_9 if q != p2 and planets[q]["sign_index"] == s2)
    if c1 != c2:
        return p1 if c1 > c2 else p2

    def _jmd_score(pl_n, pl_s):
        disp = SIGN_LORDS[pl_s]
        asping = set(rasi_drishti_signs(pl_s)) | {pl_s}
        cnt = 0
        for check_p in ("Jupiter", "Mercury", disp):
            if check_p != pl_n and planets[check_p]["sign_index"] in asping:
                cnt += 1
        return cnt

    j1, j2 = _jmd_score(p1, s1), _jmd_score(p2, s2)
    if j1 != j2:
        return p1 if j1 > j2 else p2

    e1 = (PLANET_EXALTATION.get(p1, (-1, 0))[0] == s1)
    e2 = (PLANET_EXALTATION.get(p2, (-1, 0))[0] == s2)
    if e1 != e2:
        return p1 if e1 else p2

    if (s1 % 3) != (s2 % 3):
        return p1 if (s1 % 3) > (s2 % 3) else p2

    return p1 if _adv_in_sign(p1, planets) >= _adv_in_sign(p2, planets) else p2


def stronger_rasi_pvr15(s1: int, s2: int, planets: dict) -> int:
    """
    Exact 6-step Stronger Rasi comparator (PVR Ch. 15.5.2, pp. 203-204):
      1. More planets occupying the sign.
      2. Higher count of {Jupiter, Mercury, sign's lord(s)} occupying or aspecting by Rasi Drishti.
      3. Sign containing an exalted planet beats one without.
      4. Sign whose lord sits in a sign of DIFFERENT oddity beats one with SAME oddity.
      5. Natural strength: Dual (2) > Fixed (1) > Movable (0).
      6. Higher advancement in sign of the sign's primary lord.
    """
    occ1 = [p for p in PLANETS_9 if planets[p]["sign_index"] == s1]
    occ2 = [p for p in PLANETS_9 if planets[p]["sign_index"] == s2]
    if len(occ1) != len(occ2):
        return s1 if len(occ1) > len(occ2) else s2

    def _rasi_jmd(si):
        asping = set(rasi_drishti_signs(si)) | {si}
        lords = [SIGN_LORDS[si]]
        if si == 7:
            lords.append("Ketu")
        elif si == 10:
            lords.append("Rahu")
        cnt = 0
        for ref in ("Jupiter", "Mercury"):
            if planets[ref]["sign_index"] in asping:
                cnt += 1
        if any(planets[ld]["sign_index"] in asping for ld in lords):
            cnt += 1
        return cnt

    j1, j2 = _rasi_jmd(s1), _rasi_jmd(s2)
    if j1 != j2:
        return s1 if j1 > j2 else s2

    ex1 = any(PLANET_EXALTATION.get(p, (-1, 0))[0] == s1 for p in occ1)
    ex2 = any(PLANET_EXALTATION.get(p, (-1, 0))[0] == s2 for p in occ2)
    if ex1 != ex2:
        return s1 if ex1 else s2

    l1 = stronger_co_lord_pvr15(s1, planets)
    l2 = stronger_co_lord_pvr15(s2, planets)
    diff_odd1 = (planets[l1]["sign_index"] % 2) != (s1 % 2)
    diff_odd2 = (planets[l2]["sign_index"] % 2) != (s2 % 2)
    if diff_odd1 != diff_odd2:
        return s1 if diff_odd1 else s2

    if (s1 % 3) != (s2 % 3):
        return s1 if (s1 % 3) > (s2 % 3) else s2

    return s1 if _adv_in_sign(l1, planets) >= _adv_in_sign(l2, planets) else s2


def compute_graha_arudhas_pvr9(planets: dict) -> dict:
    """Planetary Arudhas (Graha Arudhas) per PVR Ch. 9.5 (WITH 1st/7th -> 10th exception)."""
    out = {}
    for p in PLANETS_9:
        ps = planets[p]["sign_index"]
        owns = PLANET_OWN_SIGNS.get(p, [])
        own_s = owns[0] if len(owns) == 1 else stronger_rasi_pvr15(owns[0], owns[1], planets)
        dist = (own_s - ps) % 12
        ga = (own_s + dist) % 12
        rel = (ga - ps) % 12
        if rel in (0, 6):
            ga = (ga + 9) % 12
        out[p] = {
            "planet_sign": SIGNS[ps],
            "stronger_own_sign": SIGNS[own_s],
            "graha_arudha_sign_index": ga,
            "graha_arudha_sign": SIGNS[ga],
            "source": "PVR Ch. 9.5",
        }
    return out


def compute_paaka_and_family_lagnas_pvr13(asc_sign: int, planets: dict, vargas: dict) -> dict:
    """Paaka Lagna (Ch. 7.3.5) and Family-Member Divisional Lagnas in D-12, D-3, D-7 (Ch. 13.4.2)."""
    l1 = SIGN_LORDS[asc_sign]
    paaka_s = planets[l1]["sign_index"]

    def _d_lord_sign(vkey: str, house_1based: int, step: int = 1) -> dict:
        v_asc = vargas[vkey]["asc_sign"]
        v_pl = vargas[vkey]["planets"]
        target_s = (v_asc + step * (house_1based - 1)) % 12
        fake_vpl = {p: {"sign_index": v_pl[p], "longitude": v_pl[p] * 30.0 + 15.0} for p in PLANETS_9}
        ld = stronger_co_lord_pvr15(target_s, fake_vpl)
        ld_s = v_pl[ld]
        return {"house_sign": SIGNS[target_s], "lord": ld, "member_lagna_sign": SIGNS[ld_s], "member_lagna_index": ld_s}

    d3_step = 1 if (vargas["D-3"]["asc_sign"] % 2 == 0) else -1
    d7_step = 1 if (vargas["D-7"]["asc_sign"] % 2 == 0) else -1

    return {
        "paaka_lagna": {"lord": l1, "sign_index": paaka_s, "sign": SIGNS[paaka_s], "house": ((paaka_s - asc_sign) % 12) + 1},
        "d12_parents": {
            "father_9th_lord": _d_lord_sign("D-12", 9, 1),
            "mother_4th_lord": _d_lord_sign("D-12", 4, 1),
        },
        "d3_siblings": {
            "direction": "Forward (Odd D-3 Lagna)" if d3_step == 1 else "Reverse (Even D-3 Lagna)",
            "younger_1_3rd_lord": _d_lord_sign("D-3", 3, d3_step),
            "younger_2_5th_lord": _d_lord_sign("D-3", 5, d3_step),
            "elder_1_11th_lord":  _d_lord_sign("D-3", 11, d3_step),
        },
        "d7_children": {
            "direction": "Forward (Odd D-7 Lagna)" if d7_step == 1 else "Reverse (Even D-7 Lagna)",
            "child_1_5th_lord": _d_lord_sign("D-7", 5, d7_step),
            "child_2_7th_lord": _d_lord_sign("D-7", 7, d7_step),
            "child_3_9th_lord": _d_lord_sign("D-7", 9, d7_step),
        },
        "source": "PVR Ch. 7.3.5 & Ch. 13.4.2",
    }


def detect_pvr_yogas_ch11_13(
    asc_sign: int, planets: dict, vargas: dict, shadbala: dict, chara_karakas: list = None,
) -> list:
    """Detect all 20 additional classical yogas documented in PVR Ch. 11.6 & Ch. 13.5."""
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    l = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    d9 = vargas["D-9"]["planets"]

    def _exalt(p): return PLANET_EXALTATION.get(p, (-1, 0))[0] == s[p]
    def _debil(p): return PLANET_DEBILITATION.get(p, (-1, 0))[0] == s[p]
    def _mt(p):
        mt = PLANET_MOOLATRIKONA.get(p)
        return bool(mt and s[p] == mt[0] and mt[1] <= (planets[p]["longitude"] % 30.0) <= mt[2])
    def _rasi_linked(p1, p2):
        return (s[p1] == s[p2]) or (s[p2] in rasi_drishti_signs(s[p1]))
    def _graha_linked(p1, p2):
        return (s[p1] == s[p2]) or (h[p2] in graha_drishti_houses(p1, h[p1])) or (h[p1] in graha_drishti_houses(p2, h[p2]))

    out = []
    def add(name, cat, involved, effect, src):
        out.append({"name": name, "category": cat, "planets": involved, "effect": effect, "source": src})

    sat_ke_ve = ("Saturn", "Ketu", "Venus")
    pair_conj = (s["Saturn"] == s["Ketu"]) or (s["Saturn"] == s["Venus"]) or (s["Ketu"] == s["Venus"])
    all_linked = _rasi_linked("Saturn", "Ketu") and _rasi_linked("Saturn", "Venus") and _rasi_linked("Ketu", "Venus")
    all_g_linked = (
        (s["Saturn"] == s["Ketu"] and (h["Saturn"] in graha_drishti_houses("Venus", h["Venus"]) or h["Venus"] in graha_drishti_houses("Saturn", h["Saturn"])))
        or (s["Saturn"] == s["Venus"] and (h["Saturn"] in graha_drishti_houses("Ketu", h["Ketu"])))
        or (s["Ketu"] == s["Venus"] and (h["Venus"] in graha_drishti_houses("Saturn", h["Saturn"])))
    )
    if pair_conj and (all_linked or all_g_linked):
        ak = chara_karakas[0]["planet"] if chara_karakas else None
        ak_note = " Amplified by Atmakaraka involvement (continuation of past-life tapas)!" if (ak and (ak in sat_ke_ve or any(_rasi_linked(ak, x) for x in sat_ke_ve))) else ""
        add("Tapaswi Yoga", "Spiritual / Research Yoga", list(sat_ke_ve),
            f"Saturn, Ketu, and Venus mutually linked: deep single-minded tapas, austerity, research & discovery.{ak_note}", "PVR Ch. 13.5 p. 174")

    if s["Jupiter"] == s["Mars"] or ((s["Mars"] - s["Jupiter"]) % 12) == 6:
        add("Guru-Mangala Yoga", "Dharmic Energy Yoga", ["Jupiter", "Mars"],
            "Jupiter and Mars conjoined or mutually 7th: righteous energy channeled into dharmic action.", "PVR Ch. 11.6 p. 125")

    l9_d9_lord = SIGN_LORDS[d9[l[9]]]
    if h[l[9]] == 2 and h[l[10]] == 2 and h[l9_d9_lord] == 2:
        add("Vishnu Yoga", "Fortune Yoga", sorted({l[9], l[10], l9_d9_lord}),
            "9th lord, 10th lord & 9th lord's Navamsa dispositor all in H2: fortunate, learned, long-lived.", "PVR Ch. 11.6 p. 130")

    if h[l[5]] == 9 and h[l[9]] == 10 and h[l[10]] == 5:
        add("Siva Yoga", "Raja Yoga", sorted({l[5], l[9], l[10]}),
            "5th lord in H9, 9th lord in H10, 10th lord in H5: wise, virtuous conqueror/leader.", "PVR Ch. 11.6 p. 130")

    if len({s["Sun"], s["Moon"], s["Mars"]}) == 3 and ((s["Moon"] - s["Sun"]) % 4 == 0) and ((s["Mars"] - s["Sun"]) % 4 == 0):
        add("Trilochana Yoga", "Raja Yoga", ["Sun", "Moon", "Mars"],
            "Sun, Moon, and Mars in mutual trines: wealthy, intelligent, long-lived, victorious over rivals.", "PVR Ch. 11.6 p. 130")

    l6_d9, l9_d9 = SIGN_LORDS[d9[l[6]]], SIGN_LORDS[d9[l[9]]]
    if (asc_sign % 3 == 1) and (1 in graha_drishti_houses(l[6], h[l[6]])) and s["Sun"] == s[l6_d9] and s["Sun"] == s[l9_d9]:
        add("Chandikaa Yoga", "Power Yoga", sorted({"Sun", l[6], l6_d9, l9_d9}),
            "Fixed Lagna aspected by 6th lord; Sun conjoins D-9 dispositors of 6th & 9th lords: bold, charitable, famous.", "PVR Ch. 11.6 p. 130")

    for bh_h in (2, 5, 11):
        bh_d9_l = SIGN_LORDS[d9[l[bh_h]]]
        if _exalt(bh_d9_l) and s[bh_d9_l] == s[l[9]]:
            add("Bhaarathi Yoga", "Learning Yoga", sorted({bh_d9_l, l[9]}),
                f"Navamsa dispositor of H{bh_h} lord ({bh_d9_l}) exalted and conjoined 9th lord ({l[9]}): great scholar & fame.", "PVR Ch. 11.6 p. 131")
            break

    if h["Jupiter"] in (1, 4, 7, 10) and h["Venus"] in (1, 4, 7, 10) and h["Saturn"] in (1, 4, 7, 10) and _exalt("Saturn"):
        add("Amsaavatara Yoga", "Raja Yoga", ["Jupiter", "Venus", "Saturn"],
            "Jupiter, Venus, and exalted Saturn in Kendras: sovereign stature, learning & spotless reputation.", "PVR Ch. 11.6 p. 131")

    if (asc_sign % 3 == 1) and h[l[2]] == 10 and h[l[10]] == 2 and h[l[1]] == 11 and h[l[11]] == 1:
        add("Devendra Yoga", "Raja Yoga", sorted({l[1], l[2], l[10], l[11]}),
            "Fixed Lagna with H2–H10 and H1–H11 exchanges: handsome leader, long-lived and famous.", "PVR Ch. 11.6 p. 131")

    if h[l[5]] == 11 and h[l[11]] == 5 and h["Moon"] == 5:
        add("Indra Yoga", "Raja Yoga", sorted({l[5], l[11], "Moon"}),
            "H5–H11 exchange with Moon in H5: bold, famous, long-lived leadership.", "PVR Ch. 11.6 p. 131")

    if h["Sun"] == 10 and h[l[10]] == 3 and s[l[10]] == s["Saturn"]:
        add("Ravi Yoga", "Raja Yoga", sorted({"Sun", l[10], "Saturn"}),
            "Sun in H10 with 10th lord in H3 conjoined Saturn: learned, passionate, honored by authority.", "PVR Ch. 11.6 p. 131")

    if ((s["Moon"] - s["Sun"]) % 12) == 11 and ((s["Mercury"] - s["Sun"]) % 12) == 1 and (((s["Jupiter"] - s["Moon"]) % 12) in (4, 8)):
        add("Bhaaskara Yoga", "Learning & Wealth Yoga", ["Sun", "Moon", "Mercury", "Jupiter"],
            "Moon 12th from Sun, Mercury 2nd from Sun, Jupiter 5th/9th from Moon: wealthy, learned in Shastras, astrology & music.", "PVR Ch. 11.6 p. 132")

    h5_s = {(asc_sign + 4) % 12, (s["Moon"] + 4) % 12, (s["Sun"] + 4) % 12}
    if all(s[p] in h5_s for p in PLANETS_7):
        add("Kulavardhana Yoga", "Lineage Yoga", list(PLANETS_7),
            "All 7 planets occupy the 5th from Lagna, Moon, or Sun: brings enduring fame & prosperity to lineage.", "PVR Ch. 11.6 p. 132")

    if h[l[10]] in (3, 7, 11) and _graha_linked(l[1], "Jupiter") and _exalt("Sun") and h["Moon"] == 9:
        add("Gandharva Yoga", "Arts Yoga", sorted({l[10], l[1], "Jupiter", "Sun", "Moon"}),
            "10th lord in trine from H7, Lagna lord linked w/ Jupiter, exalted Sun, Moon H9: mastery & fame in fine arts.", "PVR Ch. 11.6 p. 132")

    if _mt("Jupiter") and s[l[2]] == s["Jupiter"] and _exalt(l[1]):
        add("Go Yoga", "Wealth Yoga", sorted({"Jupiter", l[2], l[1]}),
            "Jupiter in Moolatrikona with 2nd lord and exalted Lagna lord: wealthy, respected & noble lineage.", "PVR Ch. 11.6 p. 132")

    if _exalt(l[11]) and s[l[11]] == s["Venus"] and (((s["Venus"] - s[l[1]]) % 12) in (0, 3, 6, 9)):
        add("Vidyut Yoga", "Raja Yoga", sorted({l[11], "Venus", l[1]}),
            "Exalted 11th lord with Venus in Kendra from Lagna lord: sovereign wealth, pleasure & charity.", "PVR Ch. 11.6 p. 132")

    if h[l[4]] == 10 and h[l[10]] == 4 and _exalt(l[1]):
        add("Chapa Yoga (H4–H10 Exchange)", "Raja Yoga", sorted({l[4], l[10], l[1]}),
            "4th-10th exchange with exalted Lagna lord: high state service & command of wealth.", "PVR Ch. 11.6 p. 132")

    mo_disp = SIGN_LORDS[s["Moon"]]
    if s[l[1]] == s["Moon"] and (h[mo_disp] in (1, 4, 7, 10) or "Great Friend" in planet_dignity(mo_disp, planets)) and (1 in graha_drishti_houses(mo_disp, h[mo_disp])) and any(h[p] == 1 for p in PLANETS_7):
        add("Pushkala Yoga", "Wealth & Fame Yoga", sorted({l[1], "Moon", mo_disp}),
            "Lagna lord with Moon; Moon's dispositor in Kendra/Adhimitra aspecting occupied Lagna: eloquent, wealthy, famous.", "PVR Ch. 11.6 p. 133")

    nat_bens = {"Jupiter", "Venus", "Mercury"}
    if (((s["Jupiter"] - s[l[9]]) % 12) == 8) and any(((s[b] - s["Jupiter"]) % 12) == 8 for b in nat_bens) and h["Saturn"] == 10:
        add("Makuta Yoga", "Leadership Yoga", sorted({"Jupiter", l[9], "Saturn"}),
            "Jupiter 9th from 9th lord, benefic 9th from Jupiter, Saturn in H10: powerful leader commanding complex affairs.", "PVR Ch. 11.6 p. 133")

    if _exalt(l[10]) and _debil(l[6]):
        add("Jaya Yoga", "Victory Yoga", sorted({l[10], l[6]}),
            "10th lord exalted and 6th lord debilitated: happy, successful, victorious over rivals & long-lived.", "PVR Ch. 11.6 p. 133")

    return out


PVR_TABLE32_8TH_HOUSE = {
    0: 7, 1: 2, 2: 9, 3: 8, 4: 3, 5: 10,
    6: 1, 7: 8, 8: 3, 9: 2, 10: 9, 11: 4,
}

PVR_TABLE34_PARAMAAYUSH = {
    ("Short", "Short"): 32,   ("Medium", "Short"): 64,  ("Long", "Short"): 96,
    ("Short", "Medium"): 36,  ("Medium", "Medium"): 72, ("Long", "Medium"): 108,
    ("Short", "Long"): 40,    ("Medium", "Long"): 80,   ("Long", "Long"): 120,
}


def compute_rudra_trishoola_maheswara_pvr14(
    asc_sign: int, planets: dict, chara_karakas: list, special_lagnas: dict,
) -> dict:
    """Exact PVR Ch. 14.3–14.5 Rudra, Trishoola Rasis, Maheswara, Paramaayush & 8th-Lord Method."""
    planets = {p: {**planets[p], "degree_in_sign": planets[p].get("degree_in_sign", planets[p]["longitude"] % 30.0)} for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    nat_mals = {"Mars", "Saturn", "Rahu", "Ketu"}

    def _stronger_planet_rudra(p1: str, p2: str) -> str:
        if p1 == p2:
            return p1
        c1 = sum(1 for q in PLANETS_9 if q != p1 and s[q] == s[p1])
        c2 = sum(1 for q in PLANETS_9 if q != p2 and s[q] == s[p2])
        if c1 != c2:
            return p1 if c1 > c2 else p2
        d1 = (PLANET_EXALTATION.get(p1, (-1, 0))[0] == s[p1]) or (s[p1] in PLANET_OWN_SIGNS.get(p1, []))
        d2 = (PLANET_EXALTATION.get(p2, (-1, 0))[0] == s[p2]) or (s[p2] in PLANET_OWN_SIGNS.get(p2, []))
        if d1 != d2:
            return p1 if d1 else p2
        je1 = any(PLANET_EXALTATION.get(q, (-1, 0))[0] == s[p1] for q in PLANETS_7 if q != p1 and s[q] == s[p1])
        je2 = any(PLANET_EXALTATION.get(q, (-1, 0))[0] == s[p2] for q in PLANETS_7 if q != p2 and s[q] == s[p2])
        if je1 != je2:
            return p1 if je1 else p2
        a1 = sum(1 for q in PLANETS_9 if s[q] in rasi_drishti_signs(s[p1]))
        a2 = sum(1 for q in PLANETS_9 if s[q] in rasi_drishti_signs(s[p2]))
        if a1 != a2:
            return p1 if a1 > a2 else p2
        return p1 if _adv_in_sign(p1, planets) >= _adv_in_sign(p2, planets) else p2

    h8_lag_s = PVR_TABLE32_8TH_HOUSE[asc_sign]
    h8_7th_s = PVR_TABLE32_8TH_HOUSE[(asc_sign + 6) % 12]
    r_cand1 = stronger_co_lord_pvr15(h8_lag_s, planets)
    r_cand2 = stronger_co_lord_pvr15(h8_7th_s, planets)
    stronger_r = _stronger_planet_rudra(r_cand1, r_cand2)
    weaker_r = r_cand2 if stronger_r == r_cand1 else r_cand1
    w_dig = planet_dignity(weaker_r, planets)
    w_bad_sign = ("Debilitated" in w_dig or "Enemy" in w_dig)
    w_mal_inf = any(s[m] == s[weaker_r] or s[m] in rasi_drishti_signs(s[weaker_r]) for m in (nat_mals - {weaker_r}))
    afflicted_override = bool(w_bad_sign and w_mal_inf)
    rudra = weaker_r if afflicted_override else stronger_r
    trishoola = [SIGNS[(s[rudra] + k * 4) % 12] for k in range(3)]

    ak = chara_karakas[0]["planet"]
    ak_s = s[ak]
    h8_ak_s = (ak_s + 7) % 12
    node_in_ak_or_8 = (s["Rahu"] in (ak_s, h8_ak_s)) or (s["Ketu"] in (ak_s, h8_ak_s))
    if node_in_ak_or_8:
        m_s = (ak_s + 5) % 12
        m_note = "Exception 2 (Rahu/Ketu in AK or 8th -> 6th lord from AK)"
    else:
        m_s = h8_ak_s
        m_note = "Standard (8th lord from AK)"
    mah = stronger_co_lord_pvr15(m_s, planets)
    if (not node_in_ak_or_8) and (PLANET_EXALTATION.get(mah, (-1, 0))[0] == s[mah] or s[mah] in PLANET_OWN_SIGNS.get(mah, [])):
        m8 = stronger_co_lord_pvr15((s[mah] + 7) % 12, planets)
        m12 = stronger_co_lord_pvr15((s[mah] + 11) % 12, planets)
        mah = _stronger_planet_rudra(m8, m12)
        m_note = "Exception 1 (8th lord own/exalted -> stronger of 8th & 12th lords from it)"
    if mah == "Rahu":
        mah, m_note = "Mercury", m_note + " + Exception 3 (Rahu -> Mercury)"
    elif mah == "Ketu":
        mah, m_note = "Jupiter", m_note + " + Exception 3 (Ketu -> Jupiter)"

    def _cat(m1, m2):
        pr = {m1, m2}
        if m1 == m2:
            return "Long" if m1 == "Movable" else ("Short" if m1 == "Fixed" else "Medium")
        return "Medium" if pr == {"Movable", "Fixed"} else ("Short" if pr == {"Movable", "Dual"} else "Long")

    l1 = stronger_co_lord_pvr15(asc_sign, planets)
    p1_cat = _cat(SIGN_MODALITIES[s[l1]], SIGN_MODALITIES[s[r_cand1]])
    p2_cat = _cat(SIGN_MODALITIES[s["Moon"]], SIGN_MODALITIES[s["Saturn"]])
    hl_s = special_lagnas["Hora Lagna"]["sign_index"]
    p3_cat = _cat(SIGN_MODALITIES[asc_sign], SIGN_MODALITIES[hl_s])
    votes = [p1_cat, p2_cat, p3_cat]
    paramaayush = None
    dom_cat = p3_cat
    for c_name in ("Short", "Medium", "Long"):
        if votes.count(c_name) == 3:
            paramaayush = PVR_TABLE34_PARAMAAYUSH[(c_name, c_name)]
            dom_cat = c_name
            break
        if votes.count(c_name) == 2:
            odd_one = next(v for v in votes if v != c_name)
            paramaayush = PVR_TABLE34_PARAMAAYUSH[(c_name, odd_one)]
            dom_cat = c_name
            break
    if paramaayush is None:
        mo_h = ((s["Moon"] - asc_sign) % 12) + 1
        dom_cat = p2_cat if mo_h in (1, 7) else p3_cat
        paramaayush = {"Short": 36, "Medium": 72, "Long": 108}[dom_cat]

    ref_s = stronger_rasi_pvr15(asc_sign, (asc_sign + 6) % 12, planets)
    l8_ref = stronger_co_lord_pvr15((ref_s + 7) % 12, planets)
    h_l8_from_ref = ((s[l8_ref] - ref_s) % 12) + 1
    m8_cat = "Long" if h_l8_from_ref in (1, 4, 7, 10) else ("Medium" if h_l8_from_ref in (2, 5, 8, 11) else "Short")

    return {
        "rudra": rudra,
        "stronger_8th_lord": stronger_r,
        "afflicted_weaker_override": afflicted_override,
        "rudra_sign": SIGNS[s[rudra]],
        "trishoola_rasis": trishoola,
        "maheswara": mah,
        "maheswara_basis": m_note,
        "table32_three_pairs": {
            "pair1_l1_l8_table32": p1_cat,
            "pair2_moon_saturn": p2_cat,
            "pair3_lagna_hl": p3_cat,
            "category": dom_cat,
            "paramaayush_years_table34": paramaayush,
        },
        "eighth_lord_method_ch14_5": {
            "stronger_reference": SIGNS[ref_s],
            "eighth_lord": l8_ref,
            "house_from_ref": h_l8_from_ref,
            "category": m8_cat,
        },
        "source": "PVR Ch. 14.3-14.5 (Tables 32-34)",
    }
