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
