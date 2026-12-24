"""
Genuine, Unfiltered Classical Jyotish Diagnostic Engine (Zero Sugarcoating).
Synthesizes transparent positive AND negative/challenging chart realities directly from:
  - Brihat Parasara Hora Sastra (BPHS Vols. 1 & 2: Ch. 3-4, 9-10, 24, 34, 42, 45, 50)
  - Phaladeepika (Mantreswara: Ch. 1-2, 6-7, 13-15, 18, 26)
  - Brihat Jataka (Varahamihira: Ch. 1-2, 6, 12-23)
  - Vedic Astrology: An Integrated Approach (P.V.R. Narasimha Rao: Ch. 7, 13, 14, 25)
  - How to Judge a Horoscope (Dr. B.V. Raman Vols. 1 & 2)

Covers:
  1. Badhaka Sthana & Badhakesh obstruction diagnosis
  2. Mrityu Bhaga (Fateful Degrees) & Gandanta (Water-Fire Karmic Knots)
  3. 22nd Drekkana (Khara) & 64th Navamsa crisis trigger points
  4. Balarishta (Ch. 9), Dina-Mrityu/Dina-Roga (Phaladeepika Ch. 13), & Arishta Bhanga (Ch. 10)
  5. Planetary Conjunctions (Phaladeepika Ch. 18 — both strengths & hard shadows)
  6. Unfiltered 6-Pillar Life Audit (Health, Wealth, Career, Marriage, Mind, Right-Now Reality Check)
  7. Complete Classical Reference Tables (12 Signs & 9 Planets from BPHS Ch. 3-4 & Phaladeepika Ch. 1-2, 14)
"""

from .constants import (
    SIGNS, SIGN_SANSKRIT, SIGN_LORDS, SIGN_ELEMENTS, SIGN_MODALITIES,
    SIGN_GUNAS, SIGN_DIRECTIONS, SIGN_RISING, SIGN_BODY_PARTS, SIGN_VARNA, SIGN_DOSHA,
    BADHAKA_SIGNS, PLANETS_7, PLANETS_9, PLANET_INFO, HOUSE_INFO,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_OWN_SIGNS,
)
from .ephemeris import norm360, norm180, sign_dms_str
from .vargas import varga_sign
from .strengths import graha_drishti_houses

# Classical Mrityu Bhaga (Fateful Degrees per sign 0=Aries..11=Pisces, Phaladeepika Ch. 13 / Jataka Parijata)
MRITYU_BHAGA_DEGREES = {
    "Sun":       [20,  9, 12,  6,  8, 24, 16, 17, 22,  2,  3, 23],
    "Moon":      [26, 12, 13, 25, 24, 11, 26, 14, 13, 25,  5, 12],
    "Mars":      [19, 28, 25, 23, 29, 28, 14, 21,  2, 15, 11,  6],
    "Mercury":   [15, 14, 13, 12,  8, 18, 20, 10, 21, 22,  7,  5],
    "Jupiter":   [19, 29, 12, 27,  6,  4, 13, 10, 17, 11, 15, 28],
    "Venus":     [28, 15, 11, 17, 10, 13,  4,  6, 27, 12, 29, 19],
    "Saturn":    [10,  4,  7,  9, 12, 16,  3, 18, 28, 14, 13, 15],
    "Rahu":      [14, 13, 12, 11, 24, 23, 22, 21, 10, 20, 18,  8],
    "Ketu":      [ 8, 18, 20, 10, 21, 22, 23, 24, 11, 12, 13, 14],
    "Ascendant": [ 1,  9, 22, 22, 25,  2,  4, 23, 18, 20, 24, 10],
}

# Classical Planetary Diseases & Body Governance (Phaladeepika Ch. 14 & BPHS Ch. 3)
PLANET_CLASSICAL_EXT = {
    "Sun":     {"cabinet": "King",             "dhatu": "Bones",        "taste": "Pungent",   "diseases": "Heart, eyes, fevers, pitta/heat imbalances, bone/spine strain"},
    "Moon":    {"cabinet": "Queen",            "dhatu": "Blood",        "taste": "Saline",    "diseases": "Mind/anxiety, sleep, lungs/cold/kapha, fluid retention, left eye"},
    "Mars":    {"cabinet": "Commander",        "dhatu": "Marrow",       "taste": "Bitter",    "diseases": "Blood pressure, injuries, burns, surgeries, inflammation, impulsive accidents"},
    "Mercury": {"cabinet": "Crown Prince",     "dhatu": "Skin",         "taste": "Mixed",     "diseases": "Nervous system, skin allergies, speech/ENT, overthinking/stress"},
    "Jupiter": {"cabinet": "Minister / Guru",  "dhatu": "Fat / Adipose","taste": "Sweet",     "diseases": "Liver, metabolic/weight/sugar balance, ears, overindulgence"},
    "Venus":   {"cabinet": "Minister",         "dhatu": "Reproductive", "taste": "Sour",      "diseases": "Kidneys, urinary/reproductive system, hormones, eyes, luxury excess"},
    "Saturn":  {"cabinet": "Servant / Judge",  "dhatu": "Muscles/Nerves","taste": "Astringent","diseases": "Chronic fatigue, joints/knees/teeth, vata/wind disorders, depression, delays"},
    "Rahu":    {"cabinet": "Outcaste / Army",  "dhatu": "Nervous/Toxins","taste": "Mixed",    "diseases": "Hard-to-diagnose allergies, phobias, digestive/gastric issues, sudden shocks"},
    "Ketu":    {"cabinet": "Flag / Ascetic",   "dhatu": "Subtle / Cuts","taste": "Pungent",   "diseases": "Sudden fevers, unexplained pains, surgeries, skin eruptions, detachment"},
}

# Classical Two-Planet Conjunction Delineations (Phaladeepika Ch. 18 — balanced pros + hard truths)
CONJUNCTION_EFFECTS = {
    ("Sun", "Moon"):      ("Amavasya / New Moon Conjunction", "Strong singular focus and technical skill, but emotional subjectivity, restlessness, and tension between ego and feelings (Phaladeepika Ch. 18 v.1)."),
    ("Sun", "Mars"):      ("Surya-Mangal Conjunction", "Fierce drive, administrative courage, and mechanical/executive vigor; hard edge: quick temper, impatience, heat/blood pressure, and clashes with authority."),
    ("Sun", "Mercury"):   ("Budha-Aditya Conjunction", "Sharp intellect, wit, and analytical communication; caution if Mercury is combust (Kopa): over-identifying ego with opinions or nervous fatigue."),
    ("Sun", "Jupiter"):   ("Surya-Guru Conjunction", "Principled leadership, respect from mentors/institutions, and ethical authority; watch out for pride or rigid moralizing."),
    ("Sun", "Venus"):     ("Surya-Shukra Conjunction", "Artistic eye and refined taste; hard truth: ego clashes in love/marriage and pressurized Venusian harmony when Venus is combust."),
    ("Sun", "Saturn"):    ("Surya-Shani Conjunction", "Deep perseverance under pressure; hard truth: classical father/authority friction, delayed recognition, self-doubt, and heavy karmic duty."),
    ("Sun", "Rahu"):      ("Surya Grahan (Solar Eclipse) Yoga", "Unconventional ambition and ability to break traditions; hard truth: insecurity around authority/father, sudden reputation tests, and ego restlessness."),
    ("Sun", "Ketu"):      ("Surya-Ketu Conjunction", "Spiritual insight and independence from applause; hard truth: intermittent detachment from status, low vitality spells, or strained paternal bond."),
    ("Moon", "Mars"):     ("Chandra-Mangala Conjunction", "Bold financial enterprise and emotional resilience; hard truth: reactive anger, impulsive spending, and periodic domestic friction."),
    ("Moon", "Mercury"):  ("Chandra-Budha Conjunction", "Eloquent, persuasive, commercially sharp mind; hard truth: overthinking, emotional mood swings, and nervous restlessness."),
    ("Moon", "Jupiter"):  ("Gajakesari Conjunction", "Generosity, moral intelligence, teaching ability, and lasting respect; watch out for over-optimism or neglecting gritty details."),
    ("Moon", "Venus"):    ("Chandra-Shukra Conjunction", "Aesthetic charm, warmth, and social popularity; hard truth: comfort-seeking, emotional indulgence, or indecisiveness in relationships."),
    ("Moon", "Saturn"):   ("Punarphoo / Vish Yoga (Moon-Saturn)", "Disciplined realism, endurance, and serious responsibility; hard truth: emotional heaviness, pessimism, self-criticism, delays in personal satisfaction, and maternal/domestic weight (Phaladeepika Ch. 18)."),
    ("Moon", "Rahu"):     ("Chandra Grahan (Lunar Eclipse) Yoga", "Magnetic imagination and non-traditional intuition; hard truth: intense anxiety, overthinking, obsessive emotional loops, and unpredictable mood swings."),
    ("Moon", "Ketu"):     ("Chandra-Ketu Conjunction", "Deep intuition, psychic sensitivity, and spiritual detachment; hard truth: feelings of inner isolation, emotional withdrawal, or restless dissatisfaction."),
    ("Mars", "Mercury"):  ("Mangal-Budha Conjunction", "Sharp debate, engineering/analytical speed, and tactical mind; hard truth: blunt or sarcastic speech, arguments, and impulsive decisions."),
    ("Mars", "Jupiter"):  ("Guru-Mangala Conjunction", "Energetic leadership, principled action, and capacity to command projects; watch out for righteousness turning into stubbornness."),
    ("Mars", "Venus"):    ("Mangal-Shukra Conjunction", "Passionate creativity, magnetism, and strong vitality; hard truth: intense relationship drama, jealousy, or impulsive indulgence."),
    ("Mars", "Saturn"):   ("Shani-Mangal Conjunction", "Tremendous stamina and mechanical/strategic grit; hard truth: classical 'brake + accelerator' frustration, suppressed anger, injury risk, and slow hard-fought wins."),
    ("Mars", "Rahu"):     ("Angarak Yoga (Mars-Rahu)", "Fearless pioneering energy and capacity for massive breakthroughs; hard truth: explosive temper, recklessness, accident/injury risk, and volatile conflicts."),
    ("Mars", "Ketu"):     ("Kujavat Ketu (Mars-Ketu)", "Razor-sharp technical/surgical focus and fearless independence; hard truth: abrupt temper, sudden cuts/accidents, and burning bridges impulsively."),
    ("Mercury", "Jupiter"):("Budha-Guru Conjunction", "Scholarly wisdom, eloquence, advisory stature, and financial/educational talent; watch out for scattered focus."),
    ("Mercury", "Venus"): ("Lakshmi-Narayana Conjunction", "Refined speech, artistic/commercial polish, and social grace; caution against prioritizing appearances over substance."),
    ("Mercury", "Saturn"):("Budha-Shani Conjunction", "Methodical research, structured writing, and analytical depth; hard truth: dry skepticism, slow trust, or chronic worry."),
    ("Mercury", "Rahu"):  ("Budha-Rahu Conjunction", "Clever innovation, media/tech savvy, and unconventional strategy; hard truth: over-cleverness, nervous strain, or communication misunderstandings."),
    ("Mercury", "Ketu"):  ("Budha-Ketu Conjunction", "Penetrating research and intuitive pattern recognition; hard truth: blunt speech, sudden memory lapses, or unconventional logic others misread."),
    ("Jupiter", "Venus"): ("Guru-Shukra Conjunction", "Both great preceptors together — learning, advisory skill, and material comforts; hard truth: inner tug-of-war between idealism (Jupiter) and worldly indulgence (Venus)."),
    ("Jupiter", "Saturn"):("Brahma / Karma-Dharma Conjunction", "Serious philosophical maturity, institutional building, and enduring judgment; hard truth: slow expansion, heavy responsibilities, and conservative self-restraint."),
    ("Jupiter", "Rahu"):  ("Guru-Chandal Yoga", "Iconoclastic brilliance and success in foreign/modern fields; hard truth: friction with orthodox mentors, questionable shortcuts if unchecked, and philosophical restlessness."),
    ("Jupiter", "Ketu"):  ("Ganesha / Moksha Conjunction", "Authentic spiritual depth, research mastery, and ethical detachment; hard truth: disillusionment with shallow materialism."),
    ("Venus", "Saturn"):  ("Shukra-Shani Conjunction", "Loyal, enduring craftsmanship, real estate/design discipline, and mature love; hard truth: delayed romance, emotional reserve, or heavy duty inside marriage."),
    ("Venus", "Rahu"):    ("Shukra-Rahu Conjunction", "Glamour, unconventional allure, and foreign/media gains; hard truth: illusion or excess in romance, impulse luxury spending, and boundary tests."),
    ("Venus", "Ketu"):    ("Shukra-Ketu Conjunction", "Refined spiritual aesthetics and deep past-life bonds; hard truth: periodic dissatisfaction or emotional detachment in conventional romance."),
    ("Saturn", "Rahu"):   ("Shrapit Yoga (Saturn-Rahu)", "Formidable stamina in technology, systems, or foreign work; hard truth: heavy karmic delays, hidden opposition, chronic stress, and hard lessons in patience."),
    ("Saturn", "Ketu"):   ("Shani-Ketu Conjunction", "Ascetic discipline, deep investigation, and renunciation of fluff; hard truth: stark career/routine pivots, chronic dryness/fatigue, and feeling isolated in duty."),
}


def compute_badhaka_analysis(asc_sign: int, planets: dict) -> dict:
    """Badhaka Sthana & Badhakesh obstruction diagnosis (BPHS Vol. 2 Ch. 50 / PVR Ch. 7)."""
    mod = SIGN_MODALITIES[asc_sign]
    badh_house = 11 if mod == "Movable" else (9 if mod == "Fixed" else 7)
    badh_sign = BADHAKA_SIGNS[asc_sign]
    badh_lord = SIGN_LORDS[badh_sign]
    bl_house = planets[badh_lord]["house"]
    bl_sign = planets[badh_lord]["sign"]
    bl_dig = planets[badh_lord]["dignity"]
    occ_badh = [p for p in PLANETS_9 if planets[p]["sign_index"] == badh_sign]

    warnings = []
    warnings.append(
        f"For {SIGNS[asc_sign]} ({mod} Lagna), House {badh_house} ({SIGNS[badh_sign]}) is the Badhaka Sthana (house of hidden/unexplained obstacles), ruled by Badhakesh {badh_lord}."
    )
    warnings.append(
        f"Badhakesh {badh_lord} sits in House {bl_house} ({bl_sign}, {bl_dig}), bringing periodic friction, unexpected delays, or complex tests into {HOUSE_INFO[bl_house][0]} ({HOUSE_INFO[bl_house][1].split(',')[0].lower()} & {HOUSE_INFO[bl_house][1].split(',')[1].strip().lower()})."
    )
    if occ_badh:
        warnings.append(f"Planet(s) occupying Badhaka House {badh_house}: {', '.join(occ_badh)} — their Dasas can trigger sudden detours before breakthroughs.")
    else:
        warnings.append(f"No planet occupies Badhaka House {badh_house} directly, which limits obstruction mainly to {badh_lord}'s periods and aspects.")

    return {
        "lagna_modality": mod,
        "badhaka_house": badh_house,
        "badhaka_sign": SIGNS[badh_sign],
        "badhakesh": badh_lord,
        "badhakesh_house": bl_house,
        "badhakesh_sign": bl_sign,
        "badhakesh_dignity": bl_dig,
        "occupants": occ_badh,
        "summary": " ".join(warnings),
    }


def compute_mrityu_bhaga_and_gandanta(ascendant: dict, planets: dict) -> dict:
    """
    Detect exact Mrityu Bhaga hits (within ±1.0 deg of fateful degree) and Gandanta
    (Water-Fire sign junctions: last 3°20' of Pi/Cn/Sc or first 3°20' of Ar/Le/Sg).
    """
    mb_hits = []
    gandanta_hits = []

    bodies = [("Ascendant", ascendant["longitude"], ascendant["sign_index"], ascendant["degree_in_sign"])] + [
        (p, planets[p]["longitude"], planets[p]["sign_index"], planets[p]["degree_in_sign"]) for p in PLANETS_9
    ]

    water_end_signs = {3: "Ashlesha-Magha (Cancer-Leo)", 7: "Jyeshtha-Mula (Scorpio-Sagittarius)", 11: "Revati-Ashwini (Pisces-Aries)"}
    fire_start_signs = {0: "Revati-Ashwini (Pisces-Aries)", 4: "Ashlesha-Magha (Cancer-Leo)", 8: "Jyeshtha-Mula (Scorpio-Sagittarius)"}
    gand_orb = 3.0 + 1.0 / 3.0  # 3°20' (1 Nakshatra Pada)

    for name, lon, s_idx, deg in bodies:
        # 1. Mrityu Bhaga (±1.0 deg orb)
        mb_deg = MRITYU_BHAGA_DEGREES[name][s_idx]
        diff = abs(deg - mb_deg)
        if diff <= 1.0:
            mb_hits.append({
                "body": name,
                "sign": SIGNS[s_idx],
                "degree": round(deg, 2),
                "mrityu_degree": mb_deg,
                "orb": round(diff, 2),
                "note": f"{name} is within {diff:.2f}° of its Mrityu Bhaga ({mb_deg}° {SIGNS[s_idx]}). Demands extra caution during its Dasa/Antardasa and major transits (Phaladeepika Ch. 13).",
            })

        # 2. Gandanta (Water-Fire junctions)
        if s_idx in water_end_signs and deg >= (30.0 - gand_orb):
            dist_junc = 30.0 - deg
            gandanta_hits.append({
                "body": name,
                "sign": SIGNS[s_idx],
                "degree": round(deg, 2),
                "junction": water_end_signs[s_idx],
                "intensity": "Deep (<1°)" if dist_junc <= 1.0 else "Active (Pada 4)",
                "note": f"{name} at {deg:.2f}° {SIGNS[s_idx]} lies in Water-end Gandanta ({water_end_signs[s_idx]}): intense emotional/karmic transition point requiring grounding.",
            })
        elif s_idx in fire_start_signs and deg <= gand_orb:
            gandanta_hits.append({
                "body": name,
                "sign": SIGNS[s_idx],
                "degree": round(deg, 2),
                "junction": fire_start_signs[s_idx],
                "intensity": "Deep (<1°)" if deg <= 1.0 else "Active (Pada 1)",
                "note": f"{name} at {deg:.2f}° {SIGNS[s_idx]} lies in Fire-start Gandanta ({fire_start_signs[s_idx]}): raw, intense karmic knot—brings bold breakthroughs after turbulent early lessons.",
            })

    return {"mrityu_bhaga": mb_hits, "gandanta": gandanta_hits}


def compute_khara_and_64th_navamsa(asc_lon: float, planets: dict) -> dict:
    """
    Compute the 22nd Drekkana (Khara — 8th house sign in D-3) and 64th Navamsa
    (4th sign from Moon & Lagna in D-9) — classical crisis/health sensitivity lords.
    """
    d3_asc = varga_sign(asc_lon, 3)
    d3_8th_sign = (d3_asc + 7) % 12  # 8th sign from D-3 Lagna = 22nd Drekkana sign (wait: exact 22nd Drekkana from asc_lon = varga_sign(asc_lon + 210, 3)!)
    khara_sign = varga_sign(norm360(asc_lon + 210.0), 3)
    khara_lord = SIGN_LORDS[khara_sign]

    # 64th Navamsa from Moon and from Lagna (advance 63 Navamsas = 63 * 3°20' = 210° -> exact 8th house in Rasi = 4th sign in D-9!)
    nav64_moon_sign = varga_sign(norm360(planets["Moon"]["longitude"] + 210.0), 9)
    nav64_moon_lord = SIGN_LORDS[nav64_moon_sign]
    nav64_lag_sign = varga_sign(norm360(asc_lon + 210.0), 9)
    nav64_lag_lord = SIGN_LORDS[nav64_lag_sign]

    return {
        "khara_22nd_drekkana": {
            "sign": SIGNS[khara_sign],
            "lord": khara_lord,
            "note": f"22nd Drekkana (Khara) falls in {SIGNS[khara_sign]}, ruled by {khara_lord}. Transits of Saturn/Mars/Rahu here or {khara_lord}'s sub-periods can test health and resilience.",
        },
        "navamsa_64th_from_moon": {
            "sign": SIGNS[nav64_moon_sign],
            "lord": nav64_moon_lord,
            "note": f"64th Navamsa from Moon falls in {SIGNS[nav64_moon_sign]}, ruled by {nav64_moon_lord}. Sensitive emotional/physical trigger point during heavy transits.",
        },
        "navamsa_64th_from_lagna": {
            "sign": SIGNS[nav64_lag_sign],
            "lord": nav64_lag_lord,
        },
    }


def compute_balarishta_and_antidotes(asc_sign: int, planets: dict, panchanga: dict) -> dict:
    """
    Audit classical Balarishta / Arishta factors (BPHS Vol. 1 Ch. 9 & Phaladeepika Ch. 13)
    AND Arishta Bhanga antidotes (BPHS Vol. 1 Ch. 10) honestly without hiding either side.
    """
    h = {p: planets[p]["house"] for p in PLANETS_9}
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    nat_bens = {"Jupiter", "Venus", "Mercury"}
    risks = []
    antidotes = []

    # Risks (BPHS Ch. 9)
    if h["Moon"] in (6, 8, 12):
        risks.append(f"Moon placed in Dusthana House {h['Moon']} (BPHS Ch. 9 v.3): indicates early emotional/health sensitivity.")
    if any(p in nat_mals and h[p] == 1 for p in PLANETS_9) and any(p in nat_mals and h[p] == 7 for p in PLANETS_9):
        risks.append("Natural malefics across 1/7 axis: puts strain on vitality and partnerships if unmitigated.")
    if h["Mars"] in (1, 8) and (planets["Mars"]["sign_index"] in (planets["Saturn"]["sign_index"], planets["Sun"]["sign_index"])):
        risks.append("Mars in House 1 or 8 conjoined Saturn/Sun (BPHS Ch. 9 v.6): classical accident/vitality warning.")
    # BPHS Vol. 1 Ch. 9 v.4: Retrograde natural benefic in H6, H8, or H12 aspected by a malefic when Lagna has no benefic
    ben_in_lagna = any(p in nat_bens and h[p] == 1 for p in PLANETS_9)
    if not ben_in_lagna:
        for bp in nat_bens:
            if planets[bp].get("retrograde") and h[bp] in (6, 8, 12):
                mal_asp = [mp for mp in nat_mals if h[bp] in graha_drishti_houses(mp, h[mp])]
                if mal_asp:
                    risks.append(
                        f"Retrograde benefic {bp} in Dusthana House {h[bp]} aspected by {', '.join(mal_asp)} without a benefic in Lagna (BPHS Ch. 9 v.4): classical Balarishta vulnerability."
                    )
    # Phaladeepika Ch. 13 v.8: Dina-Mrityu & Dina-Roga (daytime births only)
    nak_n = panchanga["nakshatra"]["name"]
    pada = panchanga["nakshatra"]["pada"]
    if panchanga["is_day_birth"]:
        if (nak_n in ("Dhanishtha", "Hasta") and pada == 1) or (nak_n in ("Uttara Bhadrapada", "Ashlesha") and pada == 2) or (nak_n in ("Bharani", "Mula") and pada == 4):
            risks.append(f"Daytime birth in {nak_n} Pada {pada} triggers Dina-Mrityu Yoga (Phaladeepika Ch. 13 v.8): requires extra health vigilance.")
        if (nak_n in ("Ashlesha", "Uttara Bhadrapada") and pada == 1) or (nak_n in ("Bharani", "Mula") and pada == 2) or (nak_n in ("Uttara Phalguni", "Shravana") and pada == 3) or (nak_n in ("Swati", "Mrigashira") and pada == 4):
            risks.append(f"Daytime birth in {nak_n} Pada {pada} triggers Dina-Roga Yoga (Phaladeepika Ch. 13 v.8): proneness to recurring ailments.")

    # Antidotes / Arishta Bhanga (BPHS Ch. 10)
    bens_in_kendra = [p for p in nat_bens if h[p] in (1, 4, 7, 10)]
    if bens_in_kendra:
        antidotes.append(f"Strong benefic(s) {', '.join(bens_in_kendra)} in Kendra from Lagna (BPHS Ch. 10 v.2): acts as a major shield cancelling general Arishta.")
    if h["Jupiter"] == 1:
        antidotes.append("Jupiter in Ascendant (BPHS Ch. 10 v.3): classical supreme protective shield.")
    if planets["Jupiter"]["sign_index"] == planets["Moon"]["sign_index"] or h["Moon"] in graha_drishti_houses("Jupiter", h["Jupiter"]):
        antidotes.append("Jupiter conjoins or aspects Moon: protects mental resilience and vitality.")
    l1 = SIGN_LORDS[asc_sign]
    if "Exalted" in planets[l1]["dignity"] or "Own" in planets[l1]["dignity"] or "Great Friend" in planets[l1]["dignity"]:
        antidotes.append(f"Strong Lagna Lord {l1} ({planets[l1]['dignity']}): anchors physical recovery and longevity.")

    verdict = (
        "Protected (No major Balarishta triggered)" if not risks
        else ("Mitigated (Arishta factors present, cushioned by Arishta Bhanga)" if antidotes
              else "Sensitive (Active Arishta factors without Kendra benefic shield — prioritize preventive health)")
    )
    return {"verdict": verdict, "risks": risks, "antidotes": antidotes}


def compute_conjunctions_report(planets: dict) -> list:
    """Detect all planetary conjunctions in Rasi and return candid Phaladeepika Ch. 18 readings."""
    by_sign = {}
    for p in PLANETS_9:
        by_sign.setdefault(planets[p]["sign_index"], []).append(p)

    reports = []
    order_idx = {p: i for i, p in enumerate(PLANETS_9)}
    for s_idx, plist in sorted(by_sign.items()):
        if len(plist) < 2:
            continue
        h_num = planets[plist[0]]["house"]
        pairs = []
        for i in range(len(plist)):
            for j in range(i + 1, len(plist)):
                p1, p2 = plist[i], plist[j]
                key = (p1, p2) if order_idx[p1] < order_idx[p2] else (p2, p1)
                sep = abs(norm180(planets[p1]["longitude"] - planets[p2]["longitude"]))
                title, text = CONJUNCTION_EFFECTS.get(key, (f"{p1}-{p2} Conjunction", f"{p1} and {p2} blend energies in House {h_num}."))
                intensity = "Tight (<5°)" if sep <= 5.0 else ("Moderate (5-15°)" if sep <= 15.0 else "Wide (>15°)")
                pairs.append({
                    "planets": [p1, p2],
                    "title": title,
                    "separation_deg": round(sep, 2),
                    "intensity": intensity,
                    "reading": text,
                })
        reports.append({
            "sign": SIGNS[s_idx],
            "house": h_num,
            "planets": plist,
            "is_stellium": len(plist) >= 3,
            "pairs": pairs,
        })
    return reports




def compute_retrograde_analysis(asc_sign: int, planets: dict, shadbala: dict) -> list:
    """
    Unfiltered classical Jyotish evaluation of every retrograde physical planet (Mars-Saturn),
    incorporating BPHS Ch. 27 (Chesta Kendra & 8 Gati states), BPHS Ch. 43 (Satrukshetra exemption),
    and Phaladeepika / Uttara Kalamrita nuances (retrograde in debilitation, exaltation, or Lagna lordship).
    """
    l1 = SIGN_LORDS[asc_sign]
    out = []
    for p in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
        pd = planets[p]
        if not pd.get("retrograde"):
            continue
        dig = pd["dignity"]
        h_num = pd["house"]
        spd = pd.get("speed", 0.0)
        ms = pd.get("motion_state") or {"state": "Vakra", "label": "Vakra (Retrograde)", "is_stationary": False}
        cb = shadbala[p]["chesta_bala"] if p in shadbala else 0.0

        notes = []
        if "Debilitated" in dig:
            notes.append(
                f"Retrograde while Debilitated ({pd['sign']}, H{h_num}): Uttara Kalamrita & Phaladeepika note intense internalized resistance that can invert weakness into unconventional persistence—yet delays, self-criticism, and hard early lessons remain real until mastered."
            )
        elif "Exalted" in dig:
            notes.append(
                f"Retrograde while Exalted ({pd['sign']}, H{h_num}): classical texts warn that high capability can turn inward, making results delayed, perfectionistic, or self-questioning rather than effortless."
            )
        else:
            notes.append(
                f"Retrograde in {pd['sign']} (H{h_num}, {dig}): drives repeated review, unconventional methods, and delayed-but-durable mastery in {HOUSE_INFO[h_num][0]}."
            )

        if p == l1:
            notes.append(f"As Retrograde Lagna Lord, {p} makes the native strongly self-directed—rarely swayed by external pressure, often revisiting early life paths before settling.")
        if ms.get("is_stationary"):
            notes.append(f"Near-Stationary ({ms['label']}): planetary energy is concentrated and hyper-focused on House {h_num} themes.")
        notes.append(f"Chesta Bala = {cb:.1f}V (BPHS Ch. 27 continuous Chesta Kendra); exempt from Satrukshetra Harana in longevity (BPHS Ch. 43 v.9).")

        out.append({
            "planet": p,
            "house": h_num,
            "sign": pd["sign"],
            "dignity": dig,
            "speed_deg_day": round(spd, 5),
            "motion_state": ms["label"],
            "is_stationary": bool(ms.get("is_stationary")),
            "chesta_bala": round(cb, 2),
            "reading": " ".join(notes),
        })
    return out


def build_candid_astrologer_report(chart_dict: dict, transit_dict: dict = None) -> dict:
    """
    Build the complete, unfiltered, zero-sugarcoating Astrologer Report combining:
      - Badhaka, Mrityu Bhaga, Gandanta, 22nd Drekkana/64th Navamsa, Balarishta/Arishta Bhanga, Conjunctions
      - 6-Pillar Unfiltered Life Audit (Strengths + Hard Truths / Blind Spots + Direct Advice)
      - Complete Classical Sign & Planet Reference Tables from BPHS Ch. 3-4 & Phaladeepika Ch. 1-2, 14
    """
    asc = chart_dict["ascendant"]
    asc_sign = asc["sign_index"]
    planets = chart_dict["planets"]
    panch = chart_dict["panchanga"]
    shadbala = chart_dict["shadbala"]
    ik = chart_dict["ishta_kashta"]
    av = chart_dict["ashtakavarga"]
    yogas = chart_dict["yogas"]
    kd = chart_dict["kuja_dosha"]
    bc = chart_dict["bhava_chalit"]
    run_d = chart_dict["running_dasa"]
    func = chart_dict["interpretations"]["functional_nature"]
    vargas = chart_dict["vargas"]

    badhaka = compute_badhaka_analysis(asc_sign, planets)
    mb_gand = compute_mrityu_bhaga_and_gandanta(asc, planets)
    triggers = compute_khara_and_64th_navamsa(asc["longitude"], planets)
    balarishta = compute_balarishta_and_antidotes(asc_sign, planets, panch)
    conjunctions = compute_conjunctions_report(planets)
    retro_analysis = compute_retrograde_analysis(asc_sign, planets, shadbala)

    # Identify weakest planets, combust/debilitated planets, challenging yogas, low-SAV houses
    weak_planets = [p for p in PLANETS_7 if not shadbala[p]["is_strong"]]
    debil_planets = [p for p in PLANETS_9 if "Debilitated" in planets[p]["dignity"]]
    combust_planets = [p for p in PLANETS_7 if planets[p]["combustion"]["combust"]]
    neg_ishta = [p for p in PLANETS_7 if ik[p]["net"] <= -20.0]
    low_sav = [(h, pts) for h, pts in av["sav_by_house"].items() if pts < 25]
    high_sav = [(h, pts) for h, pts in av["sav_by_house"].items() if pts >= 30]
    challenging_yogas = [y["name"] for y in yogas if y["nature"] == "Challenging"]
    benefic_yogas = [y["name"] for y in yogas if y["nature"] == "Benefic"]

    l1 = SIGN_LORDS[asc_sign]
    l2 = SIGN_LORDS[(asc_sign + 1) % 12]
    l7 = SIGN_LORDS[(asc_sign + 6) % 12]
    l10 = SIGN_LORDS[(asc_sign + 9) % 12]
    l11 = SIGN_LORDS[(asc_sign + 10) % 12]

    # --- 6-PILLAR UNFILTERED LIFE AUDIT ---
    pillars = []

    # 1. Self, Vitality & Health Risks
    h1_sav = av["sav_by_house"][1]
    h6_sav = av["sav_by_house"][6]
    h8_sav = av["sav_by_house"][8]
    health_pros = [
        f"Lagna Lord {l1} sits in H{planets[l1]['house']} ({planets[l1]['sign']}, {planets[l1]['dignity']}) with {shadbala[l1]['strength_ratio']:.2f}x Shadbala.",
        f"Synthesized Longevity indicates {chart_dict['longevity'].get('synthesized', chart_dict['longevity']['three_pairs'])['compartment']} ({chart_dict['longevity'].get('synthesized', chart_dict['longevity']['three_pairs'])['range']}); Three-Pairs={chart_dict['longevity']['three_pairs']['compartment']} (Pindayu {chart_dict['longevity']['pindayurdaya_estimate']['total_years']}y).",
    ]
    health_cons = []
    if weak_planets:
        for wp in weak_planets:
            health_cons.append(f"Weak {wp} ({shadbala[wp]['strength_ratio']:.2f}x Shadbala) signals vulnerability to: {PLANET_CLASSICAL_EXT[wp]['diseases']}.")
    if debil_planets:
        for dp in debil_planets:
            health_cons.append(f"Debilitated {dp} in {planets[dp]['sign']} (H{planets[dp]['house']}) stresses {SIGN_BODY_PARTS[planets[dp]['sign_index']].lower()} and {PLANET_CLASSICAL_EXT[dp]['diseases'].lower()}.")
    if combust_planets:
        health_cons.append(f"Combust {', '.join(combust_planets)} (Kopa Avastha) can drain vitality under chronic overwork.")
    if mb_gand["gandanta"]:
        health_cons.append("Gandanta placements (" + ", ".join(f"{g['body']} {g['degree']}° {g['sign']}" for g in mb_gand["gandanta"]) + ") create raw nervous/karmic stress spikes if ungrounded.")
    if mb_gand["mrityu_bhaga"]:
        health_cons.append("Mrityu Bhaga hits (" + ", ".join(f"{m['body']} {m['degree']}° {m['sign']}" for m in mb_gand["mrityu_bhaga"]) + ") require proactive health checkups during their periods.")
    if not health_cons:
        health_cons.append(f"House 6 (SAV {h6_sav}) and House 8 (SAV {h8_sav}) still require regular sleep, digestion, and stress discipline.")
    pillars.append({
        "pillar": "1. Self, Vitality & Health Vulnerabilities",
        "pros": health_pros,
        "cons": health_cons,
        "advice": f"Watch {triggers['khara_22nd_drekkana']['lord']} (22nd Drekkana lord) & {triggers['navamsa_64th_from_moon']['lord']} (64th Navamsa lord) sub-periods for preventive health care.",
    })

    # 2. Wealth, Savings & Financial Leakage
    h2_sav, h11_sav, h12_sav = av["sav_by_house"][2], av["sav_by_house"][11], av["sav_by_house"][12]
    wealth_pros = [
        f"2nd lord {l2} in H{planets[l2]['house']} ({planets[l2]['dignity']}) & 11th lord {l11} in H{planets[l11]['house']} ({planets[l11]['dignity']}).",
        f"Ashtakavarga wealth houses: H2={h2_sav}, H11={h11_sav} Bindus" + (f"; Dhana/Parivartana Yogas active ({', '.join(list(dict.fromkeys(y['name'] for y in yogas if 'Dhana' in y['name'] or 'Parivartana' in y['name'] or 'Lakshmi' in y['name']))[:4])})." if any('Dhana' in y['name'] or 'Parivartana' in y['name'] or 'Lakshmi' in y['name'] for y in yogas) else "."),
    ]
    wealth_cons = []
    if h12_sav >= h2_sav and h12_sav >= 30:
        wealth_cons.append(f"High 12th-house SAV ({h12_sav} Bindus vs H2={h2_sav}): strong money inflow can leak rapidly through heavy spending, travel, or impulsive outlays unless automated into savings/assets.")
    if planets["Saturn"]["house"] == 2 or "Debilitated" in planets[l11]["dignity"] or "Debilitated" in planets[l2]["dignity"]:
        wealth_cons.append(f"Saturn/Debilitation pressure on H2/H11 slows early cash accumulation and punishes speculative shortcuts or family-money disputes.")
    if "Daridra Yoga" in challenging_yogas:
        wealth_cons.append("Daridra Yoga triggered (1st & 11th lords in Dusthanas): strict budgeting and zero high-leverage debt are mandatory.")
    if not wealth_cons:
        wealth_cons.append(f"Keep expenses below income during 12th/8th lord periods; H2 SAV is {h2_sav} and H12 SAV is {h12_sav}.")
    pillars.append({
        "pillar": "2. Wealth, Savings & Financial Leakage",
        "pros": wealth_pros,
        "cons": wealth_cons,
        "advice": "Build structured, long-horizon assets; avoid informal loans/guarantees and emotionally driven spending.",
    })

    # 3. Career, Authority & Workplace Friction
    h10_sav = av["sav_by_house"][10]
    occ_10 = [p for p in PLANETS_9 if planets[p]["house"] == 10]
    amk = next((x["planet"] for x in chart_dict["chara_karakas"] if x["code"] == "AmK"), "Mercury")
    car_pros = [
        f"10th lord {l10} sits in H{planets[l10]['house']} ({planets[l10]['dignity']}); Amatyakaraka (career planet) is {amk} in H{planets[amk]['house']} ({planets[amk]['dignity']}).",
        f"D-10 (Dasamsa) Lagna is {vargas['D-10']['asc_sign_name']}; 10th lord {l10} sits in {SIGNS[vargas['D-10']['planets'][l10]]} in D-10 and AmK {amk} sits in {SIGNS[vargas['D-10']['planets'][amk]]} in D-10; D-1 10th occupants: {', '.join(occ_10) if occ_10 else 'None'}.",
    ]
    car_cons = []
    if PLANET_DEBILITATION.get(l10, (-1, 0))[0] == vargas["D-10"]["planets"][l10]:
        car_cons.append(f"10th lord {l10} is debilitated in D-10 Dasamsa ({SIGNS[vargas['D-10']['planets'][l10]]}): career authority requires extra persistence and rebuilding after early setbacks.")
    if amk != l10 and PLANET_DEBILITATION.get(amk, (-1, 0))[0] == vargas["D-10"]["planets"][amk]:
        car_cons.append(f"Amatyakaraka {amk} is debilitated in D-10 Dasamsa ({SIGNS[vargas['D-10']['planets'][amk]]}): watch for self-doubt or mismatched roles before finding career stride.")
    if h10_sav < 25:
        car_cons.append(f"10th House SAV is low ({h10_sav} Bindus < 25): career progress will NOT come effortlessly—requires sustained credibility, documentation, and resisting premature job-hopping.")
    for op in occ_10:
        if op in func["malefics"]:
            car_cons.append(f"Functional malefic {op} occupies the 10th House (Ishta/Kashta Net={ik[op]['net']:+.1f}V): brings authority and visibility, but also workplace politics, rival scrutiny, or ego friction with superiors.")
    if badhaka["badhakesh_house"] in (10, 9, 1):
        car_cons.append(f"Badhakesh {badhaka['badhakesh']} sits in H{badhaka['badhakesh_house']}: expect occasional sudden institutional/authority detours—keep backup plans.")
    if bc["planet_houses"].get("Saturn", {}).get("shifted"):
        car_cons.append(f"Saturn shifts in Bhava Chalit (H{bc['planet_houses']['Saturn']['rasi_house']} -> H{bc['planet_houses']['Saturn']['chalit_house']}), modifying work-effort pacing.")
    if not car_cons:
        car_cons.append(f"Monitor Saturn ({shadbala['Saturn']['strength_ratio']:.2f}x Shadbala) for consistent discipline and avoiding burnout.")
    pillars.append({
        "pillar": "3. Career, Authority & Workplace Friction",
        "pros": car_pros,
        "cons": car_cons,
        "advice": "Pair ambition with diplomatic communication; avoid burning bridges with bosses or clients during malefic Antardasas.",
    })

    # 4. Marriage, Loyalty & Relationship Risks
    h7_sav = av["sav_by_house"][7]
    ve_h = planets["Venus"]["house"]
    ve_dig = planets["Venus"]["dignity"]
    dk = next((x["planet"] for x in chart_dict["chara_karakas"] if x["code"] == "DK"), "Venus")
    mar_pros = [
        f"7th House SAV is {h7_sav} Bindus; 7th lord {l7} sits in H{planets[l7]['house']} ({planets[l7]['dignity']}).",
        f"Venus ({ve_dig}, H{ve_h}; D-9 {SIGNS[vargas['D-9']['planets']['Venus']]}) & 7th lord {l7} (D-9 {SIGNS[vargas['D-9']['planets'][l7]]}) & Darakaraka {dk} (H{planets[dk]['house']}) + UL in {chart_dict['arudha_padas']['UL']['sign']}.",
        f"Kuja Dosha status: {kd['verdict']}.",
    ]
    mar_cons = []
    if PLANET_DEBILITATION.get("Venus", (-1, 0))[0] == vargas["D-9"]["planets"]["Venus"]:
        mar_cons.append("Venus is debilitated in D-9 Navamsa (Virgo): inner relationship fulfillment needs conscious emotional warmth rather than perfectionistic criticism.")
    if PLANET_DEBILITATION.get(l7, (-1, 0))[0] == vargas["D-9"]["planets"][l7]:
        mar_cons.append(f"7th lord {l7} is debilitated in D-9 Navamsa ({SIGNS[vargas['D-9']['planets'][l7]]}): long-term marital harmony requires patience, maturity, and avoiding power struggles.")
    if badhaka["badhaka_house"] == 7:
        mar_cons.append(f"House 7 is ALSO the Badhaka Sthana for {SIGNS[asc_sign]} Lagna (Badhakesh = {l7}): partnerships and marriage can trigger unexpected tests, misunderstandings, or over-analysis unless communication stays radically honest.")
    if ve_h in (6, 8, 12):
        mar_cons.append(f"Venus placed in Dusthana House {ve_h} (even if {ve_dig}; Kashta={ik['Venus']['kashta']:.1f}V): classical texts warn of intense private emotional needs, hidden resentments, or in-law/shared-finance friction if boundaries aren't set early.")
    if "Active" in kd["verdict"]:
        mar_cons.append("Active Kuja Dosha: temper and control battles in close partnerships need conscious maturity and chart matching.")
    if planets["Saturn"]["house"] in (1, 2, 7, 8) or planets["Rahu"]["house"] in (1, 5, 7, 8):
        mar_cons.append("Saturn/Rahu influence on relationship/family axes can cause delays, unconventional attractions, or testing commitment expectations.")
    if not mar_cons:
        mar_cons.append("Maintain transparent emotional expectations—avoid letting career or extended family overshadow partner harmony.")
    pillars.append({
        "pillar": "4. Marriage, Partnerships & Relationship Realities",
        "pros": mar_pros,
        "cons": mar_cons,
        "advice": "Use full 36-point Ashtakoota + D-9 Navamsa synastry before marriage commitments; prioritize transparency over pride.",
    })

    # 5. Mind, Stress & Emotional Blind Spots
    mo_h, mo_dig = planets["Moon"]["house"], planets["Moon"]["dignity"]
    h4_sav = av["sav_by_house"][4]
    mind_pros = [
        f"Moon in H{mo_h} ({planets['Moon']['sign']}, {mo_dig}, {shadbala['Moon']['strength_ratio']:.2f}x Shadbala, Ishta/Kashta Net={ik['Moon']['net']:+.1f}V).",
        f"4th House (inner peace) SAV = {h4_sav} Bindus; Mercury in H{planets['Mercury']['house']} ({planets['Mercury']['dignity']}).",
    ]
    mind_cons = []
    if planets["Moon"]["sign_index"] == planets["Saturn"]["sign_index"]:
        mind_cons.append("Moon–Saturn conjunction (Punarphoo / Vish Yoga): prone to over-responsibility, quiet emotional heaviness, self-criticism, and dwelling on worst-case scenarios.")
    if planets["Moon"]["sign_index"] in (planets["Rahu"]["sign_index"], planets["Ketu"]["sign_index"]):
        mind_cons.append("Moon with Rahu/Ketu (Grahan Yoga): heightened anxiety, restless mental loops, or sudden emotional detachment.")
    if any(g["body"] == "Moon" for g in mb_gand["gandanta"]):
        mind_cons.append("Moon in Gandanta: deep emotional intensity—when stressed, instincts can swing sharply from impulsive action to withdrawal.")
    if "Kemadruma Yoga" in challenging_yogas or "Sakata Yoga" in challenging_yogas:
        mind_cons.append("Challenging Lunar Yoga active (" + ", ".join(y for y in challenging_yogas if y in ("Kemadruma Yoga", "Sakata Yoga")) + "): emotional cycles and confidence can swing unless anchored by routine.")
    if not mind_cons:
        mind_cons.append("Protect sleep and mental downtime—avoid carrying family or workplace burdens silently.")
    pillars.append({
        "pillar": "5. Mind, Stress & Emotional Blind Spots",
        "pros": mind_pros,
        "cons": mind_cons,
        "advice": "Daily physical grounding, honest emotional expression, and avoiding late-night overthinking protect mental clarity.",
    })

    # 6. Right-Now Reality Check (Running Dasa + Transits + Sade Sati)
    md = run_d.get("mahadasa", "")
    ad = run_d.get("antardasa", "")
    now_pros, now_cons = [], []
    if md in planets:
        md_role = "Yogakaraka" if md in func["yogakaraka"] else ("Functional Benefic" if md in func["benefics"] else ("Functional Malefic" if md in func["malefics"] else "Neutral"))
        now_pros.append(f"Running {md} Mahadasa ({run_d['mahadasa_period']}) / {ad} Antardasa ({run_d['antardasa_period']}): {md} sits in H{planets[md]['house']} with {shadbala[md]['strength_ratio']:.2f}x Shadbala.")
        if md in func["malefics"]:
            now_cons.append(f"{md} is a {md_role} for {SIGNS[asc_sign]} Lagna" + (f" (Ishta/Kashta Net={ik[md]['net']:+.1f}V)" if md in ik else "") + ": results come through hard effort, competition, or testing superiors—not effortless luck.")
        if md in debil_planets or md in weak_planets:
            now_cons.append(f"Active Mahadasa lord {md} is weakened/debilitated: avoid over-leveraging or taking uncalculated risks.")
    if transit_dict:
        ss_st = transit_dict["sade_sati_status"]
        if "Sade Sati" in ss_st or "Dhaiya" in ss_st:
            now_cons.append(f"Currently in {ss_st}: Saturn demands patience, realism, health discipline, and cutting waste—shortcuts will backfire.")
        else:
            now_pros.append(f"Saturn transit ({ss_st}) is currently clear of Sade Sati/Dhaiya pressure.")
        fav_tr = [r["planet"] for r in transit_dict["planets"] if r["verdict"] == "Favorable"]
        chal_tr = [r["planet"] for r in transit_dict["planets"] if r["verdict"] == "Challenging"]
        if fav_tr:
            now_pros.append(f"Currently favorable transits (no Vedha): {', '.join(fav_tr)}.")
        if chal_tr:
            now_cons.append(f"Currently challenging transits: {', '.join(chal_tr)} — stay patient in those arenas.")
    if not now_cons:
        now_cons.append("Even in favorable Dasas, watch sub-period transitions and Malefic Antardasas closely.")
    pillars.append({
        "pillar": "6. Right-Now Reality Check (Active Dasa & Sky)",
        "pros": now_pros or ["Check Vimshottari & Transit tabs for your active window."],
        "cons": now_cons,
        "advice": "Lean into high-SAV houses and strong planets while respecting Saturn/Badhaka reality checks—never ignore warning signs.",
    })

    # Complete Classical Reference Tables (BPHS Ch. 3-4 & Phaladeepika Ch. 1-2, 14)
    sign_encyclopedia = [
        {
            "num": i + 1, "name": SIGNS[i], "sanskrit": SIGN_SANSKRIT[i], "lord": SIGN_LORDS[i],
            "element": SIGN_ELEMENTS[i], "modality": SIGN_MODALITIES[i], "guna": SIGN_GUNAS[i],
            "direction": SIGN_DIRECTIONS[i], "rising": SIGN_RISING[i], "body_part": SIGN_BODY_PARTS[i],
            "varna": SIGN_VARNA[i], "dosha": SIGN_DOSHA[i], "badhaka": SIGNS[BADHAKA_SIGNS[i]],
        } for i in range(12)
    ]
    planet_encyclopedia = [
        {
            "planet": p, **PLANET_INFO[p], **PLANET_CLASSICAL_EXT[p],
            "exalt": SIGNS[PLANET_EXALTATION[p][0]], "debil": SIGNS[PLANET_DEBILITATION[p][0]],
            "own": ", ".join(SIGNS[s] for s in PLANET_OWN_SIGNS[p]),
        } for p in PLANETS_9
    ]

    return {
        "headline": f"Unfiltered Classical Astrologer Audit — {chart_dict['meta']['name']}",
        "honesty_pledge": "Direct, transparent Jyotish reading from BPHS, Phaladeepika, Brihat Jataka, PVR Narasimha Rao & B.V. Raman — presenting both genuine strengths and challenging vulnerabilities without sugarcoating.",
        "badhaka": badhaka,
        "mrityu_bhaga": mb_gand["mrityu_bhaga"],
        "gandanta": mb_gand["gandanta"],
        "crisis_triggers": triggers,
        "balarishta": balarishta,
        "conjunctions": conjunctions,
        "retrograde_analysis": retro_analysis,
        "retrograde_nodes": [
            {
                "planet": n,
                "house": planets[n]["house"],
                "sign": planets[n]["sign"],
                "speed_deg_day": round(planets[n].get("speed", -0.05295), 5),
                "motion_state": (planets[n].get("motion_state") or {}).get("label", "Vakra (Retrograde Node)"),
                "retrograde": bool(planets[n].get("retrograde", True)),
            }
            for n in ("Rahu", "Ketu")
        ],
        "life_pillars": pillars,
        "quick_risk_flags": {
            "weak_shadbala": weak_planets,
            "debilitated": debil_planets,
            "combust": combust_planets,
            "retrograde": [r["planet"] for r in retro_analysis],
            "retrograde_nodes": [n for n in ("Rahu", "Ketu") if planets[n].get("retrograde")],
            "negative_ishta_net": neg_ishta,
            "low_sav_houses": [f"H{h} ({pts})" for h, pts in low_sav],
            "high_sav_houses": [f"H{h} ({pts})" for h, pts in high_sav],
            "challenging_yogas": challenging_yogas,
            "benefic_yogas_count": len(benefic_yogas),
        },
        "sign_encyclopedia": sign_encyclopedia,
        "planet_encyclopedia": planet_encyclopedia,
    }
