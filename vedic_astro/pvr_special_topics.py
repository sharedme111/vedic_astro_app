"""
P.V.R. Narasimha Rao — Vedic Astrology: An Integrated Approach (Chapters 31, 34, 35, 36) Module.

Implements verbatim, unambiguous reference structures and evaluations from:
  - Ch. 31.4 (Sudarsana Chakra Dasa placement evaluation from progressed annual sign)
  - Ch. 34.2–34.3 (Upapada & Rajyapada weekday fasting prescriptions & Purushartha finger mapping)
  - Ch. 35.2 (Mundane Astrology house & divisional-chart significations)
  - Ch. 36.3 Table 79 (8 Ceremony Muhurta Guidelines: Tithis, Weekdays, Lagnas, Nakshatras & Empty-House rules)
"""

from .constants import SIGNS, SIGN_LORDS, PLANETS_9, WEEKDAY_LORDS

_LORD_TO_WEEKDAY = {
    "Sun": "Sunday", "Moon": "Monday", "Mars": "Tuesday", "Mercury": "Wednesday",
    "Jupiter": "Thursday", "Venus": "Friday", "Saturn": "Saturday",
    "Rahu": "Saturday", "Ketu": "Tuesday",
}


def evaluate_sudarsana_dasa_pvr31(dasa_sign: int, chart_planets: dict) -> dict:
    """
    Evaluate a Sudarsana Chakra Dasa (annual/monthly/60h) sign against planetary placements
    verbatim per PVR Ch. 31.4 (p. 412):
      - Benefics in Kendras (1,4,7,10), Trikonas (5,9), and 8th (or anything except 6 & 12) are favorable.
      - Malefics in 3rd, 6th, and 11th are favorable; elsewhere they strain the occupied house (esp. Rahu).
    """
    nat_bens = {"Jupiter", "Venus", "Mercury", "Moon"}
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    good, bad = [], []
    for p in PLANETS_9:
        if p not in chart_planets:
            continue
        h = ((chart_planets[p]["sign_index"] - dasa_sign) % 12) + 1
        if p in nat_bens:
            if h not in (6, 12):
                good.append(f"{p} (benefic in H{h})")
            else:
                bad.append(f"{p} (benefic in Dusthana H{h})")
        else:
            if h in (3, 6, 11):
                good.append(f"{p} (malefic in Upachaya H{h})")
            else:
                note = " — Rahu heavily afflicts occupied house" if p == "Rahu" else ""
                bad.append(f"{p} (malefic in H{h}{note})")
    score = len(good) - len(bad)
    verdict = "Favorable Period" if score >= 2 else ("Challenging Period" if score <= -2 else "Mixed / Balanced Period")
    return {
        "dasa_sign": SIGNS[dasa_sign],
        "favorable_placements": good,
        "challenging_placements": bad,
        "net_score": score,
        "verdict": verdict,
        "source": "PVR Ch. 31.4",
    }


def compute_fasting_and_finger_remedies_pvr34(arudha_padas: dict) -> dict:
    """
    Upapada & Rajyapada Weekday Fasting + Purushartha Finger Mapping (PVR Ch. 34.2–34.3, pp. 452-453):
      - Fasting on weekday of Upapada (UL) lord mitigates marital troubles.
      - Fasting on weekday of Rajyapada (A10) lord mitigates career troubles.
      - Purushartha fingers: Ring (Dharma), Middle (Artha/Career), Little (Kama/Marriage), Index (Moksha — usually ringless).
    """
    ul_lord = arudha_padas["UL"]["lord"]
    a10_lord = arudha_padas["A10"]["lord"]
    return {
        "marriage_fasting_day": {
            "upapada_sign": arudha_padas["UL"]["sign"],
            "upapada_lord": ul_lord,
            "recommended_weekday": _LORD_TO_WEEKDAY.get(ul_lord, "Friday"),
            "note": "Fasting on the weekday ruled by Upapada (UL) lord mitigates marital troubles (PVR Ch. 34.3).",
        },
        "career_fasting_day": {
            "rajyapada_sign": arudha_padas["A10"]["sign"],
            "rajyapada_lord": a10_lord,
            "recommended_weekday": _LORD_TO_WEEKDAY.get(a10_lord, "Thursday"),
            "note": "Fasting on the weekday ruled by Rajyapada (A10) lord mitigates career troubles (PVR Ch. 34.3).",
        },
        "purushartha_finger_mapping": {
            "Ring Finger":   "Dharma (righteousness, purpose)",
            "Middle Finger": "Artha (career, wealth)",
            "Little Finger": "Kama (marriage, desires)",
            "Index Finger":  "Moksha (liberation — traditionally left ringless)",
        },
        "source": "PVR Ch. 34.2-34.3",
    }


MUNDANE_HOUSE_SIGNIFICATIONS_PVR35 = {
    1:  "General state of affairs in the nation, public health, cabinet",
    2:  "State revenue, wealth, imports, commerce, allies, aristocracy",
    3:  "Telecommunications, transportation, journalism, media",
    4:  "Educational institutions, students, real estate, public well-being, trade, agriculture",
    5:  "Children, births, crime, parks, mentality of leaders",
    6:  "State loans, debt, diseases, armed forces, territorial attacks",
    7:  "Health of women, infant mortality, war, international relations",
    8:  "Death rate, state treasury, unexpected troubles, instability",
    9:  "Temples, righteousness, judiciary, fortune",
    10: "Ruler, politics, parliament, foreign trade, exports, revolution/instability",
    11: "Gains from other nations, trade gains, friendships",
    12: "Secret enemies, plots, secret crime, hospitals, wars, losses",
}


MUHURTA_TASK_GUIDELINES_PVR36 = {
    "House Construction": {
        "tithis": [2, 3, 5, 7, 10, 11, 13, 15], "weekdays": ["Monday", "Wednesday", "Thursday", "Friday"],
        "lagnas": ["Taurus", "Gemini", "Virgo", "Sagittarius", "Aquarius", "Pisces", "Leo", "Scorpio"],
        "note": "8th house should be empty (PVR Table 79).",
    },
    "Griha Pravesh (Entering New House)": {
        "tithis": [2, 3, 5, 7, 10, 11, 13, 15], "weekdays": ["Monday", "Wednesday", "Thursday", "Friday"],
        "lagnas": ["Taurus", "Gemini", "Leo", "Virgo", "Scorpio", "Sagittarius", "Aquarius", "Pisces"],
        "note": "8th house empty and 4th house strong (PVR Table 79).",
    },
    "Naming a Child (Namakarana)": {
        "tithis": [2, 3, 5, 7, 10, 11, 13], "weekdays": ["Sunday", "Monday", "Wednesday", "Thursday", "Saturday"],
        "lagnas": ["Taurus", "Gemini", "Cancer", "Virgo", "Libra", "Sagittarius", "Pisces"],
        "note": "Benefic-owned Lagna; 8th house empty (PVR Table 79).",
    },
    "First Rice Eating (Annaprashana)": {
        "tithis": [2, 3, 5, 7, 10, 13, 15], "weekdays": ["Sunday", "Monday", "Wednesday", "Thursday", "Friday"],
        "lagnas": ["Taurus", "Gemini", "Cancer", "Virgo", "Libra", "Sagittarius", "Pisces"],
        "note": "10th house empty; even month for boys, odd month for girls (PVR Table 79).",
    },
    "Teaching Alphabet (Vidyarambha)": {
        "tithis": [2, 3, 5, 7, 10, 11, 12], "weekdays": ["Monday", "Wednesday", "Thursday", "Friday"],
        "lagnas": ["Gemini", "Virgo", "Sagittarius", "Pisces"],
        "note": "8th house empty; Uttarayana preferred (PVR Table 79).",
    },
    "Sacred Thread (Upanayana)": {
        "tithis": [2, 3, 5, 10, 6, 12], "weekdays": ["Monday", "Wednesday", "Thursday", "Friday"],
        "lagnas": ["Taurus", "Gemini", "Cancer", "Virgo", "Libra", "Sagittarius", "Pisces"],
        "note": "Benefic-owned Lagna; 8th house empty (PVR Table 79).",
    },
    "Wedding (Vivaha)": {
        "tithis": [2, 3, 5, 7, 10, 11, 12, 13, 15], "weekdays": ["Monday", "Wednesday", "Thursday", "Friday"],
        "lagnas": ["Taurus", "Gemini", "Cancer", "Virgo", "Libra", "Sagittarius", "Pisces"],
        "note": "7th house should be clean / unafflicted (PVR Table 79).",
    },
    "Installing New Deity Idol": {
        "tithis": [2, 3, 5, 7, 8, 10, 11, 12, 13], "weekdays": ["Sunday", "Monday", "Wednesday", "Thursday", "Friday"],
        "lagnas": ["Taurus", "Gemini", "Leo", "Virgo", "Scorpio", "Sagittarius", "Aquarius", "Pisces"],
        "note": "Uttarayana for gentle deities, Dakshinayana for fierce deities (PVR Table 79).",
    },
}
