"""
Brihat Parasara Hora Sastra (BPHS) Vol. 2 (G.S. Kapoor / Ranjan) — Chapters 73 to 80 Engine.

Implements verbatim, unambiguous rules from:
  - Ch. 73 (Effects of the Rays of Planets / Graha Rasmis v.1-23, pp. 905-911)
  - Ch. 74 (Sudarshana Chakra Saptavarga polarity shift v.15-16 & 3-distinct-sign applicability v.19-20)
  - Ch. 75 (Pancha Mahapurusha classical traits, stature & lifespan v.1-22)
  - Ch. 76 (Five Elements / Pancha Mahabhutas dominant element & debilitation inversion v.1-18)
  - Ch. 77 (Three Gunas: Sattwa/Rajas/Tamas & 4-class Uttama/Madhyama/Adhama/Udaseena v.1-15)
  - Ch. 78 (Lost Horoscopy / Nashta Jataka reconstruction from Prasna Lagna v.5-12)
  - Ch. 79 (Yogas Leading to Asceticism / Pravrajya v.2-15 & Planetary War relinquishment)
  - Ch. 80 (Female Horoscopy / Stri Jataka: polarity, 35-entry Trimsamsa matrix, 7th-lord spouse traits,
            Visha Kanya Yoga + v.46 cancellation, BPHS Manglik v.47-49 & Vedanta scholar v.52)
"""

from .constants import (
    SIGNS, SIGN_LORDS, PLANETS_7, PLANETS_9,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_OWN_SIGNS,
    NATURAL_FRIENDS, NATURAL_ENEMIES,
)
from .ephemeris import norm360
from .vargas import varga_sign
from .strengths import planet_dignity, graha_drishti_houses, check_combustion


# ---------------------------------------------------------------------------
# Chapter 73 — Planetary Rays (Graha Rasmis, v.1-23)
# ---------------------------------------------------------------------------

_MAX_RAYS_CH73 = {"Sun": 10.0, "Moon": 9.0, "Mars": 5.0, "Mercury": 5.0, "Jupiter": 7.0, "Venus": 8.0, "Saturn": 5.0}

_RAY_TIERS_CH73 = [
    (51.0, "Powerful Sovereign (Chakravarti) / Peak Distinction (Ch. 73 v.18, 20)"),
    (41.0, "High Administrative / Political Authority (Ch. 73 v.17)"),
    (31.0, "Minister / Senior Dignitary Supporting 100-1000 Persons (Ch. 73 v.16)"),
    (24.0, "Healthy, Powerful, Favored by Authority, Splendorous, Large Family (Ch. 73 v.15)"),
    (23.0, "Well-Cultured and Happy (Ch. 73 v.14)"),
    (22.0, "Charitable and Kind (Ch. 73 v.14)"),
    (21.0, "Maintainer and Protector of 50 Persons (Ch. 73 v.13)"),
    (20.0, "Blessed with a Large Family and Kinsmen (Ch. 73 v.13)"),
    (19.0, "Possessor of Name and Fame (Ch. 73 v.12)"),
    (18.0, "Maintainer of a Large Family (Ch. 73 v.12)"),
    (17.0, "Employer of Many Servants / Assistants (Ch. 73 v.11)"),
    (16.0, "Most Distinguished in the Family (Ch. 73 v.11)"),
    (15.0, "Head of Family, Proficient in Many Learnings, Virtuous (Ch. 73 v.10)"),
    (14.0, "Wealthy, Maintainer of Families, Learned & Traditional (Ch. 73 v.9)"),
    (11.0, "Modest Resources Requiring Steady Effort (Ch. 73 v.8)"),
    (6.0,  "Hardship / Heavy Toil Requiring Supportive Yogas (Ch. 73 v.8)"),
    (0.0,  "Low Ray Total — Relies on Other Chart Yogas & Effort (Ch. 73 v.8)"),
]


def compute_planetary_rays_bphs73(planets: dict) -> dict:
    """
    Exact Graha Rasmi (Planetary Rays) calculation per BPHS Vol. 2 Ch. 73 v.1-23 (pp. 905-911):
      - Base rays = (min(dist_from_debil, 360 - dist_from_debil) / 180) * max_rays.
      - Dignity multiplier (v.3-7): Exalted x3, Moolatrikona x2, Own x3/2, Great Friend x4/3,
        Friend x6/5, Neutral x1, Enemy x1/2, Great Enemy x2/5.
      - v.21 Direction: Ascending (Debil -> Exalt, 0 < diff < 180) gives fuller yield than Descending.
    """
    by_planet = {}
    total_net = 0.0
    for p in PLANETS_7:
        lon = norm360(planets[p]["longitude"])
        db_s, db_d = PLANET_DEBILITATION[p]
        db_lon = db_s * 30.0 + db_d
        diff = norm360(lon - db_lon)
        arc = diff if diff <= 180.0 else (360.0 - diff)
        ascending = (0.0 < diff < 180.0)
        base_r = (arc / 180.0) * _MAX_RAYS_CH73[p]

        dig = planet_dignity(p, planets)
        if "Exalted" in dig:        mult, m_lbl = 3.0,   "Exalted (x3)"
        elif "Moolatrikona" in dig: mult, m_lbl = 2.0,   "Moolatrikona (x2)"
        elif "Own Sign" in dig:     mult, m_lbl = 1.5,   "Own Sign (x3/2)"
        elif "Great Friend" in dig: mult, m_lbl = 4.0/3.0, "Great Friend (x4/3)"
        elif "Friend" in dig:       mult, m_lbl = 1.2,   "Friend (x6/5)"
        elif "Neutral" in dig:      mult, m_lbl = 1.0,   "Neutral (x1)"
        elif "Great Enemy" in dig:  mult, m_lbl = 0.4,   "Great Enemy (x2/5)"
        elif "Enemy" in dig:        mult, m_lbl = 0.5,   "Enemy (x1/2)"
        else:                       mult, m_lbl = 1.0,   "Debilitated (x1 base)"

        net_r = base_r * mult
        total_net += net_r
        by_planet[p] = {
            "base_rays": round(base_r, 3),
            "multiplier_label": m_lbl,
            "net_rays": round(net_r, 3),
            "motion_towards": "Ascending (Debil -> Exalt: Full — v.21)" if ascending else "Descending (Exalt -> Debil: Reduced — v.21)",
        }

    tier_desc = _RAY_TIERS_CH73[-1][1]
    for thresh, desc in _RAY_TIERS_CH73:
        if total_net >= thresh:
            tier_desc = desc
            break

    return {
        "by_planet": by_planet,
        "total_rays": round(total_net, 2),
        "tier_interpretation": tier_desc,
        "source": "BPHS Vol. 2 Ch. 73 v.1-23",
    }


# ---------------------------------------------------------------------------
# Chapter 74 — Sudarshana Chakra Applicability (v.19-20) & Saptavarga Shift (v.15-16)
# ---------------------------------------------------------------------------

def evaluate_sudarshana_bphs74(asc_sign: int, planets: dict, vargas: dict) -> dict:
    """
    BPHS Vol. 2 Ch. 74 v.15-16 & v.19-20 (pp. 915-920):
      - v.19-20: Sudarshana Chakra applies fully when Ascendant, Moon, and Sun occupy 3 distinct signs.
      - v.15-16: Count benefic vs. malefic Saptavarga (D-1, D-2, D-3, D-7, D-9, D-12, D-30) sign-lords;
        a malefic in majority benefic vargas loses malevolence (Medium/Auspicious), and vice versa.
    """
    sun_s = planets["Sun"]["sign_index"]
    moon_s = planets["Moon"]["sign_index"]
    distinct_3 = len({asc_sign, sun_s, moon_s}) == 3

    nat_bens = {"Jupiter", "Venus", "Mercury", "Moon"}
    sapt_keys = ("D-1", "D-2", "D-3", "D-7", "D-9", "D-12", "D-30")
    sapt_polarity = {}
    for p in PLANETS_9:
        ben_cnt = 0
        for vk in sapt_keys:
            vs = vargas[vk]["planets"][p]
            lord = SIGN_LORDS[vs]
            if lord in nat_bens or vs in PLANET_OWN_SIGNS.get(p, []) or PLANET_EXALTATION.get(p, (-1, 0))[0] == vs:
                ben_cnt += 1
        mal_cnt = 7 - ben_cnt
        is_nat_ben = p in nat_bens
        if is_nat_ben:
            eff = "Auspicious (Benefic in majority benefic Saptavargas)" if ben_cnt >= 4 else "Medium (Benefic weakened by malefic Saptavargas — v.15)"
        else:
            eff = "Auspicious/Medium (Malefic softened by majority benefic Saptavargas — v.15)" if ben_cnt >= 4 else "Inauspicious (Malefic in majority malefic Saptavargas)"
        sapt_polarity[p] = {"benefic_vargas": ben_cnt, "malefic_vargas": mal_cnt, "sudarshana_nature": eff}

    return {
        "fully_applicable_v19_20": distinct_3,
        "applicability_note": (
            "Ascendant, Moon, and Sun occupy 3 distinct signs: Sudarshana Chakra applies in full (Ch. 74 v.19)."
            if distinct_3 else
            "Two or more of Ascendant, Moon, and Sun share the same sign: judge primarily from the natal Lagna chart (Ch. 74 v.20)."
        ),
        "saptavarga_polarity_v15_16": sapt_polarity,
        "source": "BPHS Vol. 2 Ch. 74 v.15-20",
    }


# ---------------------------------------------------------------------------
# Chapter 75 — Pancha Mahapurusha Classical Features (v.1-22)
# ---------------------------------------------------------------------------

PANCHAMAHAPURUSHA_TRAITS_BPHS75 = {
    "Ruchaka": {"planet": "Mars",    "lifespan_classical": 70,  "traits": "Enthusiastic, spotless lustre, courageous, victorious over enemies, occult skill, discriminative (Ch. 75 v.3-7)."},
    "Bhadra":  {"planet": "Mercury", "lifespan_classical": 100, "traits": "Lion-like splendour, broad chest, learned in Shastras & Yoga, Sattwic, independent, supports family & friends (Ch. 75 v.8-12)."},
    "Hamsa":   {"planet": "Jupiter", "lifespan_classical": 100, "traits": "Swan-like voice, handsome, sharp intellect, righteous leadership, fond of water/pure pursuits (Ch. 75 v.13-16)."},
    "Malavya": {"planet": "Venus",   "lifespan_classical": 70,  "traits": "Moon-like lustre, graceful build, refined speech, artistic luxury and enduring happiness (Ch. 75 v.17-19)."},
    "Sasa":    {"planet": "Saturn",  "lifespan_classical": 70,  "traits": "Valorous, wise strategist who spots rivals' weaknesses, commands authority over regions & enterprises (Ch. 75 v.20-22)."},
}


# ---------------------------------------------------------------------------
# Chapters 76 & 77 — Five Elements (Pancha Mahabhutas) & Three Gunas
# ---------------------------------------------------------------------------

_ELEMENT_MAP_CH76 = {
    "Sun":     ("Fire",  "Gold-like lustre, sharp drive, victorious in ventures, lean & proud (Ch. 76 v.5-6, 11)."),
    "Mars":    ("Fire",  "Fiery drive, restless energy, sharp intellect, victorious over rivals (Ch. 76 v.2-6, 11)."),
    "Mercury": ("Earth", "Pleasant fragrance, fond of comforts, forgiving, deep voice, clean & religious (Ch. 76 v.2, 7, 12)."),
    "Jupiter": ("Ether", "Skilled in diplomacy & language, brilliant, learned, conversationalist, tall (Ch. 76 v.2, 8, 13)."),
    "Moon":    ("Water", "Lustrous, endures burdens, soft-spoken, many friends, tender & healthy (Ch. 76 v.5, 9, 14)."),
    "Venus":   ("Water", "Lustrous, refined, soft-spoken, enjoys fine food, learning & companionship (Ch. 76 v.2, 9, 14)."),
    "Saturn":  ("Air",   "Charitable yet intense/wandering, lean physique; if afflicted, vata/rheumatic strain (Ch. 76 v.2, 10, 15)."),
}

_GUNA_GROUPS_CH77 = {
    "Sattwa": ("Sun", "Moon", "Jupiter"),
    "Rajas":  ("Mercury", "Venus"),
    "Tamas":  ("Mars", "Saturn"),
}

_GUNA_CLASS_CH77 = {
    "Sattwa": ("Uttama (Most Excellent)", "Control of mind & senses, simplicity, truthfulness, patience, contentment (Ch. 77 v.5)."),
    "Rajas":  ("Madhyama (Intermediate)", "Valour, splendour, patience, cleverness, steadfastness, protecting the righteous (Ch. 77 v.6)."),
    "Tamas":  ("Adhama (Base / Inertial)", "Tendency toward inertia, service, greed or falsehood unless refined by discipline (Ch. 77 v.7)."),
    "Balanced": ("Udaseena (Neutral / Mixed)", "Commerce, agriculture, practical balance across all three Gunas (Ch. 77 v.8)."),
}


def evaluate_elements_and_gunas_bphs76_77(asc_sign: int, planets: dict, shadbala: dict) -> dict:
    """
    Evaluate dominant Element (BPHS Vol. 2 Ch. 76 v.1-17) and dominant Guna & 4-fold class
    (BPHS Vol. 2 Ch. 77 v.1-15) from planetary Shadbala strengths.
    """
    strongest_p = max(PLANETS_7, key=lambda p: shadbala[p]["strength_ratio"])
    elem_name, elem_desc = _ELEMENT_MAP_CH76[strongest_p]
    sp_h = ((planets[strongest_p]["sign_index"] - asc_sign) % 12) + 1
    sp_debil_or_dust = (PLANET_DEBILITATION[strongest_p][0] == planets[strongest_p]["sign_index"]) or (sp_h in (6, 8, 12))

    # Guna scores (average strength_ratio per Guna group)
    g_scores = {
        g: round(sum(shadbala[p]["strength_ratio"] for p in pls) / len(pls), 3)
        for g, pls in _GUNA_GROUPS_CH77.items()
    }
    ordered = sorted(g_scores.items(), key=lambda kv: kv[1], reverse=True)
    if (ordered[0][1] - ordered[-1][1]) < 0.08:
        dom_guna = "Balanced"
    else:
        dom_guna = ordered[0][0]
    g_class, g_desc = _GUNA_CLASS_CH77[dom_guna]

    return {
        "dominant_planet": strongest_p,
        "dominant_element": elem_name,
        "element_traits": elem_desc,
        "element_inversion_caveat_ch76_v17": sp_debil_or_dust,
        "guna_scores": g_scores,
        "dominant_guna": dom_guna,
        "guna_class_ch77": g_class,
        "guna_traits": g_desc,
        "source": "BPHS Vol. 2 Ch. 76-77",
    }


# ---------------------------------------------------------------------------
# Chapter 78 — Lost Horoscopy (Nashta Jataka, v.5-12)
# ---------------------------------------------------------------------------

_RITU_BY_DREK_LORD = {
    "Saturn":  ("Shishira", "Uttarayana"),
    "Venus":   ("Vasanta",  "Uttarayana"),
    "Sun":     ("Grishma",  "Uttarayana"),
    "Mars":    ("Grishma",  "Uttarayana"),
    "Moon":    ("Varsha",   "Dakshinayana"),
    "Mercury": ("Sharad",   "Dakshinayana"),
    "Jupiter": ("Hemanta",  "Dakshinayana"),
}

_RITU_SWAP_CH78_V7 = {"Mars": "Mercury", "Mercury": "Mars", "Moon": "Venus", "Venus": "Moon", "Jupiter": "Saturn", "Saturn": "Jupiter"}


def estimate_lost_horoscope_bphs78(
    prasna_asc_lon: float, prasna_jup_sign: int, approx_age: int, query_year: int,
) -> dict:
    """
    Lost Horoscopy (Nashta Jataka) reconstruction from Prasna Lagna (BPHS Vol. 2 Ch. 78 v.5-12, pp. 938-941):
      - Birth Jupiter sign = Prasna Lagna Dwadasamsa (D-12) sign; birth year chosen via Jupiter's 12y cycle nearest approx_age.
      - Ayana = 1st Hora (0-15°) -> Uttarayana, 2nd Hora (15-30°) -> Dakshinayana.
      - Ritu = Drekkana lord (with v.7 swap if Ayana & Ritu contradict).
      - Month = 1st half (0-5°) or 2nd half (5-10°) of the Drekkana.
    """
    lon = norm360(prasna_asc_lon)
    deg = lon % 30.0
    birth_jup_s = varga_sign(lon, 12)
    base_diff = (prasna_jup_sign - birth_jup_s) % 12
    # Find non-negative k such that base_diff + 12*k is closest to approx_age
    best_age = min((base_diff + 12 * k for k in range(10)), key=lambda a: abs(a - approx_age))
    est_birth_year = query_year - best_age

    ayana = "Uttarayana (Northern Course)" if deg < 15.0 else "Dakshinayana (Southern Course)"
    ayana_key = "Uttarayana" if deg < 15.0 else "Dakshinayana"
    drek_s = varga_sign(lon, 3)
    drek_lord = SIGN_LORDS[drek_s]
    ritu, ritu_ayana = _RITU_BY_DREK_LORD[drek_lord]
    swapped = False
    if ritu_ayana != ayana_key and drek_lord in _RITU_SWAP_CH78_V7:
        drek_lord = _RITU_SWAP_CH78_V7[drek_lord]
        ritu, _ = _RITU_BY_DREK_LORD[drek_lord]
        swapped = True

    drek_pos = deg % 10.0
    month_half = "1st month of Ritu" if drek_pos < 5.0 else "2nd month of Ritu"
    return {
        "birth_jupiter_sign": SIGNS[birth_jup_s],
        "estimated_age": best_age,
        "estimated_birth_year": est_birth_year,
        "ayana": ayana,
        "drekkana_lord": drek_lord,
        "ritu": ritu,
        "v7_contradiction_swap_applied": swapped,
        "month_indicator": month_half,
        "source": "BPHS Vol. 2 Ch. 78 v.5-12",
    }


# ---------------------------------------------------------------------------
# Chapter 79 — Yogas Leading to Asceticism (Pravrajya Yogas, v.2-15)
# ---------------------------------------------------------------------------

_HOLY_ORDER_CH79 = {
    "Sun":     "Tapasvi (Devout Penance / Vanaprastha)",
    "Moon":    "Kapali (Tantric / Devotional Renunciate)",
    "Mars":    "Red-Robed Ascetic (Raktapata / Shakya)",
    "Mercury": "Dandi (Staff-Bearing Scholar Ascetic / Jeevika)",
    "Jupiter": "Yati / Bhikshu (Scriptural Monk)",
    "Venus":   "Chakra-Keeper / Charaka (Wandering Devotee)",
    "Saturn":  "Naked Sanyasin / Nirgrantha (Austere Renunciate)",
}


def evaluate_asceticism_bphs79(
    asc_sign: int, planets: dict, vargas: dict, shadbala: dict, planetary_wars: list = None,
) -> dict:
    """Evaluate all BPHS Vol. 2 Ch. 79 (v.2-15) Pravrajya / Asceticism Yogas & Cancellations."""
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_7}
    s = {p: planets[p]["sign_index"] for p in PLANETS_7}
    war_losers = {w["loser"] for w in (planetary_wars or []) if "loser" in w}
    yogas = []

    # v.2-5 & v.10: 4+ planets in one sign
    by_sign = {}
    for p in PLANETS_7:
        by_sign.setdefault(s[p], []).append(p)
    for si, cluster in by_sign.items():
        if len(cluster) >= 4:
            strongest = max(cluster, key=lambda p: shadbala[p]["total_virupas"])
            comb = check_combustion(strongest, planets)["combust"]
            defeated = strongest in war_losers
            if comb and "Sun" in cluster:
                order = _HOLY_ORDER_CH79["Sun"]
                status = "Modified by Combustion (v.5 -> Sun's Tapasvi order)"
            elif comb:
                order = _HOLY_ORDER_CH79[strongest]
                status = "Reverence only — initiation blocked by combustion (v.4)"
            elif defeated:
                order = _HOLY_ORDER_CH79[strongest]
                status = "Initiated then relinquished due to Planetary War defeat (v.10)"
            else:
                order = _HOLY_ORDER_CH79[strongest]
                status = f"Active Pravrajya Yoga via strongest planet {strongest} (v.2-3)"
            yogas.append({"rule": "Ch. 79 v.2-5,10", "planets": cluster, "dominant": strongest, "holy_order": order, "status": status})

    # v.6-7: Moon sign lord & Saturn without other aspects
    mo_lord = SIGN_LORDS[s["Moon"]]
    if mo_lord != "Saturn":
        other_asp_ml = [q for q in PLANETS_7 if q not in (mo_lord, "Saturn") and h[mo_lord] in graha_drishti_houses(q, h[q])]
        if not other_asp_ml and (h["Saturn"] in graha_drishti_houses(mo_lord, h[mo_lord])):
            dom = mo_lord if shadbala[mo_lord]["total_virupas"] >= shadbala["Saturn"]["total_virupas"] else "Saturn"
            yogas.append({"rule": "Ch. 79 v.6", "planets": [mo_lord, "Saturn"], "dominant": dom, "holy_order": _HOLY_ORDER_CH79[dom], "status": "Active (Moon-sign lord unaspected by others aspects Saturn)"})
        if not other_asp_ml and (h[mo_lord] in graha_drishti_houses("Saturn", h["Saturn"])) and shadbala[mo_lord]["strength_ratio"] < 1.0:
            yogas.append({"rule": "Ch. 79 v.7", "planets": [mo_lord, "Saturn"], "dominant": "Saturn", "holy_order": _HOLY_ORDER_CH79["Saturn"], "status": "Active (Weak Moon-sign lord aspected only by Saturn)"})

    # v.8: Moon in Saturn D-3 OR Saturn/Mars D-9 aspected by Saturn
    mo_d3_lord = SIGN_LORDS[vargas["D-3"]["planets"]["Moon"]]
    mo_d9_lord = SIGN_LORDS[vargas["D-9"]["planets"]["Moon"]]
    if (mo_d3_lord == "Saturn" or mo_d9_lord in ("Saturn", "Mars")) and (h["Moon"] in graha_drishti_houses("Saturn", h["Saturn"])):
        yogas.append({"rule": "Ch. 79 v.8", "planets": ["Moon", "Saturn"], "dominant": "Saturn", "holy_order": _HOLY_ORDER_CH79["Saturn"], "status": "Active (Moon in Saturn D-3 or Saturn/Mars D-9 aspected by Saturn)"})

    # v.14: Saturn aspects Jupiter, Moon & Lagna while Jupiter in H9
    sa_asps = set(graha_drishti_houses("Saturn", h["Saturn"]))
    if h["Jupiter"] == 9 and {1, h["Moon"], 9}.issubset(sa_asps):
        yogas.append({"rule": "Ch. 79 v.14", "planets": ["Saturn", "Jupiter", "Moon"], "dominant": "Jupiter", "holy_order": "Founder of a System of Philosophy / Holy Order", "status": "Active"})

    # v.15: Saturn in H9 unaspected by any planet
    if h["Saturn"] == 9 and not any(9 in graha_drishti_houses(q, h[q]) for q in PLANETS_7 if q != "Saturn"):
        yogas.append({"rule": "Ch. 79 v.15", "planets": ["Saturn"], "dominant": "Saturn", "holy_order": "Renunciate / Royal-turned-Ascetic", "status": "Active (Unaspected Saturn in H9)"})

    return {"has_pravrajya": bool(yogas), "yogas": yogas, "source": "BPHS Vol. 2 Ch. 79 v.2-15"}


# ---------------------------------------------------------------------------
# Chapter 80 — Female Horoscopy (Stri Jataka, v.5-55)
# ---------------------------------------------------------------------------

_TRIMSAMSA_FEMALE_CH80 = {
    "Mars":    {"Mars": "Passionate / unconventional before marriage", "Venus": "Relationship temptation after marriage", "Mercury": "Clever & diplomatic", "Jupiter": "Worthy and virtuous", "Saturn": "Hard toil / service"},
    "Mercury": {"Mars": "Sharp & strategic", "Venus": "Hard-working", "Mercury": "Endowed with good qualities", "Jupiter": "Chaste and principled", "Saturn": "Androgynous / detached"},
    "Venus":   {"Mars": "Impulsive / strained ethics", "Venus": "Well-known & excellent qualities", "Mercury": "Skilled in all arts", "Jupiter": "Endowed with all good qualities", "Saturn": "Remarriage / second partnership"},
    "Moon":    {"Mars": "Self-willed & independent", "Venus": "Restless in romance", "Mercury": "Skilled in arts & handiwork", "Jupiter": "Gifted with all excellent qualities", "Saturn": "Marital longevity caution"},
    "Sun":     {"Mars": "Very talkative", "Venus": "Virtuous", "Mercury": "Strong/assertive bearing", "Jupiter": "Chaste and virtuous", "Saturn": "Marital fidelity caution"},
    "Jupiter": {"Mars": "Endowed with many good qualities", "Venus": "Passionate temperament", "Mercury": "Well-versed in many sciences", "Jupiter": "Endowed with all good qualities", "Saturn": "Restrained / ascetic"},
    "Saturn":  {"Mars": "Service-oriented", "Venus": "Learned (Ch. 80 v.16; BJ notes barren)", "Mercury": "Harsh / unconventional", "Jupiter": "Devoted to spouse", "Saturn": "Unconventional ties"},
}

_SPOUSE_BY_H7_LORD_CH80 = {
    "Mars": "Passionate, energetic, sharp-tempered (v.22)",
    "Mercury": "Very learned and clever (v.22)",
    "Jupiter": "Great merit and self-controlled (v.23)",
    "Venus": "Fortunate, very attractive and popular (v.23)",
    "Saturn": "Older, serious or unconventional (v.24)",
    "Sun": "Soft-hearted yet very hard-working (v.24)",
    "Moon": "Affectionate, gentle and devoted (v.25)",
}


def evaluate_female_horoscopy_bphs80(
    asc_sign: int, asc_lon: float, planets: dict, vargas: dict, panchanga: dict, shadbala: dict,
) -> dict:
    """Evaluate classical BPHS Vol. 2 Ch. 80 (Stri Jataka) principles cleanly & respectfully."""
    mo_s = planets["Moon"]["sign_index"]
    asc_even = (asc_sign % 2 == 1)
    mo_even = (mo_s % 2 == 1)
    polarity = (
        "Both Lagna & Moon in even signs: classical feminine grace & steadfastness (v.5)"
        if (asc_even and mo_even) else
        ("Both Lagna & Moon in odd signs: assertive, bold bearing (v.6)"
         if (not asc_even and not mo_even) else
         "Mixed odd/even Lagna & Moon: blends assertive and gentle qualities (v.7)")
    )

    # Stronger of Lagna vs Moon (via Lagna lord vs Moon Shadbala)
    l1 = SIGN_LORDS[asc_sign]
    use_lagna = shadbala[l1]["total_virupas"] >= shadbala["Moon"]["total_virupas"]
    ref_s = asc_sign if use_lagna else mo_s
    ref_d30_s = vargas["D-30"]["asc_sign"] if use_lagna else vargas["D-30"]["planets"]["Moon"]
    ref_lord = SIGN_LORDS[ref_s]
    d30_lord = SIGN_LORDS[ref_d30_s]
    trimsamsa_note = _TRIMSAMSA_FEMALE_CH80.get(ref_lord, {}).get(d30_lord, "Balanced")

    # 7th sign & setting Navamsa spouse traits (v.22-25)
    h7_lord = SIGN_LORDS[(asc_sign + 6) % 12]
    d9_h7_lord = SIGN_LORDS[(vargas["D-9"]["asc_sign"] + 6) % 12]

    # Visha Kanya Yoga (v.43-46)
    vara = panchanga["vara"]["name"]
    nak = panchanga["nakshatra"]["name"]
    tithi_num = panchanga["tithi"]["number"] % 15 or 15  # 2nd, 7th, 12th tithi
    vk_hit = (
        (vara == "Sunday" and nak == "Ashlesha" and tithi_num == 2)
        or (vara == "Saturday" and nak == "Krittika" and tithi_num == 7)
        or (vara == "Tuesday" and nak == "Shatabhisha" and tithi_num == 12)
    )
    nat_bens = {"Jupiter", "Venus", "Mercury"}
    h_p = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    h_m = {p: ((planets[p]["sign_index"] - mo_s) % 12) + 1 for p in PLANETS_9}
    vk_cancelled = (
        h_p[h7_lord] == 7 or any(h_p[b] == 7 for b in nat_bens)
        or any(h_m[b] == 7 for b in nat_bens)
    )

    # BPHS Ch. 80 v.47-49 Manglik (Mars in H12, H4, H7, H8 unaspected/unjoined by benefic)
    ma_h = h_p["Mars"]
    ma_ben_rel = any(planets[b]["sign_index"] == planets["Mars"]["sign_index"] or ma_h in graha_drishti_houses(b, h_p[b]) for b in nat_bens)
    bphs_manglik = (ma_h in (12, 4, 7, 8)) and (not ma_ben_rel)

    # v.52 Vedanta Scholar Yoga
    vedanta_yoga = asc_even and all(shadbala[p]["strength_ratio"] >= 1.0 for p in ("Jupiter", "Mars", "Mercury", "Venus"))

    return {
        "lagna_moon_polarity_v5_7": polarity,
        "stronger_reference": "Lagna" if use_lagna else "Moon",
        "trimsamsa_reading_v8_16": f"{ref_lord} sign / {d30_lord} D-30: {trimsamsa_note}",
        "spouse_h7_rasi_v22_25": _SPOUSE_BY_H7_LORD_CH80.get(h7_lord, ""),
        "spouse_h7_navamsa_v22_25": _SPOUSE_BY_H7_LORD_CH80.get(d9_h7_lord, ""),
        "visha_kanya_v43_46": {"triggered": vk_hit, "cancelled_by_v46": (vk_hit and vk_cancelled)},
        "bphs_manglik_v47_49": {"active": bphs_manglik, "mars_house": ma_h, "note": "BPHS Ch. 80 v.47 checks Mars in H12/4/7/8 without benefic relief (cancelled if partner also has it)."},
        "vedanta_scholar_v52": vedanta_yoga,
        "source": "BPHS Vol. 2 Ch. 80 v.5-55",
    }

# ---------------------------------------------------------------------------
# Chapter 83 — Effects of Curses in the Previous Birth (Shapa Yogas, v.7-111)
# ---------------------------------------------------------------------------

_CH83_CURSE_REMEDIES = {
    "Sarpa Shapa (Serpent Curse)": "Worship gold idol of Naga Raja; charity of cow, land, sesame seeds & gold (Ch. 83 v.17-19).",
    "Pitri Shapa (Father's Curse)": "Perform Shraddha at Gaya, feed Brahmins, assist Kanyadana & donate a cow (Ch. 83 v.31-33).",
    "Matri Shapa (Mother's Curse)": "Bath at Setubandha, 100,000 Gayatri Japa, planet charities, feed Brahmins & 1,008 Pipal pradakshinas (Ch. 83 v.48-50).",
    "Bhratri Shapa (Brother's Curse)": "Listen to Harivamsa Purana with Chandrayana fast, plant Pipal near Shaligram, donate cows/mango land (Ch. 83 v.62-64).",
    "Matula Shapa (Maternal Uncle's Curse)": "Install idol of Lord Vishnu; build/support a well, dam, or water reservoir (Ch. 83 v.69-70).",
    "Brahmana Shapa (Brahmin's Curse)": "Perform Chandrayana fast (3x), feed Brahmins & donate cow, 5 gems & gold (Ch. 83 v.79-81).",
    "Kalatra Shapa (Wife's Curse)": "Assist Kanyadana or donate gold Lakshminarayana idol, fertile cow, bed & garments (Ch. 83 v.93-94).",
    "Preta Shapa (Departed Soul's Curse)": "Perform Pindadana, Rudrabhisheka, donate gold Brahma idol, cow, silver vessel & Neelamani (Ch. 83 v.106-108).",
}

CH83_PLANETARY_PROGENY_REMEDIES = {
    "Mercury": "Worship Lord Shiva (Ch. 83 v.109)",
    "Venus":   "Worship Lord Shiva (Ch. 83 v.109)",
    "Jupiter": "Recite Santan Gopal Mantra & worship Santan Gopal Yantra (Ch. 83 v.109-110)",
    "Moon":    "Recite Santan Gopal Mantra & worship Santan Gopal Yantra (Ch. 83 v.109-110)",
    "Rahu":    "Assist Kanyadana (Ch. 83 v.110)",
    "Sun":     "Worship Lord Vishnu (Ch. 83 v.110)",
    "Mars":    "Perform Rudriya Japa (Ch. 83 v.111)",
    "Saturn":  "Perform Rudriya Japa (Ch. 83 v.111)",
    "Universal": "Listen with devotion to Harivamsa Purana (Ch. 83 v.111)",
}


def evaluate_curses_bphs83(
    asc_sign: int, planets: dict, vargas: dict, shadbala: dict, kalavelas: dict = None,
) -> dict:
    """
    Evaluate verbatim BPHS Vol. 2 Ch. 83 (v.7-111, pp. 986-1002) Past-Life Curse (Shapa)
    progeny-obstacle combinations and exact chapter-prescribed remedies.
    (Note: Ambiguous v.27 item 8 is omitted and logged in book_audit_conflicts.csv.)
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    l = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    l1, l2, l3, l4, l5, l6, l7, l8, l9, l10, l12 = (l[x] for x in (1,2,3,4,5,6,7,8,9,10,12))
    d9 = vargas["D-9"]["planets"]

    moon_sun = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    waxing = moon_sun < 180.0
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"} | (set() if waxing else {"Moon"})

    def _weak(p): return shadbala[p]["strength_ratio"] < 1.0 if p in shadbala else False
    def _debil(p): return PLANET_DEBILITATION.get(p, (-1, 0))[0] == s[p]
    def _hemmed_m(hn):
        p_h = ((hn - 2) % 12) + 1
        n_h = (hn % 12) + 1
        return any(h[m] == p_h for m in nat_mals) and any(h[m] == n_h for m in nat_mals)
    def _has_mal(hn): return any(h[m] == hn for m in nat_mals)
    def _with_mal(p): return any(s[m] == s[p] for m in (nat_mals - {p}))
    def _asp(target_h, aspector): return target_h in graha_drishti_houses(aspector, h[aspector])

    hits = []
    def add_curse(ctype, detail, verse):
        hits.append({
            "curse_type": ctype, "detail": detail,
            "remedy": _CH83_CURSE_REMEDIES.get(ctype, CH83_PLANETARY_PROGENY_REMEDIES["Universal"]),
            "source": f"BPHS Vol. 2 Ch. 83 {verse}",
        })

    # General progeny strain (v.7-8)
    general_weak = _weak("Jupiter") and _weak(l1) and _weak(l5)
    if general_weak:
        hits.append({
            "curse_type": "General Progeny Weakness",
            "detail": "Jupiter, Lagna lord, and 5th lord are all below 1.0x Shadbala (v.7).",
            "remedy": CH83_PLANETARY_PROGENY_REMEDIES["Universal"],
            "source": "BPHS Vol. 2 Ch. 83 v.7",
        })

    # 1. Sarpa Shapa (Serpent Curse, v.9-16)
    if h["Rahu"] == 5 and _asp(5, "Mars"):
        add_curse("Sarpa Shapa (Serpent Curse)", "Rahu in H5 aspected by Mars.", "v.9")
    if s[l5] == s["Rahu"] and h["Moon"] == 5 and _asp(5, "Saturn"):
        add_curse("Sarpa Shapa (Serpent Curse)", "5th lord with Rahu, Moon in H5 aspected by Saturn.", "v.10")
    if s["Jupiter"] == s["Rahu"] and _weak(l5) and s[l1] == s["Mars"]:
        add_curse("Sarpa Shapa (Serpent Curse)", "Jupiter with Rahu, weak 5th lord, Lagna lord with Mars.", "v.11")
    if s["Jupiter"] == s["Mars"] and h["Rahu"] == 1 and h[l5] in (6, 8, 12):
        add_curse("Sarpa Shapa (Serpent Curse)", "Jupiter with Mars, Rahu in H1, 5th lord in Dusthana.", "v.12")
    gul_h = (((kalavelas["Gulika"]["sign_index"] - asc_sign) % 12) + 1) if (kalavelas and "Gulika" in kalavelas) else -1
    if l5 == "Mercury" and d9["Mercury"] in (0, 7) and s["Mercury"] == s["Mars"] and h["Rahu"] == 1 and gul_h == 1:
        add_curse("Sarpa Shapa (Serpent Curse)", "Mercury as 5th lord in Mars D-9 with Mars; Rahu & Gulika in H1.", "v.13")
    if ((asc_sign + 4) % 12) in (0, 7) and (s[l5] == s["Rahu"] or s[l5] == s["Mercury"]):
        add_curse("Sarpa Shapa (Serpent Curse)", "5th house is Aries/Scorpio and 5th lord joins Rahu or Mercury.", "v.14")
    if (s[l1] == s["Rahu"] or s["Jupiter"] == s["Rahu"]) and s[l5] == s["Mars"]:
        add_curse("Sarpa Shapa (Serpent Curse)", "Lagna lord or Jupiter with Rahu and 5th lord with Mars.", "v.16")

    # 2. Pitri Shapa (Father's Curse, v.20-30 — excluding ambiguous v.27 item 8)
    if h["Sun"] == 5 and _debil("Sun") and d9["Sun"] in (9, 10) and _hemmed_m(5):
        add_curse("Pitri Shapa (Father's Curse)", "Debilitated Sun in Saturn D-9 hemmed by malefics in H5.", "v.20")
    if s["Jupiter"] == 4 and s[l5] == s["Sun"] and _has_mal(1) and _has_mal(5):
        add_curse("Pitri Shapa (Father's Curse)", "Jupiter in Leo, 5th lord with Sun, malefics in H1 & H5.", "v.22")
    if h[l1] == 5 and _weak(l1) and check_combustion(l5, planets)["combust"] and _has_mal(1) and _has_mal(5):
        add_curse("Pitri Shapa (Father's Curse)", "Weak Lagna lord in H5, combust 5th lord, malefics in H1 & H5.", "v.23")
    if h[l5] == 10 and h[l10] == 5 and _has_mal(1) and _has_mal(5):
        add_curse("Pitri Shapa (Father's Curse)", "5th-10th exchange with malefics in H1 & H5.", "v.24")
    if l10 == "Mars" and s["Mars"] == s[l5] and _has_mal(1) and _has_mal(5) and _has_mal(10):
        add_curse("Pitri Shapa (Father's Curse)", "Mars as 10th lord with 5th lord; malefics in H1, H5 & H10.", "v.25")
    if h["Sun"] == 8 and h["Saturn"] == 5 and s[l5] == s["Rahu"] and _has_mal(1):
        add_curse("Pitri Shapa (Father's Curse)", "Sun in H8, Saturn in H5, 5th lord with Rahu, malefic in H1.", "v.28")
    if h[l12] == 1 and h[l8] == 5 and h[l10] == 8:
        add_curse("Pitri Shapa (Father's Curse)", "12th lord in H1, 8th lord in H5, 10th lord in H8.", "v.29")
    if h[l6] == 5 and h[l10] == 6 and s["Jupiter"] == s["Rahu"]:
        add_curse("Pitri Shapa (Father's Curse)", "6th lord in H5, 10th lord in H6, Jupiter with Rahu.", "v.30")

    # 3. Matri Shapa (Mother's Curse, v.34-50)
    if l5 == "Moon" and (_debil("Moon") or _hemmed_m(h["Moon"])) and _has_mal(4) and _has_mal(5):
        add_curse("Matri Shapa (Mother's Curse)", "Moon as 5th lord debilitated/hemmed; malefics in H4 & H5.", "v.34")
    if h["Saturn"] == 11 and _has_mal(4) and h["Moon"] == 5 and _debil("Moon"):
        add_curse("Matri Shapa (Mother's Curse)", "Saturn in H11, malefic in H4, debilitated Moon in H5.", "v.35")
    if h[l5] in (6, 8, 12) and _debil(l1) and _with_mal("Moon"):
        add_curse("Matri Shapa (Mother's Curse)", "5th lord in Dusthana, debilitated Lagna lord, Moon with malefic.", "v.36")
    if h[l5] == 8 and h[l8] == 5 and h[l4] in (6, 8, 12) and h["Moon"] in (6, 8, 12):
        add_curse("Matri Shapa (Mother's Curse)", "5th-8th exchange with 4th lord & Moon in Dusthanas.", "v.43")
    if asc_sign == 3 and h["Mars"] == 1 and h["Rahu"] == 1 and h["Moon"] == 5 and h["Saturn"] == 5:
        add_curse("Matri Shapa (Mother's Curse)", "Cancer Lagna with Mars & Rahu in H1, Moon & Saturn in H5.", "v.44")

    # 4. Bhratri Shapa (Brother's Curse, v.51-61)
    if h[l3] == 5 and h["Rahu"] == 5 and h["Mars"] == 5 and h[l1] == 8 and h[l5] == 8:
        add_curse("Bhratri Shapa (Brother's Curse)", "3rd lord, Rahu & Mars in H5; 1st & 5th lords in H8.", "v.51")
    if h["Jupiter"] == 3 and _debil("Jupiter") and h["Saturn"] == 5 and h["Moon"] == 8 and h["Mars"] == 8:
        add_curse("Bhratri Shapa (Brother's Curse)", "Debilitated Jupiter in H3, Saturn in H5, Moon & Mars in H8.", "v.53")
    if h[l1] == 12 and h["Mars"] == 5 and h[l5] == 8 and _with_mal(l5):
        add_curse("Bhratri Shapa (Brother's Curse)", "Lagna lord in H12, Mars in H5, 5th lord with malefic in H8.", "v.54")
    if h[l3] == 8 and h["Jupiter"] == 5 and h["Saturn"] == 5:
        add_curse("Bhratri Shapa (Brother's Curse)", "3rd lord in H8, Jupiter & Saturn in H5.", "v.59")

    # 5. Matula Shapa (Maternal Uncle's Curse, v.65-68)
    if all(h[p] == 5 for p in ("Mercury", "Jupiter", "Mars", "Rahu")) and h["Saturn"] == 1:
        add_curse("Matula Shapa (Maternal Uncle's Curse)", "Mercury, Jupiter, Mars & Rahu in H5 with Saturn in H1.", "v.65")
    if h[l1] == 1 and h[l4] == 1 and all(h[p] == 5 for p in ("Moon", "Mercury", "Mars")):
        add_curse("Matula Shapa (Maternal Uncle's Curse)", "1st & 4th lords in H1; Moon, Mercury & Mars in H5.", "v.68")

    # 6. Brahmana Shapa (Brahmin's Curse, v.71-78)
    if s["Rahu"] in (8, 11) and h["Jupiter"] == 5:
        add_curse("Brahmana Shapa (Brahmin's Curse)", "Rahu in Jupiter's sign (Sagittarius/Pisces) with Jupiter in H5.", "v.71")
    if _debil(l9) and h[l12] == 5 and s[l12] == s["Rahu"]:
        add_curse("Brahmana Shapa (Brahmin's Curse)", "Debilitated 9th lord; 12th lord with Rahu in H5.", "v.73")
    if _debil("Jupiter") and h["Rahu"] in (1, 5) and h[l5] in (6, 8, 12):
        add_curse("Brahmana Shapa (Brahmin's Curse)", "Debilitated Jupiter, Rahu in H1/H5, 5th lord in Dusthana.", "v.74")
    if h["Jupiter"] == 1 and h["Saturn"] == 1 and (h["Rahu"] == 9 or (h["Rahu"] == 12 and h["Jupiter"] == 12)):
        add_curse("Brahmana Shapa (Brahmin's Curse)", "Jupiter-Saturn in H1 with Rahu in H9.", "v.77")

    # 7. Kalatra Shapa (Wife's Curse, v.82-92)
    if h[l7] == 8 and h[l12] == 5 and _with_mal("Jupiter"):
        add_curse("Kalatra Shapa (Wife's Curse)", "7th lord in H8, 12th lord in H5, Jupiter with malefic.", "v.83")
    if h["Venus"] == 5 and h[l7] == 8 and _has_mal(5):
        add_curse("Kalatra Shapa (Wife's Curse)", "Venus and malefic in H5 with 7th lord in H8.", "v.84")
    if h[l7] == 8 and _has_mal(2) and _has_mal(5):
        add_curse("Kalatra Shapa (Wife's Curse)", "Malefics in H2 & H5 with 7th lord in H8.", "v.85")
    if h["Mars"] == 2 and h["Jupiter"] == 12 and h["Venus"] == 5 and h["Rahu"] == 5:
        add_curse("Kalatra Shapa (Wife's Curse)", "Mars in H2, Jupiter in H12, Venus & Rahu in H5.", "v.90")

    # 8. Preta Shapa (Departed Soul's Curse, v.95-105)
    if h["Saturn"] == 5 and h["Sun"] == 5 and (not waxing) and h["Moon"] == 7 and h["Rahu"] == 12 and h["Jupiter"] == 12:
        add_curse("Preta Shapa (Departed Soul's Curse)", "Saturn & Sun in H5, waning Moon in H7, Rahu & Jupiter in H12.", "v.97")
    if l5 == "Saturn" and h["Saturn"] == 8 and h["Mars"] == 1 and h["Jupiter"] == 8:
        add_curse("Preta Shapa (Departed Soul's Curse)", "Saturn as 5th lord & Jupiter in H8 with Mars in H1.", "v.98")
    if h["Rahu"] == 1 and h["Saturn"] == 5 and h["Jupiter"] == 8:
        add_curse("Preta Shapa (Departed Soul's Curse)", "Rahu in H1, Saturn in H5, Jupiter in H8.", "v.100")
    if h["Saturn"] == 1 and h["Rahu"] == 5 and h["Sun"] == 8 and h["Mars"] == 12:
        add_curse("Preta Shapa (Departed Soul's Curse)", "Saturn in H1, Rahu in H5, Sun in H8, Mars in H12.", "v.103")
    if h[l8] == 5 and h["Saturn"] == 5 and h["Venus"] == 5 and _debil("Jupiter"):
        add_curse("Preta Shapa (Departed Soul's Curse)", "8th lord, Saturn & Venus in H5 with debilitated Jupiter.", "v.105")

    return {
        "has_curse_indicators": bool(hits),
        "curses": hits,
        "universal_remedy": CH83_PLANETARY_PROGENY_REMEDIES["Universal"],
        "source": "BPHS Vol. 2 Ch. 83 v.7-111",
    }


# ---------------------------------------------------------------------------
# Chapter 84 — Verbatim Graha Shanti Specifications (v.3-25, pp. 1003-1007)
# ---------------------------------------------------------------------------

BPHS_CH84_GRAHA_SHANTI = {
    "Sun":     {"japa_count": 7000,  "vedic_mantra": "Aakrishnena rajasaa...",   "idol_material": "Copper",         "samidha_wood": "Aak (Arka)",        "brahmin_food": "Rice cooked with jaggery",        "charity": "Cow with calf"},
    "Moon":    {"japa_count": 11000, "vedic_mantra": "Imam devaa asapatnam...",  "idol_material": "Sphatika (Rock Crystal)", "samidha_wood": "Palasha",  "brahmin_food": "Rice cooked in milk",             "charity": "Conch"},
    "Mars":    {"japa_count": 11000, "vedic_mantra": "Agnirmurdhaa divah...",    "idol_material": "Red Sandalwood", "samidha_wood": "Khair (Khadira)",   "brahmin_food": "Havishya",                        "charity": "Bullock"},
    "Mercury": {"japa_count": 9000,  "vedic_mantra": "Udbudhyasva...",           "idol_material": "Gold",           "samidha_wood": "Chirchiri (Apamarga)", "brahmin_food": "Paddy cooked in milk",         "charity": "Gold"},
    "Jupiter": {"japa_count": 19000, "vedic_mantra": "Brihaspate atiyadaryo...", "idol_material": "Gold",           "samidha_wood": "Pipal (Ashwattha)", "brahmin_food": "Curd and rice",                   "charity": "Robes / yellow cloth"},
    "Venus":   {"japa_count": 16000, "vedic_mantra": "Annaat parishruto rasam...", "idol_material": "Silver",       "samidha_wood": "Goolar (Udumbara)", "brahmin_food": "Rice with ghee",                  "charity": "Horse"},
    "Saturn":  {"japa_count": 23000, "vedic_mantra": "Shanno deveerabheeshtaya...", "idol_material": "Iron",        "samidha_wood": "Shami",             "brahmin_food": "Rice with sesame (Tila) powder",  "charity": "Black cow"},
    "Rahu":    {"japa_count": 18000, "vedic_mantra": "Kayaa nashchitra aabhuvad...", "idol_material": "Glass / Lead", "samidha_wood": "Doob (Durva)",    "brahmin_food": "Classical non-veg / urad rice",   "charity": "Iron articles / weapons"},
    "Ketu":    {"japa_count": 17000, "vedic_mantra": "Ketum krinvannaketave...", "idol_material": "Bell-metal",     "samidha_wood": "Kusha grass",       "brahmin_food": "Khichdi (rice with cereals)",     "charity": "Goat"},
}


# ---------------------------------------------------------------------------
# Chapters 85–94 — Inauspicious Birth Doshas & Exact Remedies (pp. 1009-1035)
# ---------------------------------------------------------------------------

_SANKRANTI_NAMES_CH90 = {
    "Sunday": "Ghora", "Monday": "Dhvankshi", "Tuesday": "Mahodari",
    "Wednesday": "Manda", "Thursday": "Mandakini", "Friday": "Mishra", "Saturday": "Rakshasi",
}

_KRISHNA_14_PARTS_CH87 = {
    1: ("Part 1 (0–1/6)", "Auspicious — no dosha (Ch. 87 v.1)"),
    2: ("Part 2 (1/6–2/6)", "Risk to Father — Shiva gold idol & Tryambaka Shanti advised (Ch. 87 v.1-13)"),
    3: ("Part 3 (2/6–3/6)", "Risk to Mother — Shiva gold idol & Tryambaka Shanti advised (Ch. 87 v.2)"),
    4: ("Part 4 (3/6–4/6)", "Risk to Maternal Uncle — Shiva gold idol & Tryambaka Shanti advised (Ch. 87 v.2)"),
    5: ("Part 5 (4/6–5/6)", "Risk to Entire Family (Kula) — Shiva gold idol & Tryambaka Shanti advised (Ch. 87 v.2)"),
    6: ("Part 6 (5/6–1)",   "Loss of Wealth / Risk to Native — Shiva gold idol & Tryambaka Shanti advised (Ch. 87 v.3)"),
}


def evaluate_inauspicious_births_bphs85_94(
    asc_lon: float, planets: dict, panchanga: dict, gender: str = "Male",
) -> dict:
    """
    Evaluate all computational inauspicious-birth checks from BPHS Vol. 2 Ch. 85–94:
      - Ch. 86: Amavasya (Tithi 30)
      - Ch. 87: Krishna Chaturdashi (Tithi 29) exact 6-part division
      - Ch. 88: Bhadra (Vishti) Karana & Inauspicious Yogas (Vyatipata, Parigha, Vajra, etc.)
      - Ch. 90: Sankranti birth (Sun within 0.5° of sign boundary) + 7 weekday Sankranti names
      - Ch. 91: Solar / Lunar Eclipse birth proximity
      - Ch. 92–94: Strict Tithi Gandanta (2 gh), Nakshatra Gandanta (2 gh), Lagna Gandanta (0.5 gh),
                   Abhukta Moola (last 6 gh Jyestha / first 8 gh Moola) & Ch. 94 v.10-13 marriage Pada checks
    """
    sun_lon = norm360(planets["Sun"]["longitude"])
    moon_lon = norm360(planets["Moon"]["longitude"])
    rahu_lon = norm360(planets["Rahu"]["longitude"])
    ketu_lon = norm360(planets["Ketu"]["longitude"])
    asc_l = norm360(asc_lon)

    diff_ms = norm360(moon_lon - sun_lon)
    tithi_float = diff_ms / 12.0  # 0..30
    tithi_num = min(30, max(1, int(tithi_float) + 1))
    tithi_frac = tithi_float - int(tithi_float)  # 0..1 within current tithi

    nak_span = 360.0 / 27.0
    nak_float = moon_lon / nak_span
    nak_idx = min(26, max(0, int(nak_float)))
    nak_frac = nak_float - nak_idx  # 0..1 within current nakshatra
    nak_name = panchanga["nakshatra"]["name"]
    nak_pada = panchanga["nakshatra"]["pada"]
    karana_name = panchanga["karana"]["name"]
    yoga_name = panchanga["yoga"]["name"]
    vara_name = panchanga["vara"]["name"]

    doshas = []

    # Ch. 86: Amavasya (Tithi 30)
    if tithi_num == 30:
        doshas.append({
            "chapter": "Ch. 86", "name": "Amavasya Birth (New Moon)",
            "detail": "Birth on Amavasya (Tithi 30): classical poverty/parental strain without Shanti.",
            "remedy": "Kalasha with 5 sacred leaves (Goolar/Vata/Pipal/Mango/Neem), Sun (gold) & Moon (silver-copper) worship, 108/28 Havana, black cow charity.",
        })

    # Ch. 87: Krishna Chaturdashi (Tithi 29) 6-Part Division
    if tithi_num == 29:
        part_num = min(6, int(tithi_frac * 6.0) + 1)
        p_lbl, p_eff = _KRISHNA_14_PARTS_CH87[part_num]
        doshas.append({
            "chapter": "Ch. 87", "name": f"Krishna Chaturdashi Birth — {p_lbl}",
            "detail": p_eff,
            "remedy": "None needed for Part 1; Parts 2-6: Lord Shiva gold idol, Tryambaka/Mrityunjaya Japa, Navagraha Tila Havana & Abhisheka.",
        })

    # Ch. 88: Bhadra (Vishti) Karana & Inauspicious Yogas
    if "Vishti" in karana_name or "Bhadra" in karana_name:
        doshas.append({
            "chapter": "Ch. 88", "name": "Bhadra (Vishti) Karana Birth",
            "detail": "Birth during Vishti (Bhadra) Karana.",
            "remedy": "Vishnu & Shiva worship, ghee lamp in Shiva temple, 108 Pipal pradakshinas & Vishnu Havana (108 oblations).",
        })
    if yoga_name in ("Vyatipata", "Parigha", "Vajra", "Vaidhriti"):
        doshas.append({
            "chapter": "Ch. 88", "name": f"Inauspicious Yoga Birth ({yoga_name})",
            "detail": f"Birth during {yoga_name} Nitya Yoga.",
            "remedy": "Vishnu & Shiva Abhisheka, 108 Pipal pradakshinas & 108 Vishnu mantra Havana on recurrence of the Yoga.",
        })

    # Ch. 90: Sankranti Birth (Sun within 0.5 deg of sign ingress)
    sun_deg = sun_lon % 30.0
    if sun_deg <= 0.5 or sun_deg >= 29.5:
        sk_name = _SANKRANTI_NAMES_CH90.get(vara_name, "Sankranti")
        doshas.append({
            "chapter": "Ch. 90", "name": f"Sankranti Birth ({sk_name} — {vara_name})",
            "detail": f"Sun at {sun_deg:.2f}° near sign ingress on {vara_name} ({sk_name} Sankranti).",
            "remedy": "Navagraha Yajna, Sankranti + Sun/Moon idols on 3 grain heaps (paddy/rice/sesame), 1008/108/28 Mrityunjaya Japa & Havana.",
        })

    # Ch. 91: Solar / Lunar Eclipse Proximity
    def _ang_sep(a, b):
        d = abs(norm360(a - b))
        return min(d, 360.0 - d)
    if tithi_num == 30 and min(_ang_sep(sun_lon, rahu_lon), _ang_sep(sun_lon, ketu_lon)) <= 15.0:
        doshas.append({
            "chapter": "Ch. 91", "name": "Solar Eclipse Birth Proximity",
            "detail": "Amavasya birth with Sun near Rahu/Ketu nodal axis (within 15°).",
            "remedy": "Gold Sun + Gold Nakshatra-deity + Lead Rahu idols; Aak/Durva/Pipal Havana & Abhisheka.",
        })
    elif tithi_num == 15 and min(_ang_sep(moon_lon, rahu_lon), _ang_sep(moon_lon, ketu_lon)) <= 12.0:
        doshas.append({
            "chapter": "Ch. 91", "name": "Lunar Eclipse Birth Proximity",
            "detail": "Purnima birth with Moon near Rahu/Ketu nodal axis (within 12°).",
            "remedy": "Silver Moon + Gold Nakshatra-deity + Lead Rahu idols; Palasha/Durva/Pipal Havana & Abhisheka.",
        })

    # Ch. 92 v.2: Tithi Gandanta (last 2/60 of Poorna Tithis 5,10,15,20,25,30 OR first 2/60 of Nanda 1,6,11,16,21,26)
    g2_frac = 2.0 / 60.0
    if (tithi_num in (5, 10, 15, 20, 25, 30) and tithi_frac >= (1.0 - g2_frac)) or (tithi_num in (1, 6, 11, 16, 21, 26) and tithi_frac <= g2_frac):
        doshas.append({
            "chapter": "Ch. 92 v.2", "name": "Tithi Gandanta (Strict 2-Ghatika Junction)",
            "detail": f"Birth within 2 ghatikas of Poorna–Nanda Tithi junction (Tithi #{tithi_num}).",
            "remedy": "Gold Tithi-deity idol worship, Havana, Abhisheka & charity of a bullock (Ch. 92 v.6-11).",
        })

    # Ch. 92 v.3 & Ch. 94 v.8-9: Strict Nakshatra Gandanta (2/60 of Nakshatra) + Ch. 92 v.5 Abhukta Moola (6/60 Jyestha / 8/60 Moola)
    if (nak_idx == 17 and nak_frac >= (1.0 - 6.0 / 60.0)) or (nak_idx == 18 and nak_frac <= (8.0 / 60.0)):
        doshas.append({
            "chapter": "Ch. 92 v.5 / Ch. 93", "name": "Abhukta Moola (Jyestha–Moola Extreme Gandanta)",
            "detail": "Birth in last 6 ghatikas of Jyestha or first 8 ghatikas of Moola.",
            "remedy": "Moola Shanti (Ch. 93: gold Rakshasa/Indra idol, 100-hole pot, 1008/108 Havana, Mrityunjaya, reflection in ghee & 3 cows charity per Ch. 94 v.8).",
        })
    elif (nak_idx in (8, 17, 26) and nak_frac >= (1.0 - g2_frac)) or (nak_idx in (0, 9, 18) and nak_frac <= g2_frac):
        cows = 2 if nak_idx in (26, 0) else 3
        doshas.append({
            "chapter": "Ch. 92 v.3 / Ch. 94 v.8", "name": f"Nakshatra Gandanta ({nak_name} — Strict 2-Ghatika)",
            "detail": f"Birth within 2 ghatikas of Water–Fire Nakshatra junction ({nak_name}).",
            "remedy": f"Gold Nakshatra-deity idol Shanti, Abhisheka & charity of {cows} cows (or cash equivalent — Ch. 94 v.8-9).",
        })

    # Ch. 92 v.4: Lagna Gandanta (last/first 0.5 ghatika ≈ 3° at Pi–Ar, Cn–Le, Sc–Sg)
    asc_s = int(asc_l // 30.0)
    asc_d = asc_l % 30.0
    if (asc_s in (3, 7, 11) and asc_d >= 27.0) or (asc_s in (0, 4, 8) and asc_d <= 3.0):
        doshas.append({
            "chapter": "Ch. 92 v.4", "name": "Lagna Gandanta (0.5-Ghatika Sign Junction)",
            "detail": f"Ascendant at {asc_d:.2f}° {SIGNS[asc_s]} within ~0.5 ghatika of Water–Fire junction.",
            "remedy": "Gold Lagna-deity idol worship, Havana, Abhisheka & charity of gold (Ch. 92 v.7-11).",
        })

    # Ch. 94 v.10-13: Specific Marriage Nakshatra-Pada Shanti Notes
    is_fem = str(gender).strip().lower().startswith("f")
    if is_fem and nak_name == "Jyeshtha":
        doshas.append({
            "chapter": "Ch. 94 v.10,13", "name": "Jyestha Nakshatra Marriage Shanti (Female)",
            "detail": "Classical caution for husband's elder brother (exempt if husband has no elder brother — v.13).",
            "remedy": "Charity of a cow at the time of marriage.",
        })
    elif is_fem and nak_name == "Vishakha" and nak_pada == 4:
        doshas.append({
            "chapter": "Ch. 94 v.10", "name": "Vishakha Pada 4 Marriage Shanti (Female)",
            "detail": "Classical caution for husband's younger brother.",
            "remedy": "Charity of a cow at the time of marriage.",
        })
    if nak_name == "Ashlesha" and nak_pada in (2, 3, 4):
        doshas.append({
            "chapter": "Ch. 94 v.11", "name": f"Ashlesha Pada {nak_pada} Marriage Shanti",
            "detail": "Classical caution for mother-in-law.",
            "remedy": "Perform Ashlesha Shanti & cow charity at the time of marriage.",
        })
    if nak_name == "Mula" and nak_pada in (1, 2, 3):
        doshas.append({
            "chapter": "Ch. 94 v.12", "name": f"Moola Pada {nak_pada} Marriage Shanti",
            "detail": "Classical caution for father-in-law.",
            "remedy": "Perform Moola Shanti & cow charity at the time of marriage.",
        })

    return {
        "has_birth_doshas": bool(doshas),
        "doshas": doshas,
        "source": "BPHS Vol. 2 Ch. 85-94",
    }
