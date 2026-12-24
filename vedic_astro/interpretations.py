"""
Classical Vedic Horoscope Judgment & Interpretation Engine.
Synthesizes principles from BPHS (Ch. 11-24), Phaladeepika (Ch. 8 & 15),
Brihat Jataka (Ch. 17-20), and How to Judge a Horoscope Vols. 1 & 2 (B.V. Raman).
"""

from .constants import (
    SIGNS, SIGN_LORDS, HOUSE_INFO, get_functional_nature, PLANETS_9, PLANET_INFO,
)
from .strengths import planet_dignity, graha_drishti_houses

ASCENDANT_PROFILES = {
    0:  "Aries (Mesha): Energetic, pioneering, independent, and bold. Ruled by Mars; thrives on initiative, leadership, and decisive action.",
    1:  "Taurus (Vrishabha): Steadfast, practical, artistic, and value-oriented. Ruled by Venus; seeks stability, beauty, and lasting material foundations.",
    2:  "Gemini (Mithuna): Adaptable, intellectual, witty, and communicative. Ruled by Mercury; excels in writing, commerce, learning, and networking.",
    3:  "Cancer (Karkataka): Intuitive, nurturing, protective, and emotionally deep. Ruled by Moon; strongly tied to home, family, and public empathy.",
    4:  "Leo (Simha): Dignified, ambitious, generous, and authoritative. Ruled by Sun; naturally drawn to leadership, recognition, and creative expression.",
    5:  "Virgo (Kanya): Analytical, meticulous, practical, and service-minded. Ruled by Mercury; excels in precision work, finance, health, and scholarship.",
    6:  "Libra (Tula): Diplomatic, balanced, aesthetic, and partnership-oriented. Ruled by Venus; thrives in law, negotiation, arts, and public dealings.",
    7:  "Scorpio (Vrischika): Intense, resourceful, perceptive, and resilient. Ruled by Mars; drawn to research, transformation, strategy, and hidden knowledge.",
    8:  "Sagittarius (Dhanus): Philosophical, optimistic, principled, and freedom-loving. Ruled by Jupiter; excels in wisdom, teaching, law, and broad vision.",
    9:  "Capricorn (Makara): Disciplined, patient, ambitious, and pragmatic. Ruled by Saturn; achieves lasting success through steady perseverance and duty.",
    10: "Aquarius (Kumbha): Humanitarian, original, analytical, and progressive. Ruled by Saturn; oriented toward systems, collective welfare, and innovation.",
    11: "Pisces (Meena): Compassionate, imaginative, spiritual, and wise. Ruled by Jupiter; blends intuition with philosophical depth and empathy.",
}

# House Lord placement themes (target house 1..12)
LORD_PLACEMENT_THEMES = {
    1:  "brings this house's affairs directly into personal identity, vitality, and self-effort",
    2:  "connects this area with family lineage, speech, and financial accumulation",
    3:  "expresses through personal courage, communication, siblings, and self-initiative",
    4:  "anchors this area in home life, emotional peace, education, and property",
    5:  "channels through intelligence, creativity, children, and past-life merit (Poorva Punya)",
    6:  "requires overcoming competition, obstacles, or daily service to realize results",
    7:  "manifests through spouse, partnerships, public interaction, and business dealings",
    8:  "undergoes deep transformation, sudden turns, occult depth, or shared resources",
    9:  "is blessed by fortune (Bhagya), dharma, higher learning, and mentorship",
    10: "elevates this theme into career, public reputation, and karmic achievement",
    11: "yields strong material gains, fulfillment of desires, and supportive networks",
    12: "involves expenses, foreign connections, letting go, or spiritual liberation",
}


def generate_interpretations(
    asc_sign: int,
    planets: dict,
    ashtakavarga: dict,
    shadbala: dict,
    yogas: list,
    running_dasa: dict,
    bhava_chalit: dict = None,
) -> dict:
    """Build structured Ascendant, 12-House, and Running Dasa interpretations."""
    p_houses = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    moon_sun_diff = (planets["Moon"]["longitude"] - planets["Sun"]["longitude"]) % 360.0
    func = get_functional_nature(asc_sign, moon_is_waxing=(moon_sun_diff < 180.0))

    # 1. House-by-House Judgment (B.V. Raman's 3-pillar rule: House, Lord, Karaka + SAV)
    house_judgments = []
    for h in range(1, 13):
        h_sign = (asc_sign + h - 1) % 12
        lord = SIGN_LORDS[h_sign]
        lord_house = p_houses[lord]
        lord_dig = planet_dignity(lord, planets)
        occupants = [p for p in PLANETS_9 if p_houses[p] == h]
        aspecting = [p for p in PLANETS_9 if h in graha_drishti_houses(p, p_houses[p])]
        sav_pts = ashtakavarga["sav_by_house"][h]

        if sav_pts >= 30:
            sav_label = "Strong (>=30 Bindus)"
        elif sav_pts >= 25:
            sav_label = "Average (25-29 Bindus)"
        else:
            sav_label = "Sensitive (<25 Bindus)"

        bname, significations = HOUSE_INFO[h]
        lord_ret = planets[lord].get("retrograde", False) and lord not in ("Rahu", "Ketu")
        ret_note = ", Retrograde/Vakra — intense, revisiting/internalized delivery" if lord_ret else ""
        summary_parts = [
            f"Sign {SIGNS[h_sign]} ruled by {lord} (placed in House {lord_house}, {lord_dig}{ret_note}), which {LORD_PLACEMENT_THEMES[lord_house]}."
        ]
        if occupants:
            summary_parts.append(f"Occupied by {', '.join(occupants)}.")
        if bhava_chalit and "planet_houses" in bhava_chalit:
            ph_c = bhava_chalit["planet_houses"]
            chalit_notes = []
            if ph_c.get(lord, {}).get("shifted"):
                chalit_notes.append(f"Lord {lord} shifts H{ph_c[lord]['rasi_house']}->H{ph_c[lord]['chalit_house']} in Chalit")
            for op in occupants:
                if ph_c.get(op, {}).get("shifted"):
                    chalit_notes.append(f"{op} shifts H{ph_c[op]['rasi_house']}->H{ph_c[op]['chalit_house']} in Chalit")
            if chalit_notes:
                summary_parts.append(f"Bhava Chalit nuance: {'; '.join(chalit_notes)}.")
        if aspecting:
            summary_parts.append(f"Aspected by {', '.join(aspecting)}.")
        summary_parts.append(f"Ashtakavarga strength: {sav_pts} points ({sav_label}).")

        house_judgments.append({
            "house": h,
            "bhava_name": bname,
            "significations": significations,
            "sign": SIGNS[h_sign],
            "lord": lord,
            "lord_house": lord_house,
            "lord_dignity": lord_dig,
            "occupants": occupants,
            "aspecting_planets": aspecting,
            "sav_bindus": sav_pts,
            "sav_assessment": sav_label,
            "summary": " ".join(summary_parts),
        })

    # 2. Running Dasa Reading
    md_lord = running_dasa.get("mahadasa", "")
    ad_lord = running_dasa.get("antardasa", "")
    span_txt = running_dasa.get("mahadasa_period", "")
    dasa_reading = (
        f"Reference date ({running_dasa.get('date', 'today')}) falls outside the 120-year Vimshottari "
        f"Dasa cycle ({span_txt}). Inspect the Mahadasa schedule below for historical or future periods."
    )
    if md_lord in planets and ad_lord in planets:
        md_h = p_houses[md_lord]
        ad_h = p_houses[ad_lord]
        ad_from_md = ((planets[ad_lord]["sign_index"] - planets[md_lord]["sign_index"]) % 12) + 1
        md_dig = planet_dignity(md_lord, planets)
        ad_dig = planet_dignity(ad_lord, planets)

        rel_note = (
            "harmonious (Kendra/Trikona/Upachaya from Mahadasa lord)"
            if ad_from_md in (1, 3, 4, 5, 7, 9, 10, 11)
            else "challenging (6/8/12 or 2nd from Mahadasa lord — requires patience and adaptability)"
        )
        md_role = (
            "Yogakaraka" if md_lord in func["yogakaraka"]
            else ("Functional Benefic" if md_lord in func["benefics"]
                  else ("Functional Malefic" if md_lord in func["malefics"] else "Neutral"))
        )
        dasa_reading = (
            f"Currently running {md_lord} Mahadasa ({running_dasa['mahadasa_period']}) / "
            f"{ad_lord} Antardasa ({running_dasa['antardasa_period']}). "
            f"{md_lord} is a {md_role} for {SIGNS[asc_sign]} Lagna, placed in House {md_h} ({md_dig}), "
            f"activating {HOUSE_INFO[md_h][0]} ({HOUSE_INFO[md_h][1].lower()}). "
            f"Antardasa lord {ad_lord} sits in House {ad_h} ({ad_dig}) and is House {ad_from_md} from {md_lord}, "
            f"making the sub-period relationship {rel_note}."
        )

    # 3. Chart Highlights
    strongest_planet = max(shadbala.items(), key=lambda kv: kv[1]["strength_ratio"])[0]
    weakest_planet = min(shadbala.items(), key=lambda kv: kv[1]["strength_ratio"])[0]
    benefic_yogas = [y["name"] for y in yogas if y["nature"] == "Benefic"]

    return {
        "ascendant_profile": ASCENDANT_PROFILES[asc_sign],
        "functional_nature": func,
        "strongest_planet": strongest_planet,
        "weakest_planet": weakest_planet,
        "key_yogas_count": len(benefic_yogas),
        "dasa_reading": dasa_reading,
        "house_judgments": house_judgments,
    }
