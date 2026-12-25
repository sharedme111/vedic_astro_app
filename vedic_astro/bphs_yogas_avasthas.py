"""
Brihat Parasara Hora Sastra (BPHS) Vol. 1 (R. Santhanam) — Chapters 34 to 45 Engine.

Implements verbatim, unambiguous rules from:
  - Ch. 34 (Nodal Yogakaraka v.17 & Non-Yoga conjunction caveats v.20/25/30)
  - Ch. 35 (All 11 remaining Akriti Nabhasa Yogas completing all 32 Nabhasa Yogas)
  - Ch. 36 (Subha/Asubha, Bheri, Mridanga, Srinatha, Sarada, Matsya, Koorma, Khadga,
            Kusuma, Kalanidhi, Kalpadruma/Parijata, Trimurti Hari/Hara/Brahma, Lagna Lord Amsas)
  - Ch. 37 (Lunar distance from Sun v.1; Day-Jupiter / Night-Venus Moon D-9 v.2-4)
  - Ch. 39 (Raja Yogas: Maha Raja, Dinardha/Nisardha +-60m birth, Moon-Venus, Exaltation count)
  - Ch. 40 (Royal Association Yogas via AK/AmK/10th, incl. Errata p. 482 v.6)
  - Ch. 41 (Wealth Yogas v.2-15 & Dasavarga dignity effects for Angular/5th/9th Lords v.18-34)
  - Ch. 42 (Penury / Daridra Yogas v.2-18 + Mars-Saturn-Mercury cancellation)
  - Ch. 43 (Long/Short-life Yogas v.55-78)
  - Ch. 44 (Maraka priority hierarchy, Vipat/Pratyak/Vadha/Vainashika Tara Marakas, Rahu/Ketu Marakas,
            Serpent Decanates v.40, 3rd/8th house indications, Pre-natal abode v.41-42)
  - Ch. 45 (Complete Sayanadi 12-Avastha mathematical engine v.30-39 + Errata p. 482 Anka table
            + all 9x12=108 planetary readings v.40-146 + v.147-154 general rules)
"""

import datetime
from .constants import (
    SIGNS, SIGN_LORDS, PLANETS_7, PLANETS_9, NAKSHATRAS,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_OWN_SIGNS,
    NATURAL_FRIENDS, NATURAL_ENEMIES,
)
from .ephemeris import norm360
from .strengths import graha_drishti_houses


# ---------------------------------------------------------------------------
# Chapters 34–42 — Verbatim BPHS Yoga Detector
# ---------------------------------------------------------------------------

_DASAVARGA_DIGNITY_EFFECTS = {
    "angular": {
        "Parijata": "Liberal (Ch. 41 v.18)",
        "Uttama": "Highly liberal (Ch. 41 v.18)",
        "Gopura": "Endowed with prowess and manliness (Ch. 41 v.18)",
        "Simhasana": "Honorable and prominent (Ch. 41 v.18)",
        "Paravata": "Valorous (Ch. 41 v.18)",
        "Devaloka": "Head of an assembly / high leadership (Ch. 41 v.19)",
        "Brahmaloka": "Sagely and spiritually accomplished (Ch. 41 v.19)",
        "Iravata": "Delighted and celebrated in all quarters (Ch. 41 v.19)",
    },
    "h5": {
        "Parijata": "Takes to learning befitting lineage (Ch. 41 v.20)",
        "Uttama": "Excellent learning (Ch. 41 v.20)",
        "Gopura": "World-wide honors (Ch. 41 v.20)",
        "Simhasana": "Ministerial/advisory eminence (Ch. 41 v.21)",
        "Paravata": "Knowledge of the Supreme Spirit (Ch. 41 v.21)",
        "Devaloka": "Karma Yogi performing worldly & sacred duties (Ch. 41 v.21)",
        "Brahmaloka": "Deeply devoted to the Lord (Ch. 41 v.22)",
        "Iravata": "Pious and virtuous (Ch. 41 v.22)",
    },
    "h9": {
        "Parijata": "Visits holy shrines (Ch. 41 v.23)",
        "Uttama": "Meritorious pilgrimages across lives (Ch. 41 v.23)",
        "Gopura": "Performs sacred sacrificial rites (Ch. 41 v.23)",
        "Simhasana": "Mighty, truthful, sense-conquering seeker (Ch. 41 v.24)",
        "Paravata": "Greatest of ascetics (Ch. 41 v.24)",
        "Devaloka": "Tridandi ascetic / purity of mind, speech & deed (Ch. 41 v.25)",
        "Brahmaloka": "Performs great dharmic works attaining Indra-like merit (Ch. 41 v.26)",
        "Iravata": "Synonym of Dharma and righteousness (Ch. 41 v.27)",
    },
    "lagna_ch36": {
        "Parijata": "Happy (Ch. 36 v.38)",
        "Gopura": "Rich with wealth and grains (Ch. 36 v.38)",
        "Simhasana": "King / sovereign status (Ch. 36 v.38)",
        "Paravata": "Scholar (Ch. 36 v.38)",
        "Devaloka": "Opulent and endowed with conveyances (Ch. 36 v.39)",
        "Iravata": "Famous and honored by kings (Ch. 36 v.39)",
    },
}


def detect_bphs_yogas_ch34_42(
    asc_sign: int,
    planets: dict,
    vargas: dict = None,
    shadbala: dict = None,
    chara_karakas: list = None,
    arudha_padas: dict = None,
    vaiseshikamsa: dict = None,
    panchanga: dict = None,
    birth_dt: datetime.datetime = None,
    vedic_sunrise_dt: datetime.datetime = None,
    vedic_sunset_dt: datetime.datetime = None,
    next_sunrise_dt: datetime.datetime = None,
) -> dict:
    """Detect all clean, unambiguous BPHS Vol. 1 Ch. 34–42 yogas & divisional dignity readings."""
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    l = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    moon_sun = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    waxing = moon_sun < 180.0
    nat_bens = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if waxing else set())
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"} | (set() if waxing else {"Moon"})

    def _is_exalt(p): return PLANET_EXALTATION.get(p, (-1, 0))[0] == s[p]
    def _is_debil(p): return PLANET_DEBILITATION.get(p, (-1, 0))[0] == s[p]
    def _is_own(p):   return s[p] in PLANET_OWN_SIGNS.get(p, [])
    def _is_strong(p):
        if shadbala and p in shadbala:
            return shadbala[p]["strength_ratio"] >= 1.0
        return _is_exalt(p) or _is_own(p)
    def _linked(p1, p2):
        return (s[p1] == s[p2]) or (h[p2] in graha_drishti_houses(p1, h[p1])) or (h[p1] in graha_drishti_houses(p2, h[p2]))

    found = []

    def add(chapter, name, nature, involved, effect, source):
        found.append({
            "chapter": chapter, "name": name, "nature": nature,
            "planets": involved, "effect": effect, "source": source,
        })

    # --- CH. 34: NODAL YOGAKARAKA (v.17) & NON-YOGA EXCEPTIONS (v.20, 25, 30) ---
    k_lords = {l[1], l[4], l[7], l[10]}
    t_lords = {l[1], l[5], l[9]}
    for node in ("Rahu", "Ketu"):
        if h[node] in (1, 4, 7, 10):
            t_links = [tl for tl in t_lords if _linked(node, tl)]
            if t_links:
                add(34, f"Nodal Yogakaraka ({node})", "Benefic", [node] + t_links,
                    f"{node} in Kendra H{h[node]} linked with Trikona lord(s) {', '.join(sorted(t_links))}.", "BPHS Ch. 34 v.17")
        elif h[node] in (5, 9):
            k_links = [kl for kl in k_lords if _linked(node, kl)]
            if k_links:
                add(34, f"Nodal Yogakaraka ({node})", "Benefic", [node] + k_links,
                    f"{node} in Trikona H{h[node]} linked with Kendra lord(s) {', '.join(sorted(k_links))}.", "BPHS Ch. 34 v.17")

    if asc_sign in (0, 2) and s["Jupiter"] == s["Saturn"]:
        add(34, "Non-Yoga Conjunction Caveat (Jupiter–Saturn)", "Challenging", ["Jupiter", "Saturn"],
            f"For {SIGNS[asc_sign]} Lagna, mere conjunction of Jupiter and Saturn does NOT produce auspicious Raja Yoga.", f"BPHS Ch. 34 v.{'20' if asc_sign == 0 else '25'}")
    if asc_sign == 4 and s["Jupiter"] == s["Venus"]:
        add(34, "Non-Yoga Conjunction Caveat (Jupiter–Venus)", "Challenging", ["Jupiter", "Venus"],
            "For Leo Lagna, mere conjunction of Jupiter and Venus does NOT produce auspicious Raja Yoga.", "BPHS Ch. 34 v.30")

    # --- CH. 35: REMAINING 11 AKRITI NABHASA YOGAS (All 7 physical planets) ---
    h7_set = {h[p] for p in PLANETS_7}
    if h7_set <= {1, 7} and 1 in h7_set and 7 in h7_set:
        add(35, "Sakata (Nabhasa) Yoga", "Challenging", list(PLANETS_7), "All 7 planets in H1 & H7: hard toil, poverty/disease unless relieved.", "BPHS Ch. 35 v.11, 24")
    if h7_set <= {4, 10} and 4 in h7_set and 10 in h7_set:
        add(35, "Vihaga Yoga", "Mixed", list(PLANETS_7), "All 7 planets in H4 & H10: fond of roaming, messenger, restless.", "BPHS Ch. 35 v.11, 25")
    if h7_set <= {1, 5, 9} and len(h7_set) == 3:
        add(35, "Sringataka Yoga", "Benefic", list(PLANETS_7), "All 7 planets in H1, H5 & H9: happy, royal favor, wealthy, combative.", "BPHS Ch. 35 v.11, 26")
    if h7_set in ({2, 6, 10}, {3, 7, 11}, {4, 8, 12}):
        add(35, "Hala Yoga", "Challenging", list(PLANETS_7), "All 7 planets in non-Lagna trine (2/6/10, 3/7/11, or 4/8/12): agriculture, toil.", "BPHS Ch. 35 v.11, 27")
    bens_7 = [p for p in PLANETS_7 if p in nat_bens]
    mals_7 = [p for p in PLANETS_7 if p in nat_mals]
    if bens_7 and mals_7:
        if all(h[p] in (1, 7) for p in bens_7) and all(h[p] in (4, 10) for p in mals_7):
            add(35, "Vajra Yoga", "Mixed", list(PLANETS_7), "All benefics in H1/H7 and all malefics in H4/H10: happy at start & end of life, valorous.", "BPHS Ch. 35 v.11, 28")
        if all(h[p] in (4, 10) for p in bens_7) and all(h[p] in (1, 7) for p in mals_7):
            add(35, "Yava Yoga", "Benefic", list(PLANETS_7), "All benefics in H4/H10 and all malefics in H1/H7: religious, wealthy & happy in mid-life.", "BPHS Ch. 35 v.11, 29")
    for st_h in range(1, 13):
        span7 = {((st_h + k - 1) % 12) + 1 for k in range(7)}
        if h7_set == span7:
            if st_h == 1:
                add(35, "Nauka Yoga", "Mixed", list(PLANETS_7), "All 7 planets in 7 continuous houses H1-H7: water-borne livelihood, famous.", "BPHS Ch. 35 v.14, 36")
            elif st_h == 4:
                add(35, "Koota Yoga", "Challenging", list(PLANETS_7), "All 7 planets in 7 continuous houses H4-H10: fortresses/hills, crafty.", "BPHS Ch. 35 v.14, 37")
            elif st_h == 7:
                add(35, "Chatra Yoga", "Benefic", list(PLANETS_7), "All 7 planets in 7 continuous houses H7-H1: helps kin, dear to kings, intelligent, long-lived.", "BPHS Ch. 35 v.14, 38")
            elif st_h == 10:
                add(35, "Chapa (Dhanus) Yoga", "Mixed", list(PLANETS_7), "All 7 planets in 7 continuous houses H10-H4: keeps secrets, happy in mid-life.", "BPHS Ch. 35 v.14, 39")
            else:
                add(35, "Ardha Chandra Yoga", "Benefic", list(PLANETS_7), f"All 7 planets in 7 continuous houses from non-Kendra H{st_h}: commander, splendorous, dear to king, gems & gold.", "BPHS Ch. 35 v.40")
            break

    # --- CH. 36: MANY OTHER YOGAS ---
    l1, l2, l4, l5, l7, l9, l10 = l[1], l[2], l[4], l[5], l[7], l[9], l[10]
    occ_1_b = [p for p in nat_bens if h[p] == 1]
    occ_1_m = [p for p in nat_mals if h[p] == 1]
    if occ_1_b and not occ_1_m:
        add(36, "Subha Yoga (Lagna Benefic)", "Benefic", occ_1_b, "Benefic in Lagna: eloquent, charming, virtuous.", "BPHS Ch. 36 v.1-2")
    elif occ_1_m and not occ_1_b:
        add(36, "Asubha Yoga (Lagna Malefic)", "Challenging", occ_1_m, "Malefic in Lagna: sensuous/unethical temptation unless counteracted.", "BPHS Ch. 36 v.1-2")

    if _is_strong(l9) and (
        all(any(h[p] == hn for p in PLANETS_7) for hn in (12, 1, 2, 7))
        or all(h[p] in (1, 4, 7, 10) for p in ("Venus", "Jupiter", l1))
    ):
        add(36, "Bheri Yoga", "Benefic", sorted({"Venus", "Jupiter", l1, l9}), "Wealth, family, fame, virtuous conduct and royal status.", "BPHS Ch. 36 v.15-16")

    if _is_strong(l1) and all(h[p] in (1, 4, 5, 7, 9, 10) or _is_own(p) or _is_exalt(p) for p in PLANETS_7 if p != l1):
        add(36, "Mridanga Yoga", "Benefic", list(PLANETS_7), "Strong Lagna lord with all planets in Kendras/Trikonas/Own/Exaltation: kingly & happy.", "BPHS Ch. 36 v.17")

    if h[l7] == 10 and _is_exalt(l10) and s[l10] == s[l9]:
        add(36, "Srinatha Yoga", "Benefic", sorted({l7, l9, l10}), "7th lord in H10 + exalted 10th lord conjoined 9th lord: Indra-like eminence.", "BPHS Ch. 36 v.18")

    if (h[l10] == 5 and h["Mercury"] in (1, 4, 7, 10) and s["Sun"] == 4 and _is_strong("Sun")) or (
        h["Mars"] == 11 and any(((s[bp] - s["Moon"]) % 12) + 1 in (1, 5, 9) for bp in ("Jupiter", "Mercury"))
    ):
        add(36, "Sarada Yoga", "Benefic", sorted({l10, "Mercury", "Jupiter", "Mars"}), "Wealth, scholarship, piety, royal favor.", "BPHS Ch. 36 v.19-20")

    h5_occ = [p for p in PLANETS_7 if h[p] == 5]
    if any(h[b] == 1 for b in nat_bens) and any(h[b] == 9 for b in nat_bens) and any(p in nat_bens for p in h5_occ) and any(p in nat_mals for p in h5_occ) and any(h[m] == 4 for m in nat_mals) and any(h[m] == 8 for m in nat_mals):
        add(36, "Matsya Yoga", "Benefic", list(PLANETS_7), "Benefics H1/H9, mixed H5, malefics H4/H8: astrologer, kind, learned, famous.", "BPHS Ch. 36 v.21-22")

    if h[l2] == 9 and h[l9] == 2 and h[l1] in (1, 4, 5, 7, 9, 10):
        add(36, "Khadga Yoga", "Benefic", sorted({l1, l2, l9}), "2nd-9th lord exchange with Lagna lord in Kendra/Trikona: wealth, Shastra learning, strength.", "BPHS Ch. 36 v.25-26")

    if (asc_sign % 3 == 1) and h["Venus"] in (1, 4, 7, 10) and h["Moon"] in (1, 5, 9) and any(s[b] == s["Moon"] for b in (nat_bens - {"Moon"})) and h["Saturn"] == 10:
        add(36, "Kusuma Yoga", "Benefic", ["Venus", "Moon", "Saturn"], "Fixed Lagna with Venus Kendra, Moon trine w/ benefic, Saturn H10: charitable, kingly.", "BPHS Ch. 36 v.29-30")

    if h["Jupiter"] in (2, 5) and (h["Jupiter"] in graha_drishti_houses("Mercury", h["Mercury"])) and (h["Jupiter"] in graha_drishti_houses("Venus", h["Venus"])):
        add(36, "Kalanidhi Yoga", "Benefic", ["Jupiter", "Mercury", "Venus"], "Jupiter in H2/H5 aspected by Mercury & Venus: virtuous, honored, healthy, wealthy, learned.", "BPHS Ch. 36 v.31-32")

    # Kalpadruma / Parijata Yoga (v.33-34, verified on Bal Gangadhar Tilak pp. 379-380)
    if vargas and "D-9" in vargas:
        p_a = l1
        p_b = SIGN_LORDS[s[p_a]]
        p_c = SIGN_LORDS[s[p_b]]
        p_d = SIGN_LORDS[vargas["D-9"]["planets"][p_c]]
        chain = [p_a, p_b, p_c, p_d]
        if all(h[q] in (1, 4, 5, 7, 9, 10) or _is_exalt(q) for q in chain):
            add(36, "Kalpadruma (Parijata) Yoga", "Benefic", list(dict.fromkeys(chain)),
                f"4-step dispositor chain ({' -> '.join(chain)}) all in Kendras/Trikonas or exalted: royal status, wealth, piety.", "BPHS Ch. 36 v.33-34")

    # Trimurti Yogas: Hari, Hara, Brahma (v.35-36)
    trim_bens = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if waxing else set())
    for y_name, base_p, offs in (
        ("Hari Yoga (Trimurti)", l2, (2, 8, 12)),
        ("Hara Yoga (Trimurti)", l7, (4, 8, 9)),
        ("Brahma Yoga (Trimurti)", l1, (4, 10, 11)),
    ):
        bs = s[base_p]
        if all(any(((s[bp] - bs) % 12) + 1 == off for bp in trim_bens) for off in offs):
            add(36, y_name, "Benefic", [base_p] + sorted(trim_bens),
                f"Benefics occupy houses {offs} from {base_p}: happy, learned, wealth and progeny.", "BPHS Ch. 36 v.35-36")

    # --- CH. 37: LUNAR DISTANCE FROM SUN (v.1) & DAY-JUPITER / NIGHT-VENUS MOON D-9 (v.2-4) ---
    mo_from_su = ((s["Moon"] - s["Sun"]) % 12) + 1
    lunar_dist_grade = (
        "Little (Moon in Kendra from Sun — Ch. 37 v.1)" if mo_from_su in (1, 4, 7, 10)
        else ("Medium (Moon in Panaphara from Sun — Ch. 37 v.1)" if mo_from_su in (2, 5, 8, 11)
              else "Excellent (Moon in Apoklima from Sun — Ch. 37 v.1)")
    )
    if vargas and "D-9" in vargas and panchanga is not None:
        mo_d9 = vargas["D-9"]["planets"]["Moon"]
        mo_d9_lord = SIGN_LORDS[mo_d9]
        mo_d9_good = (mo_d9 == 3) or (mo_d9_lord in NATURAL_FRIENDS["Moon"])
        is_day = bool(panchanga.get("is_day_birth", True))
        if mo_d9_good:
            if is_day and (h["Moon"] in graha_drishti_houses("Jupiter", h["Jupiter"])):
                add(37, "Daytime Lunar-Jupiter Navamsa Yoga", "Benefic", ["Moon", "Jupiter"],
                    "Day birth: Moon in own/friendly D-9 aspected by Jupiter -> wealth & happiness.", "BPHS Ch. 37 v.2")
            elif (not is_day) and (h["Moon"] in graha_drishti_houses("Venus", h["Venus"])):
                add(37, "Nighttime Lunar-Venus Navamsa Yoga", "Benefic", ["Moon", "Venus"],
                    "Night birth: Moon in own/friendly D-9 aspected by Venus -> wealth & happiness.", "BPHS Ch. 37 v.3")

    # --- CH. 39 & 40: RAJA & ROYAL ASSOCIATION YOGAS ---
    ak = chara_karakas[0]["planet"] if chara_karakas else None
    amk = chara_karakas[1]["planet"] if chara_karakas and len(chara_karakas) > 1 else None
    pk = next((x["planet"] for x in (chara_karakas or []) if x["code"] == "PK"), None)

    if h[l1] == 5 and h[l5] == 1:
        add(39, "Maha Raja Yoga (H1–H5 Exchange)", "Benefic", [l1, l5], "Lagna and 5th lords exchange signs: famous and happy.", "BPHS Ch. 39 v.6")
    if ak and pk and all(h[q] in (1, 5) or _is_exalt(q) or _is_own(q) for q in (ak, pk)):
        add(39, "Maha Raja Yoga (AK–PK)", "Benefic", [ak, pk], f"Atmakaraka ({ak}) & Putrakaraka ({pk}) in H1/H5/Own/Exaltation.", "BPHS Ch. 39 v.6-7")

    if birth_dt and vedic_sunrise_dt and vedic_sunset_dt and next_sunrise_dt:
        dinardha = vedic_sunrise_dt + (vedic_sunset_dt - vedic_sunrise_dt) / 2
        nisardha = vedic_sunset_dt + (next_sunrise_dt - vedic_sunset_dt) / 2
        if abs((birth_dt - dinardha).total_seconds()) <= 3600.0 or abs((birth_dt - nisardha).total_seconds()) <= 3600.0:
            which = "Dinardha (Solar Midday)" if abs((birth_dt - dinardha).total_seconds()) <= 3600.0 else "Nisardha (Solar Midnight)"
            add(39, f"{which} Raja Yoga", "Benefic", ["Sun"],
                f"Birth within 2.5 ghatis (60 min) of exact local {which}: auspicious royal/leadership birth time.", "BPHS Ch. 39 v.40")

    mv_rel = ((s["Venus"] - s["Moon"]) % 12) + 1
    if mv_rel in (3, 7, 11):
        add(39, "Moon–Venus Raja Yoga", "Benefic", ["Moon", "Venus"],
            f"Moon and Venus in mutual H{mv_rel} (3/11 or 7th opposition): elegance and status.", "BPHS Ch. 39 v.41")

    exalted_7 = [p for p in PLANETS_7 if _is_exalt(p)]
    if len(exalted_7) >= 4:
        lvl = "Emperor (6+ exalted — v.46)" if len(exalted_7) >= 6 else "King even from ordinary birth (4-5 exalted — v.45)"
        add(39, f"Multi-Exaltation Raja Yoga ({len(exalted_7)} planets)", "Benefic", exalted_7, lvl, "BPHS Ch. 39 v.44-46")

    if amk:
        amk_disp = SIGN_LORDS[s[amk]]
        if _linked(l10, amk) or _linked(l10, amk_disp):
            add(40, "Royal Court Chief Yoga (10th–AmK)", "Benefic", sorted({l10, amk, amk_disp}),
                f"10th lord ({l10}) linked with Amatyakaraka ({amk}) or its dispositor ({amk_disp}): high government/institutional leadership.", "BPHS Ch. 40 v.1")
        if h[amk] in (1, 5, 9) or (_is_strong(amk) and (_is_own(amk) or _is_exalt(amk))):
            add(40, "King's Minister Yoga (AmK)", "Benefic", [amk],
                f"Amatyakaraka ({amk}) strong/dignified or in H1/H5/H9: ministerial eminence & fame.", "BPHS Ch. 40 v.4-5")
    if ak and amk and (h[ak] in (1, 4, 5, 7, 9, 10) or h[amk] in (1, 4, 5, 7, 9, 10)):
        add(40, "Royal Patronage Yoga (AK/AmK in Kendra/Trikona)", "Benefic", [ak, amk],
            "Atmakaraka or Amatyakaraka in Kendra/Trikona from Lagna (per Errata p. 482): royal patronage.", "BPHS Ch. 40 v.6")
    if h[l1] == 10 and h[l10] == 1:
        add(40, "Royal Association (H1–H10 Exchange)", "Benefic", [l1, l10], "1st and 10th lords in mutual exchange.", "BPHS Ch. 40 v.13")

    # --- CH. 41: GREAT AFFLUENCE (v.2-8) & OWN-LAGNA WEALTH (v.9-15) ---
    if h[l5] == 5 and h[l[11]] == 11:
        add(41, "BPHS Great Affluence Yoga (Own H5 & H11)", "Benefic", [l5, l[11]],
            f"5th lord ({l5}) in H5 and 11th lord ({l[11]}) in H11: great riches.", "BPHS Ch. 41 v.2-8")
    own_lag_partners = {
        "Sun": ("Mars", "Jupiter"), "Moon": ("Mercury", "Jupiter"), "Mars": ("Mercury", "Venus", "Saturn"),
        "Mercury": ("Saturn", "Jupiter"), "Jupiter": ("Mercury", "Mars"), "Venus": ("Saturn", "Mercury"),
        "Saturn": ("Mars", "Jupiter"),
    }
    if h[l1] == 1 and all(_linked(l1, partner) for partner in own_lag_partners.get(l1, ())):
        add(41, f"Own-Lagna Wealth Yoga ({l1})", "Benefic", [l1] + list(own_lag_partners[l1]),
            f"Lagna lord {l1} in own Lagna linked with {', '.join(own_lag_partners[l1])}: assured wealth.", "BPHS Ch. 41 v.9-15")

    # --- CH. 42: PENURY / DARIDRA YOGAS (v.2-18) ---
    l6, l8, l12 = l[6], l[8], l[12]
    marakas = {l2, l7}
    if h[l1] == 12 and h[l12] == 1 and any(_linked(l12, mk) for mk in marakas):
        add(42, "Daridra Yoga (H1–H12 Exchange + Maraka)", "Challenging", [l1, l12], "Lagna & 12th lords exchange with Maraka link: financial drain.", "BPHS Ch. 42 v.2")
    if h[l1] == 6 and h[l6] == 1 and any(_linked(l6, mk) for mk in marakas):
        add(42, "Daridra Yoga (H1–H6 Exchange + Maraka)", "Challenging", [l1, l6], "Lagna & 6th lords exchange with Maraka link: financial strain.", "BPHS Ch. 42 v.3")
    if (h["Ketu"] == 1 or s["Ketu"] == s["Moon"]) and h[l1] == 8:
        add(42, "Daridra Yoga (Ketu–Lagna/Moon + L1 in H8)", "Challenging", [l1, "Ketu"], "Ketu in H1 or with Moon while Lagna lord sits in H8: penury warning.", "BPHS Ch. 42 v.4")
    if h[l1] in (6, 8, 12) and any(s[m] == s[l1] for m in (nat_mals - {l1})) and (_is_debil(l2) or SIGN_LORDS[s[l2]] in NATURAL_ENEMIES.get(l2, set())):
        add(42, "Daridra Yoga (Afflicted L1 Dusthana + Weak L2)", "Challenging", [l1, l2], "Lagna lord in Dusthana w/ malefic while 2nd lord debilitated/enemy: severe financial decline.", "BPHS Ch. 42 v.5")
    if h["Mars"] == 2 and h["Saturn"] == 2:
        if 2 in graha_drishti_houses("Mercury", h["Mercury"]):
            add(42, "Cancelled Penury -> Great Wealth (Ma+Sa H2 aspected by Me)", "Benefic", ["Mars", "Saturn", "Mercury"],
                "Mars & Saturn in H2 aspected by Mercury turns penury into great wealth!", "BPHS Ch. 42 v.16-17")
        else:
            add(42, "Daridra Yoga (Mars–Saturn in H2)", "Challenging", ["Mars", "Saturn"],
                "Mars & Saturn together in H2 without Mercury aspect: destruction of wealth.", "BPHS Ch. 42 v.16")
    if h["Sun"] == 2 and (2 in graha_drishti_houses("Saturn", h["Saturn"])):
        add(42, "Daridra Yoga (Sun H2 aspected by Saturn)", "Challenging", ["Sun", "Saturn"], "Sun in H2 aspected by Saturn: financial strain.", "BPHS Ch. 42 v.17-18")
    elif h["Saturn"] == 2 and (2 in graha_drishti_houses("Sun", h["Sun"])):
        add(42, "Daridra Yoga (Saturn H2 aspected by Sun)", "Challenging", ["Saturn", "Sun"], "Saturn in H2 aspected by Sun: financial strain.", "BPHS Ch. 42 v.18")

    # Divisional Dignity Readings (Ch. 36 v.38-39 & Ch. 41 v.18-27)
    div_dignity_readings = {}
    if vaiseshikamsa:
        for key_lbl, pl_name, tbl_k in (
            ("lagna_lord_ch36", l1, "lagna_ch36"),
            ("h5_lord_ch41", l5, "h5"),
            ("h9_lord_ch41", l9, "h9"),
        ):
            t_name = vaiseshikamsa.get(pl_name, {}).get("dasavarga", {}).get("title", "Ordinary")
            eff = _DASAVARGA_DIGNITY_EFFECTS[tbl_k].get(t_name)
            if eff:
                div_dignity_readings[key_lbl] = {"planet": pl_name, "dasavarga_amsa": t_name, "effect": eff}

    return {
        "yogas": found,
        "lunar_distance_from_sun_ch37_v1": lunar_dist_grade,
        "divisional_dignity_effects": div_dignity_readings,
    }


# ---------------------------------------------------------------------------
# Chapters 43 & 44 — Longevity Yogas, Maraka Hierarchy, Serpent Decanates & Abodes
# ---------------------------------------------------------------------------

_SERPENT_DECANATES = {(3, 2), (3, 3), (7, 1), (11, 3)}  # BPHS Ch. 44 v.40: Cn 2/3, Sc 1, Pi 3

_CH44_H3_DEATH_CAUSES = {
    "Sun": "Authority / legal punishment or cardiac strain (Ch. 44 v.25)",
    "Moon": "Pulmonary / lung / kapha disorder (Ch. 44 v.26)",
    "Mars": "Wounds, weapons, fire/electricity, accidents, thirst (Ch. 44 v.26)",
    "Mercury": "Severe fevers (Ch. 44 v.29)",
    "Jupiter": "Swelling, tumours, dropsy (Ch. 44 v.30)",
    "Venus": "Urinary / kidney disorder (Ch. 44 v.30)",
    "Saturn": "Chronic debility, poison/falls/confinement when linked with Rahu (Ch. 44 v.27)",
    "Rahu": "Poison, water, fire, falls or confinement when linked with Saturn (Ch. 44 v.27)",
}

_CH44_H8_DEATH_CAUSES = {
    "Sun": "Fire", "Moon": "Water", "Mars": "Weapons", "Mercury": "Fever",
    "Jupiter": "Diseases", "Venus": "Hunger", "Saturn": "Thirst",
}


def evaluate_longevity_and_marakas_bphs43_44(
    asc_sign: int,
    asc_lon: float,
    planets: dict,
    shadbala: dict = None,
) -> dict:
    """
    Verbatim BPHS Vol. 1 Ch. 43 (v.55-78 Long/Short-life yogas) & Ch. 44 (Maraka hierarchy,
    Vipat/Pratyak/Vadha/Vainashika Tara Marakas, Rahu/Ketu Marakas, Serpent Decanates, Pre-natal abode).
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    l = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    moon_sun = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    waxing = moon_sun < 180.0
    nat_bens = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if waxing else set())
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"} | (set() if waxing else {"Moon"})

    long_yogas, short_yogas = [], []
    if any(h[b] in (1, 4, 7, 10) for b in nat_bens) and (any(s[b] == s[l[1]] for b in (nat_bens - {l[1]})) or h[l[1]] in graha_drishti_houses("Jupiter", h["Jupiter"])):
        long_yogas.append("Benefic in Kendra + Lagna lord linked with benefic/Jupiter (BPHS Ch. 43 v.60)")
    if all(h[m] in (3, 6, 11) for m in ("Sun", "Mars", "Saturn")) and all(h[b] in (1, 4, 7, 10) for b in ("Jupiter", "Venus", "Mercury")):
        long_yogas.append("Malefics in H3/6/11 and benefics in Kendras (BPHS Ch. 43 v.65)")
    if (asc_sign % 3 == 2) and (h[l[1]] in (1, 4, 5, 7, 9, 10) or PLANET_EXALTATION[l[1]][0] == s[l[1]]):
        long_yogas.append("Dual Lagna with Lagna lord in Kendra/Trikona/Exaltation (BPHS Ch. 43 v.69)")
    if any(PLANET_EXALTATION[q][0] == s[q] and (s[q] == s["Saturn"] or s[q] == s[l[1]]) for q in PLANETS_7):
        long_yogas.append("Saturn or Lagna lord conjoined an exalted planet (BPHS Ch. 43 v.64)")
    if h[l[1]] in (6, 8, 12) and any(s[m] == s[l[1]] for m in (nat_mals - {l[1]})) and not any(s[b] == s[l[1]] or h[l[1]] in graha_drishti_houses(b, h[b]) for b in (nat_bens - {l[1]})):
        short_yogas.append("Lagna lord in Dusthana w/ malefic and no benefic relief (BPHS Ch. 43 v.75)")
    if any(h[m] == 12 for m in nat_mals) and any(h[m] == 2 for m in nat_mals) and not (any(h[b] in (2, 12) for b in nat_bens)):
        short_yogas.append("Malefics in H12 & H2 without benefic relief (BPHS Ch. 43 v.77)")

    h2_mals = [p for p in PLANETS_7 if h[p] == 2 and p in nat_mals]
    h7_mals = [p for p in PLANETS_7 if h[p] == 7 and p in nat_mals]
    sat_linked_maraka = (s["Saturn"] in (s[l[2]], s[l[7]]) or h["Saturn"] in (2, 7))
    maraka_hierarchy = {
        "primary_h2": sorted(set([l[2]] + h2_mals)),
        "secondary_h7": sorted(set([l[7]] + h7_mals)),
        "tertiary_h8_h3_h12": sorted({l[8], l[3], l[12]}),
        "saturn_first_killer_flag": sat_linked_maraka,
        "source": "BPHS Vol. 1 Ch. 44 v.3-9",
    }

    nak_idx = min(26, max(0, int(norm360(planets["Moon"]["longitude"]) // (360.0 / 27.0))))
    tara_marakas = {
        "short_life_vipat_3rd":     {"nakshatra": NAKSHATRAS[(nak_idx + 2) % 27][0],  "dasa_lord": NAKSHATRAS[(nak_idx + 2) % 27][1]},
        "medium_life_pratyak_5th":  {"nakshatra": NAKSHATRAS[(nak_idx + 4) % 27][0],  "dasa_lord": NAKSHATRAS[(nak_idx + 4) % 27][1]},
        "long_life_vadha_7th":      {"nakshatra": NAKSHATRAS[(nak_idx + 6) % 27][0],  "dasa_lord": NAKSHATRAS[(nak_idx + 6) % 27][1]},
        "vainashika_23rd_star":     {"nakshatra": NAKSHATRAS[(nak_idx + 22) % 27][0], "dasa_lord": NAKSHATRAS[(nak_idx + 22) % 27][1]},
        "source": "BPHS Vol. 1 Ch. 44 v.15-21",
    }

    nodal_marakas = []
    for nd in ("Rahu", "Ketu"):
        reasons = []
        if h[nd] in (1, 2, 7, 8, 12):
            reasons.append(f"occupies H{h[nd]}")
        if s[nd] in (s[l[2]], s[l[7]]):
            reasons.append("conjoined a Maraka lord")
        if nd == "Rahu" and asc_sign in (7, 9):
            reasons.append(f"primary Maraka for {SIGNS[asc_sign]} Lagna (v.23)")
        if reasons:
            nodal_marakas.append({"node": nd, "reasons": reasons})

    drek_num = min(3, int((norm360(asc_lon) % 30.0) // 10.0) + 1)
    h8_sign = (asc_sign + 7) % 12
    is_serpent_22nd = (h8_sign, drek_num) in _SERPENT_DECANATES

    h3_sign = (asc_sign + 2) % 12
    place_of_end = ("Foreign / away from home (Movable H3)" if h3_sign % 3 == 0 else ("Own home (Fixed H3)" if h3_sign % 3 == 1 else "On the way / transit (Dual H3)"))
    h3_occ = [p for p in PLANETS_9 if h[p] == 3]
    h8_occ = [p for p in PLANETS_7 if h[p] == 8]

    stronger_lum = "Sun" if (not shadbala or shadbala["Sun"]["total_virupas"] >= shadbala["Moon"]["total_virupas"]) else "Moon"
    lum_lon = planets[stronger_lum]["longitude"]
    lum_d3_s = (int(norm360(lum_lon) // 30.0) + (min(2, int((lum_lon % 30.0) // 10.0)) * 4)) % 12
    lum_d3_lord = SIGN_LORDS[lum_d3_s]
    _ABODE_MAP = {
        "Jupiter": "World of Gods (Devaloka)", "Venus": "World of Manes (Pitriloka)", "Moon": "World of Manes (Pitriloka)",
        "Sun": "World of Yama / Earth", "Mars": "World of Yama / Earth",
        "Mercury": "Netherworld / Karmic realm", "Saturn": "Netherworld / Karmic realm",
    }

    return {
        "long_life_yogas_ch43": long_yogas,
        "short_life_yogas_ch43": short_yogas,
        "maraka_hierarchy_ch44": maraka_hierarchy,
        "tara_marakas_ch44": tara_marakas,
        "nodal_marakas_ch44": nodal_marakas,
        "serpent_22nd_decanate_ch44_v40": is_serpent_22nd,
        "h3_death_indicators": {
            "place_by_h3_modality": place_of_end,
            "occupants": {p: _CH44_H3_DEATH_CAUSES.get(p, "Mixed") for p in h3_occ},
            "h8_occupants": {p: _CH44_H8_DEATH_CAUSES.get(p, "Mixed") for p in h8_occ},
        },
        "prenatal_abode_ch44_v41": {
            "stronger_luminary": stronger_lum,
            "drekkana_lord": lum_d3_lord,
            "abode": _ABODE_MAP.get(lum_d3_lord, "Unknown"),
        },
    }


# ---------------------------------------------------------------------------
# Chapter 45 (v.30–155, pp. 453–482 + Errata p. 482) — Complete Sayanadi Avasthas
# ---------------------------------------------------------------------------

SAYANADI_NAMES = [
    "Sayana", "Upavesana", "Netrapani", "Prakasana", "Gamana", "Agamana",
    "Sabha", "Agama", "Bhojana", "Nrityalipsa", "Kautuka", "Nidra",
]

_SAYANADI_PLANET_INDEX = {
    "Sun": 1, "Moon": 2, "Mars": 3, "Mercury": 4, "Jupiter": 5,
    "Venus": 6, "Saturn": 7, "Rahu": 8, "Ketu": 9,
}

_SAYANADI_ADDITAMENT = {
    "Sun": 5, "Moon": 2, "Mars": 2, "Mercury": 3, "Jupiter": 5,
    "Venus": 3, "Saturn": 3, "Rahu": 4, "Ketu": 4,
}

# Anka value (1..5) per BPHS Ch. 45 p. 456 + Errata p. 482 (Group 4 has 'Sa' स, not duplicate 'Ma' म)
_ANKA_SYLLABLE_GROUPS = (
    (1, ("a", "ka", "chha", "dha", "bha", "va", "wa")),
    (2, ("i", "ee", "kha", "ja", "na", "ma", "sha")),
    (3, ("u", "oo", "ga", "jha", "ta", "pa", "ya")),
    (4, ("e", "ai", "gha", "tha", "pha", "fa", "ra", "sa")),
    (5, ("o", "au", "cha", "da", "ba", "la", "ha")),
)


def _name_first_syllable_anka(name: str) -> int:
    """Map the first syllable of native's name to Anka value 1..5 per BPHS Ch. 45 p. 456 + Errata p. 482."""
    clean = "".join(ch for ch in (name or "A").strip().lower() if ch.isalpha())
    if not clean:
        return 1
    for prefix_len in (4, 3, 2, 1):
        pref = clean[:prefix_len]
        for anka, sylls in _ANKA_SYLLABLE_GROUPS:
            for sy in sylls:
                if pref == sy or (len(sy) >= 2 and sy.endswith("a") and pref == sy[:-1]):
                    return anka
    first = clean[0]
    return {"a": 1, "i": 2, "u": 3, "e": 4, "o": 5}.get(first, 1)


_SAYANADI_EFFECTS = {
    "Sun": {
        1: "Digestive deficiency, bilious/pitta strain, cardiac/health vigilance (v.40).",
        2: "Heavy toil, litigation, financial strain, hard-heartedness (v.41).",
        3: "Happy, wise, helpful, prowess, wealth and royal favor (v.42).",
        4: "Liberal, wealthy, eminent speaker, meritorious, strong, charming (v.43).",
        5: "Foreign residence, restless/fearful, short-tempered, financial strain (v.44).",
        6: "Restless travel, strained domestic/social harmony, harsh impulses (v.45).",
        7: "Helpful, wealthy with gems/lands/houses, virtuous, affectionate (v.46).",
        8: "Distressed by enemies, fickle, proud, strained vitality (v.47).",
        9: "Joint pains, headaches, financial leakage, erratic strength (v.48).",
        10: "Honored by scholars, poetic/learned, respected by leaders (v.49).",
        11: "Happy, spiritual knowledge, poetry, royal circles (some rival caution) (v.50).",
        12: "Drowsy/fatigued, distant living, marital & financial strain (v.51).",
    },
    "Moon": {
        1: "Honorable yet sluggish/sensuous, financial leakage (v.52).",
        2: "Health sensitivity, limited wealth, harsh impulses (v.53).",
        3: "Chronic health vigilance, talkative, restless tendencies (v.54).",
        4: "Worldly fame, virtues recognized by authority, assets, pilgrimages (v.55).",
        5: "Waning: eye/sight strain & harshness; Waxing: anxiety/fear (v.56).",
        6: "Honorable yet foot/health sensitivity and financial struggle (v.57).",
        7: "Eminent, honored by leaders, charming, virtuous (v.58).",
        8: "Talkative & virtuous (if dark fortnight: health/marital friction) (v.59).",
        9: "Full Moon: honor, conveyances, status & family; Waning: reduced results (v.60).",
        10: "Strong Moon: music, aesthetic connoisseur, vigor; Waning: restless (v.61).",
        11: "Leadership, wealth, romantic charm (v.62).",
        12: "Waxing w/ Jupiter: very eminent; otherwise financial drain via relationships (v.63).",
    },
    "Mars": {
        1: "Prone to wounds, skin/itch and ulcers (v.64).",
        2: "Strong, eminent, wealthy yet harsh/unconventional ethics (v.65).",
        3: "In Lagna: financial strain; in other houses: leadership of a city (v.66).",
        4: "Shines with virtues, honored by authority (in H5: family caution; w/ Rahu: fall) (v.67).",
        5: "Always roaming, boils/ulcers, friction with women, financial decline (v.68).",
        6: "Virtuous, gems, majestic gait, defeats enemies, removes miseries (v.69).",
        7: "Exalted: war/strategy skill & wealth; H5/9/12 caution; else court scholar & rich (v.70).",
        8: "Health/ear/gout sensitivity, timid, rough company (v.71).",
        9: "Strong: fine food & comforts; Weak: dishonorable/base acts (v.72).",
        10: "Earns wealth via government/leaders, gold, diamonds and corals (v.73).",
        11: "Curious, friends and sons; if exalted: honored by authority & virtuous (v.74).",
        12: "Short-tempered, financial/health strain unless well-buffered (v.75).",
    },
    "Mercury": {
        1: "In Lagna: limb/eye sensitivity; in other houses: licentious/restless (v.76).",
        2: "In Lagna: 7 principal virtues; malefic link -> penury, benefic -> wealth (v.77).",
        3: "Honorable yet unsatisfied; in H5: daughters & wealth via authority (v.78).",
        4: "Charitable, merciful, crosses ocean of learning, sharp discrimination (v.79).",
        5: "Frequents royal/executive courts; enduring prosperity (Lakshmi) (v.80).",
        6: "Same high court/prosperity results as Gamana (v.81).",
        7: "Exalted: Kubera-like wealth, king/minister, devoted to Vishnu/Shiva, Moksha (v.82).",
        8: "Gains wealth through service, 2 sons & fame-bringing daughter (v.83).",
        9: "Financial losses via litigation, fear of authority, fickle mind (v.84).",
        10: "Honor, conveyances, gems, sons, scholarship recognized in assemblies (v.85).",
        11: "Lagna: music skill; H7/8: sensuous; H9: meritorious & heavenly ascent (v.86).",
        12: "Restless sleep, neck/joint strain, litigation with kin, financial loss (v.87).",
    },
    "Jupiter": {
        1: "Strong yet soft-spoken, tawny complexion, rival vigilance (v.88).",
        2: "Talkative, proud, authority/enemy friction, limb ulcers (v.89).",
        3: "Health/financial strain, fond of music & dance (v.90).",
        4: "Virtuous, happy, splendorous, pilgrimages; exalted -> Kubera-like greatness (v.91).",
        5: "Adventurous, happy with friends, scholarly, Vedic learning & wealth (v.92).",
        6: "Retinue, fine family & enduring wealth (Lakshmi never leaves) (v.93).",
        7: "Brihaspati-like eloquence, rubies/corals, vehicles, supreme learning (v.94).",
        8: "Conveyances, honors, children, noble, literary, virtuous, kingly (v.95).",
        9: "Fine food, conveyances & enduring prosperity (v.96).",
        10: "Royal honors, wealthy, Dharma & Tantra knowledge, master grammarian (v.97).",
        11: "Curious, very rich, shines like Sun, kind, honored by leaders, court scholar (v.98).",
        12: "Poor judgment in undertakings, financial hardship unless buffered (v.99).",
    },
    "Venus": {
        1: "Strong yet dental sensitivity, short temper, financial/sensuous leakage (v.100).",
        2: "Nine gems & gold ornaments, ever happy, defeats rivals, royal honors (v.101).",
        3: "H1/7/10: eye-related expenses; other houses: large houses & assets (v.102).",
        4: "Own/Exalt/Friend: regal majesty, skilled in poetry and music (v.103).",
        5: "Maternal longevity caution, separation from kin, fear of rivals (v.104).",
        6: "Abundant wealth, pilgrimages, enthusiastic (hand/foot sensitivity) (v.105).",
        7: "Eminence in royal/executive court, virtuous, Kubera-like wealth, charitable (v.106).",
        8: "Delayed wealth, rival/family friction, health vigilance (v.107).",
        9: "Hunger/health/rival strain; exception in Virgo -> very rich & honored by scholars (v.108).",
        10: "Literature, intelligence, musical instruments, meritorious & affluent (v.109).",
        11: "Indra-like eminence, assembly leadership, learned, enduring Lakshmi (v.110).",
        12: "Service-oriented, critical, heroic, talkative, wandering (v.111).",
    },
    "Saturn": {
        1: "Early-life health/appetite strain, becoming wealthy later in life (v.112).",
        2: "Troubled by enemies/authority, ulcers, self-respecting under pressure (v.113).",
        3: "Charming spouse, wealth, royal favor, friends, many arts, eloquent (v.114).",
        4: "Very virtuous, wealthy, intelligent, merciful, devoted to Lord Shiva (v.115).",
        5: "Very rich, sons, overcomes rivals' territories, court scholar (v.116).",
        6: "Struggles for patronage, domestic/family strain, wandering (v.117).",
        7: "Great wealth of gems & gold, deep judicial/political acumen, brilliant (v.118).",
        8: "Health sensitivity, difficulty gaining authority's patronage (v.119).",
        9: "Enjoys fine food yet weak eyesight and restless mind (v.120).",
        10: "Righteous, extremely opulent, honored by leaders, brave/heroic (v.121).",
        11: "Lands and wealth, happy, pleasures, poetry and arts (v.122).",
        12: "Rich, charming virtues, valorous, defeats fierce enemies (v.123).",
    },
    "Rahu": {
        1: "Miseries generally; EXCEPT in Aries, Taurus, Gemini, Virgo -> wealth & grains (v.124).",
        2: "Ulcers, yet royal association & high honor despite financial strain (v.125).",
        3: "Eye sensitivity, fear from snakes/thieves/rivals, financial decline (v.126).",
        4: "High position, auspicious acts, financial rise, prosperity in foreign lands (v.127).",
        5: "Numerous children, scholarly, wealthy, charitable, honored by authority (v.128).",
        6: "Irritable, financial/judgment strain, frugal, restless (v.129).",
        7: "Scholarly, frugal, many virtues, wealth and happiness (v.130).",
        8: "Mental distress, litigation/rivals, financial leakage, emaciated (v.131).",
        9: "Appetite/resource strain, domestic/progeny friction (v.132).",
        10: "Chronic health & eye vigilance, rival pressure, financial decline (v.133).",
        11: "Positional instability, ethical temptations (v.134).",
        12: "Repository of virtues, spouse & children, bold, proud, very affluent (v.135).",
    },
    "Ketu": {
        1: "In Aries, Taurus, Gemini, Virgo -> plenty of wealth; other signs -> health strain (v.136).",
        2: "Ulcers, vata/windy ailments, rival/snake vigilance (v.137).",
        3: "Eye sensitivity, friction with authority/rivals (v.138).",
        4: "Wealthy, righteous, foreign residence, enthusiastic, serves authority (v.139).",
        5: "Many sons, abundant wealth, scholarly, virtuous, charitable, eminent (v.140).",
        6: "Health/financial strain, sharp speech/biting criticism (v.141).",
        7: "Talkative, proud, frugal, unconventional/occult learning (v.142).",
        8: "Litigations with relatives, health & rival friction (v.143).",
        9: "Hunger/resource/health strain, wandering (v.144).",
        10: "Health & eye vigilance, restless/contrarian planning (v.145).",
        11: "Positional displacement, restless wandering, ethical tests (v.146).",
        12: "Wealth and grains, virtuous, joyful/sportive life (v.147).",
    },
}


def compute_sayanadi_avasthas_bphs45(
    asc_sign: int,
    planets: dict,
    birth_dt: datetime.datetime,
    vedic_sunrise_dt: datetime.datetime,
    name: str = "Native",
) -> dict:
    """
    Exact BPHS Vol. 1 Ch. 45 v.30–155 (pp. 453–482 + Errata p. 482) Sayanadi Avasthas:
      - A = ((s * p * n) + a + g + r) % 12  (12 if 0)
      - Stage 1: R = (A * A + fs) % 12
      - Stage 2: sub = (R + pa) % 3 -> 1=Drishti (Medium), 2=Cheshta (Full), 0=Vicheshta (Negligible)
    """
    nak_span = 360.0 / 27.0
    a_janma = min(27, max(1, int(norm360(planets["Moon"]["longitude"]) // nak_span) + 1))
    elapsed_min = (birth_dt - vedic_sunrise_dt).total_seconds() / 60.0
    if elapsed_min < 0:
        elapsed_min += 1440.0
    g_ghati = int(elapsed_min / 24.0) + 1
    r_asc = (asc_sign % 12) + 1
    fs_anka = _name_first_syllable_anka(name)

    sub_map = {1: ("Drishti", "Medium"), 2: ("Cheshta", "Full"), 0: ("Vicheshta", "Negligible")}
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    nat_bens = {"Jupiter", "Venus", "Mercury", "Moon"}

    by_planet = {}
    general_rules = []
    for pl in PLANETS_9:
        lon = norm360(planets[pl]["longitude"])
        s_nak = min(27, max(1, int(lon // nak_span) + 1))
        p_idx = _SAYANADI_PLANET_INDEX[pl]
        n_nav = min(9, max(1, int((lon % 30.0) // (30.0 / 9.0)) + 1))

        av_num = ((s_nak * p_idx * n_nav) + a_janma + g_ghati + r_asc) % 12 or 12
        av_name = SAYANADI_NAMES[av_num - 1]
        stage1 = (av_num * av_num + fs_anka) % 12
        sub_code = (stage1 + _SAYANADI_ADDITAMENT[pl]) % 3
        sub_name, sub_strength = sub_map[sub_code]

        by_planet[pl] = {
            "avastha_num": av_num,
            "avastha": av_name,
            "sub_state": sub_name,
            "effect_intensity": sub_strength,
            "effect": _SAYANADI_EFFECTS[pl][av_num],
            "inputs": {"s": s_nak, "p": p_idx, "n": n_nav, "a": a_janma, "g": g_ghati, "r": r_asc, "fs": fs_anka},
        }

        h_pl = ((planets[pl]["sign_index"] - asc_sign) % 12) + 1
        if pl in nat_bens and av_name == "Sayana":
            general_rules.append(f"Benefic {pl} in Sayana Avastha (v.147): auspicious effects at all times.")
        if pl in nat_mals and av_name == "Bhojana":
            general_rules.append(f"Malefic {pl} in Bhojana Avastha in H{h_pl} (v.148): threatens house significations.")
        if pl in nat_mals and h_pl == 5 and av_name in ("Nidra", "Sayana"):
            general_rules.append(f"Malefic {pl} in H5 in {av_name} Avastha (v.150): unexpectedly auspicious effects.")
        if pl in nat_mals and h_pl == 8 and av_name in ("Nidra", "Sayana"):
            general_rules.append(f"Malefic {pl} in H8 in {av_name} Avastha (v.151): caution against authority/sudden peril.")
        if pl in nat_mals and h_pl == 10 and av_name in ("Sayana", "Bhojana"):
            general_rules.append(f"Malefic {pl} in H10 in {av_name} Avastha (v.153): struggles through own actions.")
        if pl == "Moon" and h_pl == 10 and av_name in ("Kautuka", "Prakasana"):
            general_rules.append("Moon in H10 in Kautuka/Prakasana Avastha (v.154): confers Raja Yoga!")

    return {
        "name_first_syllable_anka": fs_anka,
        "birth_running_ghati": g_ghati,
        "by_planet": by_planet,
        "general_rules_v147_154": general_rules,
        "source": "BPHS Vol. 1 Ch. 45 v.30-155 (with Errata p. 482)",
    }
