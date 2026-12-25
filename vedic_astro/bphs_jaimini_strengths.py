"""
Brihat Parasara Hora Sastra (BPHS) Vol. 1 (R. Santhanam) — Chapters 25, 29, 30, 32, 33 Engine.

Implements verbatim, unambiguous rules from:
  - Ch. 25 (Effects of Non-Luminous Planets: Dhooma, Vyatipata, Parivesha, Chapa, Upaketu,
            Gulika & Pranapada in Houses 1-12 + v.86-87 dispositor-strength caveat, pp. 235-253)
  - Ch. 29 (Graha Arudhas v.6-7 + Arudha Lagna finance, loss, 7th, 2nd & Dara Pada v.8-37, pp. 297-303)
  - Ch. 30 (Upapada & 2nd from Upapada, progeny, co-born from AL & miscellaneous v.1-43, pp. 303-310)
  - Ch. 32 (Paraspara Yogakarakas v.25-30, pp. 321-324)
  - Ch. 33 (Full Karakamsa effects: 12 signs, planets in KK, Houses 2-12 from KK, 5th-house scholarship,
            12th-house worship deities & 6th from AmK, Jaimini Kemadruma v.94-99, pp. 326-340)
"""

from .constants import (
    SIGNS, SIGN_LORDS, PLANETS_7, PLANETS_9,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_OWN_SIGNS,
)
from .strengths import planet_dignity, rasi_drishti_signs


# ---------------------------------------------------------------------------
# Chapter 25 — Non-Luminous Planets (Dhooma..Gulika) & Pranapada in H1..H12
# ---------------------------------------------------------------------------

_CH25_UPAGRAHA_EFFECTS = {
    "Dhooma": {
        1:  "Valiant, attractive eyes, restless/stupefied temperament, sharp temper (Ch. 25 v.2).",
        2:  "Wealthy yet prone to sickness, royal friction, or dullness (Ch. 25 v.3).",
        3:  "Intelligent, very bold, delighted, eloquent, wealthy (Ch. 25 v.4).",
        4:  "Grief in domestic/romantic ties, yet learned in all Shastras (Ch. 25 v.5).",
        5:  "Limited progeny, financial strain, sharp appetite/restless temperament (Ch. 25 v.6).",
        6:  "Strong, conquers enemies, brilliant, famous, free from diseases (Ch. 25 v.7).",
        7:  "Financial strain, strong passions, wandering/restless marital tendencies (Ch. 25 v.8).",
        8:  "Cautious yet enthusiastic, truthful, disagreeable/impatient (Ch. 25 v.9).",
        9:  "Endowed with sons and fortunes, rich, honorable, kind, religious (Ch. 25 v.10).",
        10: "Endowed with sons and fortunes, delighted, intelligent, truthful, happy (Ch. 25 v.11).",
        11: "Wealth, grains and gold, beautiful, versed in arts, modest, singing skill (Ch. 25 v.12).",
        12: "Tempted toward unethical acts, heavy desires, merciless/unruly impulses (Ch. 25 v.13).",
    },
    "Vyatipata": {
        1:  "Troubled by miseries, restless/cruel impulses, foolishly opposing relatives (Ch. 25 v.14).",
        2:  "Crooked speech, bilious/pitta tendencies, eloquent yet ungrateful (Ch. 25 v.15).",
        3:  "Firm in disposition, warrior-like, liberal, rich, head of a group/army (Ch. 25 v.16).",
        4:  "Endowed with relatives and sons, rich, learned, skillful (Ch. 25 v.17).",
        5:  "Financial strain, charming appearance, fickle/unbalanced judgment (Ch. 25 v.18).",
        6:  "Destroys enemies, physically mighty, skillful in all arts/weapons, peaceful (Ch. 25 v.19).",
        7:  "Strain in wealth/spouse/progeny, subdued by desires, quarrelsome (Ch. 25 v.20).",
        8:  "Eye sensitivity, misfortune, pitta/blood imbalance (Ch. 25 v.21).",
        9:  "Many enterprises and friends, very learned, well-disposed to spouse (Ch. 25 v.22).",
        10: "Rich, religious, peaceful, skillful in sacred acts, learned, farsighted (Ch. 25 v.23).",
        11: "Extremely opulent, honorable, truthful, firm policy, versed in arts, valorous (Ch. 25 v.24).",
        12: "Given to anger, many enterprises, rebellious, strained ties with relatives (Ch. 25 v.25).",
    },
    "Parivesha": {
        1:  "Learned, truthful, peaceful, rich, endowed with sons, pure, charitable (Ch. 25 v.26).",
        2:  "Wealthy, charming, enjoys pleasures, happy, very religious, leadership (Ch. 25 v.27).",
        3:  "Fond of spouse, charming, pious, well-disposed, respectful to elders (Ch. 25 v.28).",
        4:  "Helpful even to rivals, kind, endowed with everything, skilled in music (Ch. 25 v.29).",
        5:  "Affluent, virtuous, splendorous, affectionate, religious, loved by spouse (Ch. 25 v.30).",
        6:  "Famous and wealthy, endowed with sons and pleasures, helpful, conquers rivals (Ch. 25 v.31).",
        7:  "Limited progeny, strained happiness, moderate wealth, sickly spouse (Ch. 25 v.32).",
        8:  "Spiritually disposed, peaceful, strong-bodied, firm, religious, gentle (Ch. 25 v.33).",
        9:  "Endowed with sons, happy, brilliant, very affluent, free from disease, honorable (Ch. 25 v.34).",
        10: "Versed in arts, enjoys pleasures, strong-bodied, rich, learned in Shastras (Ch. 25 v.35).",
        11: "Pleasures, virtuous, intelligent, fond of kin, digestive sensitivity (Ch. 25 v.36).",
        12: "Spendthrift, miserable/restless, disrespecting elders (Ch. 25 v.37).",
    },
    "Indrachapa": {
        1:  "Endowed with wealth, grains and gold, grateful, agreeable, devoid of vices (Ch. 25 v.38).",
        2:  "Affable speaker, very rich, modest, learned, attractive, religious (Ch. 25 v.39).",
        3:  "Frugal/miserly, versed in many arts, restless/controversial acts (Ch. 25 v.40).",
        4:  "Happy, assets/vehicles, wealth and grains, honored by authority, healthy (Ch. 25 v.41).",
        5:  "Splendorous, farsighted, pious, affable, gains in all undertakings (Ch. 25 v.42).",
        6:  "Destroys enemies, happy, affectionate, pure, abundant wealth, successful (Ch. 25 v.43).",
        7:  "Wealthy, virtuous, learned in Shastras, religious, agreeable (Ch. 25 v.44).",
        8:  "Interfering in others' affairs, harsh, restless/impatient (Ch. 25 v.45).",
        9:  "Performs penance, religious observances, very famous and learned (Ch. 25 v.46).",
        10: "Many sons, abundant wealth, assets/vehicles, very famous (Ch. 25 v.47).",
        11: "Gainful, free from diseases, fiery temperament, affectionate to spouse, wealth (Ch. 25 v.48).",
        12: "Honorable yet restless/contrarian, strained ethics, financial leakage (Ch. 25 v.49).",
    },
    "Upaketu": {
        1:  "Skillful in all arts, happy, eloquent, very agreeable, fond of learning (Ch. 25 v.50).",
        2:  "Good and affable speaker, splendorous, writer/poet, scholar, modest, rich (Ch. 25 v.51).",
        3:  "Frugal, harsh impulses, lean body, financial struggle, health sensitivity (Ch. 25 v.52).",
        4:  "Charming, very virtuous, gentle, interested in Vedas, happy (Ch. 25 v.53).",
        5:  "Happy, enjoys pleasures, versed in arts, eloquent, intelligent, wise (Ch. 25 v.54).",
        6:  "Strain to maternal relatives, wins over enemies, splendorous, skillful (Ch. 25 v.55).",
        7:  "Fond of speculation/gambling, sensuous, enjoys pleasures, clever (Ch. 25 v.56).",
        8:  "Tempted toward base/secret acts, shameless/unrestrained, restless (Ch. 25 v.57).",
        9:  "Religious observances/badges, delighted, helpful, eloquent (Ch. 25 v.58).",
        10: "Happiness and fortunes, fond of comforts, charitable, honorable (Ch. 25 v.59).",
        11: "Ever acquiring gains, very religious, honorable, affluent, fortunate, heroic (Ch. 25 v.60).",
        12: "Valiant yet tempted toward untruth/unethical acts, harsh impulses (Ch. 25 v.61).",
    },
    "Gulika": {
        1:  "Afflicted by diseases, eye defects, restless/angry temperament, severe scrutiny (Ch. 25 v.62).",
        2:  "Unsightly/harsh speech, financial struggle, fickle/restless mind (Ch. 25 v.63).",
        3:  "Charming, leadership of a locality, fond of virtuous people, honored — strain to co-born (Ch. 25 v.64).",
        4:  "Sickly, reduced domestic peace, vata/pitta imbalance (Ch. 25 v.65).",
        5:  "Unpraised, financial/progeny strain, fickle, low faith unless buffered (Ch. 25 v.66).",
        6:  "Devoid of enemies, strong-bodied, splendorous, liked by spouse, enthusiastic, helpful (Ch. 25 v.67).",
        7:  "Subdued by spouse, strained marital loyalty, emaciated/anxious (Ch. 25 v.68).",
        8:  "Troubled by hunger/appetite, miserable, harsh, short-tempered, lack of good qualities (Ch. 25 v.69).",
        9:  "Many ordeals, emaciated, paternal/fortune strain, restless (Ch. 25 v.70).",
        10: "Endowed with sons, happy, enjoys many things, worships gods/fire, favorable for Yoga (Ch. 25 v.71).",
        11: "Leader of men, helpful to relatives, short-statured/strong, enjoys comforts (Ch. 25 v.72).",
        12: "Base/wasteful expenses, misfortune, limb/health vulnerability (Ch. 25 v.73).",
    },
    "Pranapada": {
        1:  "Health/physical sensitivity, restless or strained vitality unless well-aspected (Ch. 25 v.74).",
        2:  "Abundant grains/food, abundant wealth, attendants, children, fortunate (Ch. 25 v.75).",
        3:  "Mischievous, proud, hard-hearted, lacking reverence for elders (Ch. 25 v.76).",
        4:  "Happy, friendly, attached to family and elders, soft-spoken, truthful (Ch. 25 v.77).",
        5:  "Happy, performs good acts, kind, very affectionate (Ch. 25 v.78).",
        6:  "Subdued by relatives/enemies, sharp digestive imbalance, sickly yet affluent (Ch. 25 v.79).",
        7:  "Fierce/intense demeanor, strong passions, friction in respect/relationships (Ch. 25 v.80).",
        8:  "Afflicted by diseases, troubled by authority/relatives/sons (Ch. 25 v.81).",
        9:  "Endowed with sons, very rich, fortunate, charming, helpful, skillful (Ch. 25 v.82).",
        10: "Heroic, intelligent, skillful, expert in executing authority's orders, devout (Ch. 25 v.83).",
        11: "Famous, virtuous, learned, wealthy, attractive, attached to mother (Ch. 25 v.84).",
        12: "Wicked/mean impulses, eye/limb sensitivity, friction with relatives/elders (Ch. 25 v.85).",
    },
}


def evaluate_upagrahas_and_pranapada_bphs25(
    asc_sign: int, upagrahas: dict, kalavelas: dict, special_lagnas: dict, planets: dict,
) -> list:
    """
    Evaluate verbatim BPHS Vol. 1 Ch. 25 (pp. 236-253) house effects for Dhooma, Vyatipata,
    Parivesha, Indrachapa, Upaketu, Gulika, and Pranapada, including v.86-87 dispositor scrutiny.
    """
    pts = [
        ("Dhooma", upagrahas.get("Dhooma")),
        ("Vyatipata", upagrahas.get("Vyatipata")),
        ("Parivesha", upagrahas.get("Parivesha")),
        ("Indrachapa", upagrahas.get("Indrachapa")),
        ("Upaketu", upagrahas.get("Upaketu")),
        ("Gulika", kalavelas.get("Gulika")),
        ("Pranapada", special_lagnas.get("Pranapada")),
    ]
    out = []
    for name, info in pts:
        if not info:
            continue
        s_idx = info["sign_index"]
        h_num = ((s_idx - asc_sign) % 12) + 1
        disp = SIGN_LORDS[s_idx]
        disp_dig = planet_dignity(disp, planets)
        out.append({
            "point": name,
            "sign": SIGNS[s_idx],
            "house": h_num,
            "dispositor": disp,
            "dispositor_dignity": disp_dig,
            "effect": _CH25_UPAGRAHA_EFFECTS[name][h_num],
            "v86_caveat": f"Results mature in {disp}'s Dasa and are modified by dispositor {disp} ({disp_dig}) & co-occupants (BPHS Ch. 25 v.86-87).",
        })
    return out


# ---------------------------------------------------------------------------
# Chapters 29 & 30 — Graha Arudhas, Arudha Lagna (AL) & Upapada (UL) Analysis
# ---------------------------------------------------------------------------

def compute_graha_arudhas_bphs29(planets: dict) -> dict:
    """
    Compute Planetary Arudhas (Graharudhas) for all 9 planets verbatim per BPHS Vol. 1 Ch. 29 v.6-7 (p. 297):
      - Count from planet's sign to its own sign (stronger own sign if dual-lord);
      - Count the same number of signs from that own sign (no 1st/7th Bhava-Arudha exceptions per p. 297).
    """
    def _stronger_own(p_name: str) -> int:
        owns = PLANET_OWN_SIGNS.get(p_name, [])
        if len(owns) == 1:
            return owns[0]
        s1, s2 = owns[0], owns[1]
        c1 = sum(1 for q in PLANETS_9 if planets[q]["sign_index"] == s1)
        c2 = sum(1 for q in PLANETS_9 if planets[q]["sign_index"] == s2)
        if c1 != c2:
            return s1 if c1 > c2 else s2
        return s1 if (s1 % 3) >= (s2 % 3) else s2

    out = {}
    for p in PLANETS_9:
        ps = planets[p]["sign_index"]
        own_s = _stronger_own(p)
        dist = (own_s - ps) % 12
        ga_s = (own_s + dist) % 12
        out[p] = {
            "planet_sign": SIGNS[ps],
            "stronger_own_sign": SIGNS[own_s],
            "graha_arudha_sign_index": ga_s,
            "graha_arudha_sign": SIGNS[ga_s],
        }
    return out


def evaluate_arudha_and_upapada_bphs29_30(
    asc_sign: int, planets: dict, arudha_padas: dict, vargas: dict = None,
) -> dict:
    """
    Evaluate key verbatim BPHS Vol. 1 Ch. 29 (v.8-37: AL finance, losses, 7th, 2nd, AL-A7)
    and Ch. 30 (v.1-43: Upapada, 2nd from UL, co-born & miscellaneous from AL).
    """
    al_s = arudha_padas["AL"]["sign_index"]
    a7_s = arudha_padas["A7"]["sign_index"]
    ul_s = arudha_padas["UL"]["sign_index"]
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    h_al = {p: ((s[p] - al_s) % 12) + 1 for p in PLANETS_9}
    nat_bens = {"Jupiter", "Venus", "Mercury", "Moon"}
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}

    def _rasi_asp_on(target_s: int, group: set) -> list:
        asping = set(rasi_drishti_signs(target_s))
        return [p for p in group if s[p] in asping]

    al_findings = []
    ul_findings = []

    # Ch. 29 v.8-15: 11th & 12th from AL
    s11_al, s12_al = (al_s + 10) % 12, (al_s + 11) % 12
    p11_occ = [p for p in PLANETS_9 if s[p] == s11_al]
    p11_asp = _rasi_asp_on(s11_al, set(PLANETS_9))
    p12_occ = [p for p in PLANETS_9 if s[p] == s12_al]
    p12_asp = _rasi_asp_on(s12_al, set(PLANETS_9))
    rel11 = sorted(set(p11_occ + p11_asp))
    rel12 = sorted(set(p12_occ + p12_asp))
    if rel11:
        has_b = any(p in nat_bens for p in rel11)
        has_m = any(p in nat_mals for p in rel11)
        means = "both virtuous and unconventional means" if (has_b and has_m) else ("virtuous means" if has_b else "unconventional/questionable means")
        unint = " Gains flow uninterrupted (12th from AL unaspected — v.12)." if not rel12 else ""
        al_findings.append({"title": "11th from AL Gains", "effect": f"Planets related to 11th from AL ({', '.join(rel11)}): wealth through {means}.{unint}", "source": "BPHS Ch. 29 v.8-15"})
    if rel12:
        al_findings.append({"title": "12th from AL Expenses", "effect": f"Planets related to 12th from AL ({', '.join(rel12)}): active expenditure channel.", "source": "BPHS Ch. 29 v.16-21"})
        if {"Sun", "Venus", "Rahu"}.issubset(set(p12_occ)):
            al_findings.append({"title": "Loss Through State", "effect": "Sun, Venus & Rahu in 12th from AL: loss via government/state.", "source": "BPHS Ch. 29 v.18"})
        if "Saturn" in p12_occ and "Mars" in p12_occ:
            al_findings.append({"title": "Expenses Through Co-born", "effect": "Saturn & Mars in 12th from AL: expenses through siblings.", "source": "BPHS Ch. 29 v.21"})

    # Ch. 29 v.23-28: 7th & 2nd from AL
    for target_h, lbl in ((7, "7th from AL"), (2, "2nd from AL")):
        occ_t = [p for p in PLANETS_9 if h_al[p] == target_h]
        if target_h == 7 and any(p in ("Rahu", "Ketu") for p in occ_t):
            al_findings.append({"title": "Rahu/Ketu in 7th from AL", "effect": "Stomach/digestive or fire sensitivity.", "source": "BPHS Ch. 29 v.23"})
        if any(p in ("Jupiter", "Venus", "Moon") for p in occ_t):
            al_findings.append({"title": f"Wealth Yoga in {lbl}", "effect": f"{', '.join(p for p in occ_t if p in ('Jupiter','Venus','Moon'))} in {lbl}: strong wealth.", "source": "BPHS Ch. 29 v.25 & v.27"})
        if any(PLANET_EXALTATION.get(p, (-1, 0))[0] == s[p] for p in occ_t):
            al_findings.append({"title": f"Exalted Planet in {lbl}", "effect": "Affluence and fame.", "source": "BPHS Ch. 29 v.26 & v.28"})
    if h_al["Mercury"] == 2:
        al_findings.append({"title": "Mercury in 2nd from AL", "effect": "High command/authority over territory.", "source": "BPHS Ch. 29 v.30"})
    if h_al["Venus"] == 2 or h_al["Venus"] == 1:
        al_findings.append({"title": "Venus in AL / 2nd from AL", "effect": "Poetic talent and eloquent speaking.", "source": "BPHS Ch. 29 v.30 & Ch. 30 v.39"})

    # Ch. 29 v.31-37: AL <-> A7 (Dara Pada) mutual relationship
    rel_a7 = ((a7_s - al_s) % 12) + 1
    if rel_a7 in (1, 4, 5, 7, 9, 10, 3, 11):
        al_findings.append({"title": "AL–Dara Pada (A7) Harmony", "effect": f"A7 ({SIGNS[a7_s]}) is H{rel_a7} from AL ({SIGNS[al_s]}): wealth, status, and marital amity.", "source": "BPHS Ch. 29 v.31-36"})
    elif rel_a7 in (6, 8, 12):
        al_findings.append({"title": "AL–Dara Pada (A7) Friction", "effect": f"A7 ({SIGNS[a7_s]}) is H{rel_a7} (6/8/12) from AL ({SIGNS[al_s]}): friction/strain between couple or wealth hurdles.", "source": "BPHS Ch. 29 v.32 & v.35"})

    # Ch. 30 v.1-22: Upapada (UL) & 2nd from UL
    ul_occ_b = [p for p in nat_bens if s[p] == ul_s]
    ul_asp_b = _rasi_asp_on(ul_s, nat_bens)
    ul_occ_m = [p for p in nat_mals if s[p] == ul_s]
    ul_asp_m = _rasi_asp_on(ul_s, nat_mals)
    if ul_occ_b or ul_asp_b:
        ul_findings.append({"title": "Benefic Influence on Upapada", "effect": f"Benefic support ({', '.join(sorted(set(ul_occ_b + ul_asp_b)))}) on UL ({SIGNS[ul_s]}): happiness from spouse and progeny.", "source": "BPHS Ch. 30 v.2-3"})
    elif ul_occ_m or ul_asp_m:
        ul_findings.append({"title": "Malefic Influence on Upapada", "effect": f"Malefic influence ({', '.join(sorted(set(ul_occ_m + ul_asp_m)))}) on UL without benefic relief: delays or ascetic/detachment tendency in marriage.", "source": "BPHS Ch. 30 v.4-5"})

    ul2_s = (ul_s + 1) % 12
    ul2_occ = [p for p in PLANETS_9 if s[p] == ul2_s]
    ul2_lord = SIGN_LORDS[ul2_s]
    ul_lord = SIGN_LORDS[ul_s]
    if any(p in nat_bens for p in ul2_occ) or _rasi_asp_on(ul2_s, nat_bens):
        ul_findings.append({"title": "2nd from Upapada Benefic Support", "effect": f"2nd from UL ({SIGNS[ul2_s]}) supported by benefics: virtuous, fortunate spouse & marriage longevity.", "source": "BPHS Ch. 30 v.7 & v.15"})
    if any(PLANET_DEBILITATION.get(p, (-1, 0))[0] == s[p] for p in ul2_occ):
        ul_findings.append({"title": "Debilitated Planet in 2nd from UL", "effect": "Classical threat to marital longevity unless relieved by benefics or strong UL/2nd lord.", "source": "BPHS Ch. 30 v.8"})
    if ul2_s == 2:
        ul_findings.append({"title": "Gemini as 2nd from Upapada", "effect": "Taurus UL (Gemini 2nd): classical indicator of multiple marital ties.", "source": "BPHS Ch. 30 v.10"})
    if s[ul2_lord] in PLANET_OWN_SIGNS.get(ul2_lord, []) or s[ul_lord] == ul_s:
        ul_findings.append({"title": "Long-Lived Marital Bond", "effect": f"UL lord ({ul_lord}) or 2nd-from-UL lord ({ul2_lord}) in own sign: protects spouse's longevity to advanced age.", "source": "BPHS Ch. 30 v.11-12"})
    if PLANET_EXALTATION.get(ul_lord, (-1, 0))[0] == s[ul_lord] or PLANET_EXALTATION["Venus"][0] == s["Venus"]:
        ul_findings.append({"title": "Noble Spouse Family", "effect": "Exalted UL lord or Venus: spouse from a noble/respected family.", "source": "BPHS Ch. 30 v.14"})

    # Ch. 30 v.31-36: Co-born from 3rd & 11th from AL
    for ch_h, ch_lbl in ((3, "3rd from AL (younger co-born)"), (11, "11th from AL (elder co-born)")):
        occ_c = [p for p in PLANETS_9 if h_al[p] == ch_h]
        if "Rahu" in occ_c and "Saturn" in occ_c:
            al_findings.append({"title": f"Rahu-Saturn in {ch_lbl}", "effect": "Severe strain/loss regarding co-born.", "source": "BPHS Ch. 30 v.31"})
        if "Ketu" in occ_c:
            al_findings.append({"title": f"Ketu in {ch_lbl}", "effect": "Abundant happiness from sisters.", "source": "BPHS Ch. 30 v.36"})

    return {"al_findings": al_findings, "ul_findings": ul_findings}


# ---------------------------------------------------------------------------
# Chapter 32 — Paraspara Yogakarakas (Mutual Co-Workers, v.25-30)
# ---------------------------------------------------------------------------

def detect_paraspara_yogakarakas_bphs32(asc_sign: int, planets: dict) -> list:
    """
    Detect Paraspara Yogakarakas (Mutual Co-Workers) verbatim per BPHS Vol. 1 Ch. 32 v.25-30 (pp. 321-324):
      - Two planets in mutual angles (1, 4, 7, 10 from each other) that BOTH enjoy Exaltation,
        Own Sign, Moolatrikona, or Friendly dignity act as mutual co-workers.
      - Especially pronounced when both sit in Kendras from Lagna and one occupies House 10.
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_7}
    s = {p: planets[p]["sign_index"] for p in PLANETS_7}

    def _has_dignity(p_name: str) -> bool:
        dig = planet_dignity(p_name, planets)
        return any(k in dig for k in ("Exalted", "Moolatrikona", "Own Sign", "Friend"))

    pairs = []
    for i in range(len(PLANETS_7)):
        for j in range(i + 1, len(PLANETS_7)):
            p1, p2 = PLANETS_7[i], PLANETS_7[j]
            rel = ((s[p2] - s[p1]) % 12) + 1
            if rel not in (1, 4, 7, 10):
                continue
            if not (_has_dignity(p1) and _has_dignity(p2)):
                continue
            in_lagna_kendra = (h[p1] in (1, 4, 7, 10) and h[p2] in (1, 4, 7, 10))
            has_h10 = (h[p1] == 10 or h[p2] == 10)
            tier = (
                "Supreme (Mutual Kendra + H10 — Rule 1)" if (in_lagna_kendra and has_h10)
                else ("Strong (Mutual Kendra from Lagna — Rule 1)" if in_lagna_kendra
                      else "Standard (Mutual Angle Outside Lagna Kendras — Rule 3)")
            )
            pairs.append({
                "planets": [p1, p2],
                "houses": [h[p1], h[p2]],
                "dignities": [planet_dignity(p1, planets), planet_dignity(p2, planets)],
                "tier": tier,
                "source": "BPHS Vol. 1 Ch. 32 v.25-30",
            })
    return pairs


# ---------------------------------------------------------------------------
# Chapter 33 — Full Karakamsa Analysis (v.2-99, pp. 326-340)
# ---------------------------------------------------------------------------

_KK_SIGN_EFFECTS = {
    0:  "Aries Karakamsa: nuisance from rats/cats (heightened if malefic joins) (Ch. 33 v.2).",
    1:  "Taurus Karakamsa: happiness from quadrupeds/assets (Ch. 33 v.3).",
    2:  "Gemini Karakamsa: skin/itch sensitivity or corpulence (Ch. 33 v.3).",
    3:  "Cancer Karakamsa: fear/caution around water (Ch. 33 v.4).",
    4:  "Leo Karakamsa: fear/caution from wild beasts/tigers (Ch. 33 v.4).",
    5:  "Virgo Karakamsa: skin/itch, corpulence, or fire sensitivity (Ch. 33 v.5).",
    6:  "Libra Karakamsa: skill in trade, commerce, and garments/robes (Ch. 33 v.5).",
    7:  "Scorpio Karakamsa: caution from snakes/water; maternal chest sensitivity (Ch. 33 v.6).",
    8:  "Sagittarius Karakamsa: caution against falls from heights or conveyances (Ch. 33 v.6).",
    9:  "Capricorn Karakamsa: gains from water-borne goods, pearls, corals, marine trade (Ch. 33 v.7).",
    10: "Aquarius Karakamsa: builds tanks, reservoirs, public/charitable works (Ch. 33 v.7).",
    11: "Pisces Karakamsa: virtuous path leading toward final emancipation (Moksha) (Ch. 33 v.8).",
}

_KK_PLANET_IN_KK = {
    "Sun":     "Engaged in royal/government assignments (Ch. 33 v.13).",
    "Moon":    "Enjoys pleasures and scholarship (enhanced if Venus aspects) (Ch. 33 v.13).",
    "Mars":    "Courageous, lives through fire/metals, technical/alchemical skill (Ch. 33 v.14).",
    "Mercury": "Skillful in arts and trading, intelligent and educated (Ch. 33 v.14).",
    "Jupiter": "Performs good acts, spiritualism and Vedic learning (Ch. 33 v.15).",
    "Venus":   "Long life (100y potential), sensuous, involved in state affairs (Ch. 33 v.16).",
    "Saturn":  "Pursues livelihood aligned with family lineage/tradition (Ch. 33 v.16).",
    "Rahu":    "Machinery/mechanical skill, archery/strategy, or healer of poisons (Ch. 33 v.17).",
    "Ketu":    "Deals in large enterprises/elephants or covert/unconventional skills (Ch. 33 v.18).",
}

_KK_H5_SCHOLARSHIP = {
    "Jupiter": "All-knowing scholar, writer, versed in Vedas & Vedanta (Ch. 33 v.42, 88).",
    "Venus":   "Poet, eloquent speaker, artistic writer (Ch. 33 v.40, 87).",
    "Mercury": "Scholar of Mimamsa philosophy, analytical writer, or ascetic (Ch. 33 v.38, 43, 89).",
    "Mars":    "Logician, legal/justice acumen, technical/weapon skill (Ch. 33 v.43, 90).",
    "Saturn":  "Slow/reserved in assembly; skilled in archery/precision (Ch. 33 v.39, 43, 89).",
    "Sun":     "Music, Vedanta philosophy, sharp tactical skill (Ch. 33 v.39, 44, 91).",
    "Moon":    "Sankhya philosophy, rhetoric, singing/music (Ch. 33 v.44, 90).",
    "Ketu":    "Mathematician and skilled astrologer; horology/precision instruments (Ch. 33 v.40, 44, 91).",
    "Rahu":    "Machinist, mechanical/astrological insight (Ch. 33 v.40, 44).",
}


def evaluate_karakamsa_bphs33(
    chara_karakas: list, vargas: dict, planets: dict, arudha_padas: dict = None,
) -> dict:
    """
    Comprehensive BPHS Vol. 1 Ch. 33 (v.2-99) Karakamsa interpretation engine:
      - Karakamsa sign effect (v.2-8)
      - Planets occupying Karakamsa (v.13-29)
      - Houses 2..12 from Karakamsa in D-9 (v.30-74), including 5th-house scholarship (v.41-45, 85-93)
        and 12th-house worship deities (v.63-74) + 6th from AmK D-9 (v.74)
      - Jaimini / Karakamsa Kemadruma Yoga (v.94-99): malefics in 2nd & 8th from Karakamsa or AL
    """
    ak = chara_karakas[0]["planet"]
    amk = chara_karakas[1]["planet"] if len(chara_karakas) > 1 else ak
    d9 = vargas["D-9"]["planets"]
    kk_s = d9[ak]
    amk_d9_s = d9[amk]
    nat_bens = {"Jupiter", "Venus", "Mercury", "Moon"}
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}

    def _d9_occ(offset_1based: int, base_s: int = kk_s) -> list:
        ts = (base_s + offset_1based - 1) % 12
        return [p for p in PLANETS_9 if d9[p] == ts]

    findings = []
    findings.append({"section": "Karakamsa Sign", "effect": _KK_SIGN_EFFECTS[kk_s], "source": "BPHS Ch. 33 v.2-8"})

    occ_kk = _d9_occ(1)
    for p in occ_kk:
        findings.append({"section": f"{p} in Karakamsa", "effect": _KK_PLANET_IN_KK[p], "source": "BPHS Ch. 33 v.13-18"})
    if "Rahu" in occ_kk and "Sun" in occ_kk:
        findings.append({"section": "Rahu-Sun in Karakamsa", "effect": "Fear from snakes or physician treating poisons (modified by benefic/malefic aspect).", "source": "BPHS Ch. 33 v.19-22"})

    occ_2, occ_3, occ_4, occ_5 = _d9_occ(2), _d9_occ(3), _d9_occ(4), _d9_occ(5)
    occ_6, occ_7, occ_8, occ_9 = _d9_occ(6), _d9_occ(7), _d9_occ(8), _d9_occ(9)
    occ_10, occ_11, occ_12 = _d9_occ(10), _d9_occ(11), _d9_occ(12)

    if "Ketu" in occ_2 or "Ketu" in occ_3:
        findings.append({"section": "Ketu in 2nd/3rd from KK", "effect": "Speech sensitivity/impediment unless relieved by benefics.", "source": "BPHS Ch. 33 v.93"})
    if occ_3:
        eff3 = "Malefic in 3rd from Karakamsa: makes the native valorous." if any(p in nat_mals for p in occ_3) else "Benefic in 3rd from Karakamsa: gentle/timid disposition."
        findings.append({"section": "3rd from KK", "effect": eff3, "source": "BPHS Ch. 33 v.32"})

    if "Venus" in occ_4 and "Moon" in occ_4:
        findings.append({"section": "4th from KK", "effect": "Venus & Moon in 4th from Karakamsa: palatial/large buildings.", "source": "BPHS Ch. 33 v.33"})
    elif "Rahu" in occ_4 and "Saturn" in occ_4:
        findings.append({"section": "4th from KK", "effect": "Rahu & Saturn in 4th from Karakamsa: stone residence.", "source": "BPHS Ch. 33 v.34"})
    elif "Mars" in occ_4 and "Ketu" in occ_4:
        findings.append({"section": "4th from KK", "effect": "Mars & Ketu in 4th from Karakamsa: brick residence.", "source": "BPHS Ch. 33 v.34"})
    elif "Jupiter" in occ_4:
        findings.append({"section": "4th from KK", "effect": "Jupiter in 4th from Karakamsa: wooden residence.", "source": "BPHS Ch. 33 v.34"})

    for p5 in occ_5:
        findings.append({"section": f"{p5} in 5th from KK", "effect": _KK_H5_SCHOLARSHIP[p5], "source": "BPHS Ch. 33 v.38-45, 85-92"})
    if "Jupiter" in (occ_kk + occ_5) and "Moon" in (occ_kk + occ_5):
        findings.append({"section": "Author Yoga (KK / 5th)", "effect": "Jupiter and Moon in Karakamsa or 5th therefrom: accomplished author/writer.", "source": "BPHS Ch. 33 v.41 & v.85"})

    if occ_6:
        eff6 = "Agriculturist/industrious (malefic in 6th from KK)." if any(p in nat_mals for p in occ_6) else "Indolent/ease-seeking (benefic in 6th from KK)."
        findings.append({"section": "6th from KK", "effect": eff6, "source": "BPHS Ch. 33 v.46"})

    if "Moon" in occ_7 and "Jupiter" in occ_7:
        findings.append({"section": "7th from KK", "effect": "Moon & Jupiter in 7th from Karakamsa: very attractive spouse.", "source": "BPHS Ch. 33 v.47"})
    elif "Venus" in occ_7:
        findings.append({"section": "7th from KK", "effect": "Venus in 7th from Karakamsa: passionate/sensuous spouse.", "source": "BPHS Ch. 33 v.47"})
    elif "Mercury" in occ_7:
        findings.append({"section": "7th from KK", "effect": "Mercury in 7th from Karakamsa: spouse versed in arts.", "source": "BPHS Ch. 33 v.47"})
    elif "Saturn" in occ_7:
        findings.append({"section": "7th from KK", "effect": "Saturn in 7th from Karakamsa: older, pious, or health-sensitive spouse.", "source": "BPHS Ch. 33 v.48"})

    if occ_8:
        l8_kk = SIGN_LORDS[(kk_s + 7) % 12]
        eff8 = "Benefic or 8th lord in 8th from Karakamsa: supports long life." if (any(p in nat_bens for p in occ_8) or l8_kk in occ_8) else "Malefic in 8th from Karakamsa: longevity vulnerability."
        findings.append({"section": "8th from KK", "effect": eff8, "source": "BPHS Ch. 33 v.49"})

    if occ_9:
        eff9 = "Truthful, devoted to elders and dharma (benefic in 9th from KK)." if any(p in nat_bens for p in occ_9) else "Dharma/elder tension in later life (malefic in 9th from KK)."
        findings.append({"section": "9th from KK", "effect": eff9, "source": "BPHS Ch. 33 v.50-51"})

    if occ_10:
        if "Mercury" in occ_10 and "Venus" in occ_10:
            findings.append({"section": "10th from KK", "effect": "Mercury & Venus in 10th from Karakamsa: many gains in business/profession.", "source": "BPHS Ch. 33 v.59"})
        elif any(p in nat_bens for p in occ_10):
            findings.append({"section": "10th from KK", "effect": "Benefic in 10th from Karakamsa: firm riches, sagacious, intelligent.", "source": "BPHS Ch. 33 v.57"})
        else:
            findings.append({"section": "10th from KK", "effect": "Malefic in 10th from Karakamsa: professional hurdles & paternal strain.", "source": "BPHS Ch. 33 v.58"})

    if occ_11:
        eff11 = "Happiness from co-born and gains in every undertaking (benefic in 11th from KK)." if any(p in nat_bens for p in occ_11) else "Famous and valorous, gains via unconventional means (malefic in 11th from KK)."
        findings.append({"section": "11th from KK", "effect": eff11, "source": "BPHS Ch. 33 v.61-62"})

    h12_kk_s = (kk_s + 11) % 12
    worship_deity = None
    if not occ_12:
        findings.append({"section": "12th from KK (Vacant)", "effect": "12th from Karakamsa vacant: expenses remain on good accounts.", "source": "BPHS Ch. 33 v.64"})
    else:
        if "Ketu" in occ_12 and h12_kk_s in (0, 8):
            findings.append({"section": "Moksha Indicator", "effect": "Ketu in 12th from Karakamsa in Aries/Sagittarius: final emancipation (if benefic aspects).", "source": "BPHS Ch. 33 v.66"})
        if "Sun" in occ_12 and "Ketu" in occ_12:
            worship_deity = "Lord Siva (Sun + Ketu in 12th from KK — v.68)"
        elif "Moon" in occ_12 and "Ketu" in occ_12:
            worship_deity = "Goddess Gauri (Moon + Ketu in 12th from KK — v.69)"
        elif "Venus" in occ_12 and "Ketu" in occ_12:
            worship_deity = "Goddess Lakshmi (Venus + Ketu in 12th from KK — v.69)"
        elif "Mars" in occ_12 and "Ketu" in occ_12:
            worship_deity = "Lord Subramanya (Mars + Ketu in 12th from KK — v.70)"
        elif "Rahu" in occ_12:
            worship_deity = "Goddess Durga / fierce deity (Rahu in 12th from KK — v.71)"
        elif "Ketu" in occ_12:
            worship_deity = "Lord Subramanya or Lord Ganesa (Ketu alone in 12th from KK — v.71)"
        if worship_deity:
            findings.append({"section": "12th from KK Devotion", "effect": worship_deity, "source": "BPHS Ch. 33 v.68-73"})

    occ_6_amk = _d9_occ(6, base_s=amk_d9_s)

    kk_kemadruma = any(p in nat_mals for p in occ_2) and any(p in nat_mals for p in occ_8)
    al_kemadruma = False
    if arudha_padas and "AL" in arudha_padas:
        al_s = arudha_padas["AL"]["sign_index"]
        al2_m = any(planets[p]["sign_index"] == (al_s + 1) % 12 for p in nat_mals)
        al8_m = any(planets[p]["sign_index"] == (al_s + 7) % 12 for p in nat_mals)
        al_kemadruma = al2_m and al8_m
    if kk_kemadruma or al_kemadruma:
        where = " and ".join([lbl for lbl, fl in (("Karakamsa", kk_kemadruma), ("Arudha Lagna", al_kemadruma)) if fl])
        findings.append({"section": "Jaimini Kemadruma Yoga", "effect": f"Malefics occupy both 2nd and 8th from {where}: classical financial/status strain during connected Rasi Dasas.", "source": "BPHS Ch. 33 v.94-99"})

    return {
        "karakamsa_sign": SIGNS[kk_s],
        "amk_d9_sign": SIGNS[amk_d9_s],
        "sixth_from_amk_d9_occupants": occ_6_amk,
        "worship_deity_bphs33": worship_deity,
        "jaimini_kemadruma": {"from_karakamsa": kk_kemadruma, "from_arudha_lagna": al_kemadruma},
        "findings": findings,
    }
