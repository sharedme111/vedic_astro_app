"""
Core constants, tables, and classical definitions for Vedic Astrology (Jyotish).
Based on Brihat Parasara Hora Sastra (BPHS), Phaladeepika, Brihat Jataka,
How to Judge a Horoscope (B.V. Raman), and Vedic Astrology: An Integrated Approach (P.V.R. Narasimha Rao).
"""

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]

SIGN_SANSKRIT = [
    "Mesha", "Vrishabha", "Mithuna", "Karkataka", "Simha", "Kanya",
    "Tula", "Vrischika", "Dhanus", "Makara", "Kumbha", "Meena"
]

SIGN_SHORT = ["Ar", "Ta", "Ge", "Cn", "Le", "Vi", "Li", "Sc", "Sg", "Cp", "Aq", "Pi"]

SIGN_LORDS = [
    "Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
    "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"
]

# Dual lordships used in Jaimini / Parasari Rasi Dasas and Arudha Padas
SIGN_CO_LORDS = {
    7: ("Mars", "Ketu"),     # Scorpio
    10: ("Saturn", "Rahu"),  # Aquarius
}

SIGN_ELEMENTS = [
    "Fire", "Earth", "Air", "Water",
    "Fire", "Earth", "Air", "Water",
    "Fire", "Earth", "Air", "Water"
]

SIGN_MODALITIES = [
    "Movable", "Fixed", "Dual",
    "Movable", "Fixed", "Dual",
    "Movable", "Fixed", "Dual",
    "Movable", "Fixed", "Dual"
]

SIGN_GUNAS = [
    "Rajas", "Rajas", "Tamas", "Sattwa",
    "Sattwa", "Tamas", "Rajas", "Rajas",
    "Sattwa", "Tamas", "Tamas", "Sattwa"
]

SIGN_DIRECTIONS = [
    "East", "South", "West", "North",
    "East", "South", "West", "North",
    "East", "South", "West", "North"
]

# Rising nature (BPHS / Brihat Jataka)
SIGN_RISING = [
    "Prishtodaya", "Prishtodaya", "Seershodaya", "Prishtodaya",
    "Seershodaya", "Seershodaya", "Seershodaya", "Seershodaya",
    "Prishtodaya", "Prishtodaya", "Seershodaya", "Ubhayodaya"
]

SIGN_BODY_PARTS = [
    "Head", "Face", "Arms/Shoulders", "Heart/Chest",
    "Stomach", "Hip/Waist", "Below Navel/Groins", "Private Parts",
    "Thighs", "Knees", "Ankles/Calves", "Feet"
]

SIGN_VARNA = [
    "Kshatriya", "Vaisya", "Sudra", "Brahmana",
    "Kshatriya", "Vaisya", "Sudra", "Brahmana",
    "Kshatriya", "Vaisya", "Sudra", "Brahmana"
]

SIGN_DOSHA = [
    "Pitta", "Vaata", "Mixed", "Kapha",
    "Pitta", "Vaata", "Mixed", "Kapha",
    "Pitta", "Vaata", "Mixed", "Kapha"
]

# Odd-footed (Vishamapada) vs Even-footed (Samapada)
ODD_FOOTED_SIGNS = {0, 1, 2, 6, 7, 8}  # Ar, Ta, Ge, Li, Sc, Sg

# Badhaka Sthana (0-indexed sign -> 0-indexed Badhaka sign)
BADHAKA_SIGNS = {
    0: 10, 1: 9, 2: 8, 3: 1,
    4: 0, 5: 11, 6: 4, 7: 3,
    8: 2, 9: 7, 10: 6, 11: 5
}

PLANETS_7 = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
PLANETS_9 = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
PLANET_SHORT = {
    "Ascendant": "Asc", "Sun": "Su", "Moon": "Mo", "Mars": "Ma",
    "Mercury": "Me", "Jupiter": "Ju", "Venus": "Ve", "Saturn": "Sa",
    "Rahu": "Ra", "Ketu": "Ke",
    "Bhava Lagna": "BL", "Hora Lagna": "HL", "Ghati Lagna": "GL",
    "Sree Lagna": "SL", "Arudha Lagna": "AL", "Upapada Lagna": "UL"
}

PLANET_OWN_SIGNS = {
    "Sun": [4],
    "Moon": [3],
    "Mars": [0, 7],
    "Mercury": [2, 5],
    "Jupiter": [8, 11],
    "Venus": [1, 6],
    "Saturn": [9, 10],
    "Rahu": [10],
    "Ketu": [7],
}

# (sign_index, deep_exaltation_degree)
PLANET_EXALTATION = {
    "Sun": (0, 10.0),      # Aries 10 deg
    "Moon": (1, 3.0),      # Taurus 3 deg
    "Mars": (9, 28.0),     # Capricorn 28 deg
    "Mercury": (5, 15.0),  # Virgo 15 deg
    "Jupiter": (3, 5.0),   # Cancer 5 deg
    "Venus": (11, 27.0),   # Pisces 27 deg
    "Saturn": (6, 20.0),   # Libra 20 deg
    "Rahu": (1, 20.0),     # Taurus (BPHS Ch. 47 v.35)
    "Ketu": (7, 20.0),     # Scorpio (BPHS Ch. 47 v.35)
}

# (sign_index, deep_debilitation_degree)
PLANET_DEBILITATION = {
    p: ((s + 6) % 12, deg) for p, (s, deg) in PLANET_EXALTATION.items()
}

# Moolatrikona: (sign_index, start_deg, end_deg) - BPHS Ch. 3 v.51-54
PLANET_MOOLATRIKONA = {
    "Sun": (4, 0.0, 20.0),
    "Moon": (1, 3.0, 30.0),
    "Mars": (0, 0.0, 12.0),
    "Mercury": (5, 15.0, 20.0),
    "Jupiter": (8, 0.0, 10.0),
    "Venus": (6, 0.0, 15.0),
    "Saturn": (10, 0.0, 20.0),
    "Rahu": (2, 0.0, 30.0),
    "Ketu": (8, 0.0, 30.0),
}

# Natural (Naisargika) Relationships (BPHS Ch. 3 v.55)
NATURAL_FRIENDS = {
    "Sun": {"Moon", "Mars", "Jupiter"},
    "Moon": {"Sun", "Mercury"},
    "Mars": {"Sun", "Moon", "Jupiter"},
    "Mercury": {"Sun", "Venus"},
    "Jupiter": {"Sun", "Moon", "Mars"},
    "Venus": {"Mercury", "Saturn"},
    "Saturn": {"Mercury", "Venus"},
    "Rahu": {"Jupiter", "Venus", "Saturn"},
    "Ketu": {"Mars", "Venus", "Saturn"},
}

NATURAL_ENEMIES = {
    "Sun": {"Venus", "Saturn"},
    "Moon": set(),
    "Mars": {"Mercury"},
    "Mercury": {"Moon"},
    "Jupiter": {"Mercury", "Venus"},
    "Venus": {"Sun", "Moon"},
    "Saturn": {"Sun", "Moon", "Mars"},
    "Rahu": {"Sun", "Moon", "Mars"},
    "Ketu": {"Sun", "Moon"},
}

# Combustion orbs in degrees (direct, retrograde) - BPHS Ch. 7 notes / Surya Siddhanta
COMBUSTION_ORBS = {
    "Moon": (12.0, 12.0),
    "Mars": (17.0, 17.0),
    "Mercury": (14.0, 12.0),
    "Jupiter": (11.0, 11.0),
    "Venus": (10.0, 8.0),
    "Saturn": (15.0, 15.0),
}

# Naisargika Bala (natural strength in Virupas / Shashtiamsas)
NAISARGIKA_BALA = {
    "Sun": 60.00,
    "Moon": 51.43,
    "Venus": 42.86,
    "Jupiter": 34.29,
    "Mercury": 25.71,
    "Mars": 17.14,
    "Saturn": 8.57,
}

# Digbala peak houses (1-indexed house from Lagna)
DIGBALA_HOUSES = {
    "Mercury": 1, "Jupiter": 1,
    "Moon": 4, "Venus": 4,
    "Saturn": 7,
    "Sun": 10, "Mars": 10,
}

# Planetary details (BPHS Ch. 3 & Phaladeepika Ch. 2)
PLANET_INFO = {
    "Sun": {
        "nature": "Malefic", "sex": "Male", "guna": "Sattwa", "element": "Fire",
        "varna": "Kshatriya", "gem": "Ruby", "deity": "Agni / Shiva",
        "avatar": "Rama", "complexion": "Blood-red", "abode": "Temple",
        "period": "Ayana (6 months)", "taste": "Pungent", "direction": "East",
        "season_ritu": "Greeshma (co-ruler)", "dhatu_moola_jeeva": "Moola",
        "robe": "Red silken", "tree": "Stout-trunked",
        "governance": "Soul, Father, Authority, Vitality",
    },
    "Moon": {
        "nature": "Benefic", "sex": "Female", "guna": "Sattwa", "element": "Water",
        "varna": "Vaisya", "gem": "Pearl", "deity": "Varuna / Parvati",
        "avatar": "Krishna", "complexion": "Tawny", "abode": "Watery place",
        "period": "Muhurta (48 minutes)", "taste": "Saline", "direction": "North-West",
        "season_ritu": "Varsha", "dhatu_moola_jeeva": "Dhatu",
        "robe": "White silken", "tree": "Milky",
        "governance": "Mind, Mother, Emotions, Comforts",
    },
    "Mars": {
        "nature": "Malefic", "sex": "Male", "guna": "Tamas", "element": "Fire",
        "varna": "Kshatriya", "gem": "Red Coral", "deity": "Subrahmanya",
        "avatar": "Narasimha", "complexion": "Blood-red", "abode": "Place of fire",
        "period": "Day (1 day)", "taste": "Bitter", "direction": "South",
        "season_ritu": "Greeshma", "dhatu_moola_jeeva": "Dhatu",
        "robe": "Red", "tree": "Bitter",
        "governance": "Strength, Courage, Siblings, Land",
    },
    "Mercury": {
        "nature": "Benefic", "sex": "Neuter", "guna": "Rajas", "element": "Earth",
        "varna": "Vaisya", "gem": "Emerald", "deity": "Maha Vishnu",
        "avatar": "Buddha", "complexion": "Green grass", "abode": "Sport-ground",
        "period": "Ritu (2 months)", "taste": "Mixed", "direction": "North",
        "season_ritu": "Sarad", "dhatu_moola_jeeva": "Jeeva",
        "robe": "Black silken", "tree": "Fruitless",
        "governance": "Speech, Intellect, Commerce, Learning",
    },
    "Jupiter": {
        "nature": "Benefic", "sex": "Male", "guna": "Sattwa", "element": "Ether",
        "varna": "Brahmana", "gem": "Yellow Sapphire", "deity": "Indra / Dakshinamurthy",
        "avatar": "Vamana", "complexion": "Tawny", "abode": "Treasure-house",
        "period": "Month (1 month)", "taste": "Sweet", "direction": "North-East",
        "season_ritu": "Hemanta", "dhatu_moola_jeeva": "Jeeva",
        "robe": "Saffron", "tree": "Fruitful",
        "governance": "Wisdom, Children, Wealth, Dharma",
    },
    "Venus": {
        "nature": "Benefic", "sex": "Female", "guna": "Rajas", "element": "Water",
        "varna": "Brahmana", "gem": "Diamond", "deity": "Sachi / Lakshmi",
        "avatar": "Parasurama", "complexion": "Variegated", "abode": "Bed-room",
        "period": "Fortnight (15 days)", "taste": "Acidulous (Sour)", "direction": "South-East",
        "season_ritu": "Vasanta", "dhatu_moola_jeeva": "Moola",
        "robe": "Silken", "tree": "Floral",
        "governance": "Spouse, Love, Luxury, Arts, Vehicles",
    },
    "Saturn": {
        "nature": "Malefic", "sex": "Neuter", "guna": "Tamas", "element": "Air",
        "varna": "Sudra", "gem": "Blue Sapphire", "deity": "Brahma / Yama",
        "avatar": "Koorma (Tortoise)", "complexion": "Dark", "abode": "Filthy ground / Anthill",
        "period": "Year (1 year)", "taste": "Astringent", "direction": "West",
        "season_ritu": "Sisira", "dhatu_moola_jeeva": "Dhatu",
        "robe": "Multi-coloured", "tree": "Useless / sapless",
        "governance": "Longevity, Discipline, Service, Sorrow",
    },
    "Rahu": {
        "nature": "Malefic", "sex": "Female", "guna": "Tamas", "element": "Air",
        "varna": "Outcaste", "gem": "Hessonite (Gomedha)", "deity": "Durga / Adishesha",
        "avatar": "Varaha (Boar)", "complexion": "Smoky / Blue-mix", "abode": "Anthill / Forest",
        "period": "8 months", "taste": "Astringent", "direction": "South-West",
        "season_ritu": "—", "dhatu_moola_jeeva": "Dhatu",
        "robe": "Multi-coloured", "tree": "—",
        "governance": "Foreign lands, Innovation, Illusion, Obsession",
    },
    "Ketu": {
        "nature": "Malefic", "sex": "Neuter", "guna": "Tamas", "element": "Fire",
        "varna": "Mixed", "gem": "Cat's Eye", "deity": "Ganesha / Chitragupta",
        "avatar": "Meena (Fish)", "complexion": "Smoky / Blue-mix", "abode": "Anthill / Forest",
        "period": "3 months", "taste": "Pungent", "direction": "—",
        "season_ritu": "—", "dhatu_moola_jeeva": "Jeeva",
        "robe": "Rags", "tree": "—",
        "governance": "Moksha, Spirituality, Detachment, Occult",
    },
}

# 27 Nakshatras: (name, vimshottari_lord, deity, guna)
NAKSHATRAS = [
    ("Ashwini", "Ketu", "Ashwini Kumaras", "Rajas"),
    ("Bharani", "Venus", "Yama", "Rajas"),
    ("Krittika", "Sun", "Agni", "Rajas"),
    ("Rohini", "Moon", "Brahma", "Rajas"),
    ("Mrigashira", "Mars", "Soma (Moon)", "Tamas"),
    ("Ardra", "Rahu", "Rudra (Shiva)", "Tamas"),
    ("Punarvasu", "Jupiter", "Aditi", "Sattwa"),
    ("Pushya", "Saturn", "Brihaspati", "Tamas"),
    ("Ashlesha", "Mercury", "Sarpa (Nagas)", "Sattwa"),
    ("Magha", "Ketu", "Pitris", "Tamas"),
    ("Purva Phalguni", "Venus", "Bhaga / Aryaman", "Rajas"),
    ("Uttara Phalguni", "Sun", "Aryaman / Surya", "Rajas"),
    ("Hasta", "Moon", "Savitar / Vishwakarma", "Rajas"),
    ("Chitra", "Mars", "Tvashta / Vayu", "Tamas"),
    ("Swati", "Rahu", "Vayu / Indra", "Tamas"),
    ("Vishakha", "Jupiter", "Indragni / Mitra", "Sattwa"),
    ("Anuradha", "Saturn", "Mitra", "Tamas"),
    ("Jyeshtha", "Mercury", "Indra / Nirriti", "Sattwa"),
    ("Mula", "Ketu", "Nirriti / Varuna", "Tamas"),
    ("Purva Ashadha", "Venus", "Apas / Vishwadevas", "Rajas"),
    ("Uttara Ashadha", "Sun", "Vishwadevas / Brahma", "Rajas"),
    ("Shravana", "Moon", "Vishnu", "Rajas"),
    ("Dhanishtha", "Mars", "Ashta Vasus", "Tamas"),
    ("Shatabhisha", "Rahu", "Varuna", "Tamas"),
    ("Purva Bhadrapada", "Jupiter", "Aja Ekapada", "Sattwa"),
    ("Uttara Bhadrapada", "Saturn", "Ahir Budhnya", "Tamas"),
    ("Revati", "Mercury", "Pushan", "Sattwa"),
]

# Vimshottari Dasa order & years (total = 120)
VIMSHOTTARI_ORDER = [
    ("Ketu", 7), ("Venus", 20), ("Sun", 6), ("Moon", 10),
    ("Mars", 7), ("Rahu", 18), ("Jupiter", 16), ("Saturn", 19), ("Mercury", 17)
]
VIMSHOTTARI_YEARS = dict(VIMSHOTTARI_ORDER)

# 15 Tithis (repeat for Shukla and Krishna Paksha)
TITHI_NAMES = [
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Purnima"
]
TITHI_LORDS = [
    "Sun", "Moon", "Mars", "Mercury", "Jupiter",
    "Venus", "Saturn", "Rahu", "Sun", "Moon",
    "Mars", "Mercury", "Jupiter", "Venus", "Saturn"
]

# 27 Sun-Moon Yogas
PANCHANGA_YOGAS = [
    "Vishkambha", "Preeti", "Ayushman", "Saubhagya", "Shobhana",
    "Atiganda", "Sukarman", "Dhriti", "Shoola", "Ganda",
    "Vriddhi", "Dhruva", "Vyaghata", "Harshana", "Vajra",
    "Siddhi", "Vyatipata", "Variyan", "Parigha", "Shiva",
    "Siddha", "Sadhya", "Shubha", "Shukla", "Brahma",
    "Indra", "Vaidhriti"
]

# 11 Karanas
KARANA_MOVABLE = ["Bava", "Balava", "Kaulava", "Taitila", "Garija", "Vanija", "Vishti (Bhadra)"]
KARANA_FIXED = ["Shakuni", "Chatushpada", "Naga", "Kimstughna"]

# Weekday lords (Python weekday(): 0=Monday .. 6=Sunday)
WEEKDAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WEEKDAY_SANSKRIT = ["Somavara", "Mangalavara", "Budhavara", "Guruvara", "Shukravara", "Shanivara", "Ravivara"]
WEEKDAY_LORDS = ["Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Sun"]

# Chaldean / Hora sequence (decreasing orbital period / speed order)
HORA_ORDER = ["Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon"]

# House names & significations (BPHS Ch. 7 & 11)
HOUSE_INFO = {
    1:  ("Tanu Bhava",    "Physique, self, personality, vitality, head, early life, general fortune"),
    2:  ("Dhana Bhava",   "Wealth, family, speech, food, right eye, face, primary education"),
    3:  ("Sahaja Bhava",  "Younger siblings, courage, initiative, communication, short journeys, arms"),
    4:  ("Bandhu Bhava",  "Mother, home, immovable property, vehicles, happiness, education, heart"),
    5:  ("Putra Bhava",   "Children, intelligence, creativity, poorva punya, mantras, speculation, stomach"),
    6:  ("Ari Bhava",     "Enemies, diseases, debts, service, maternal uncle, litigation, daily work"),
    7:  ("Yuvati Bhava",  "Spouse, marriage, partnerships, business, foreign travel, public dealings"),
    8:  ("Randhra Bhava", "Longevity, transformation, inheritance, occult, chronic troubles, research"),
    9:  ("Dharma Bhava",  "Father, guru, fortune, religion, higher learning, long journeys, dharma"),
    10: ("Karma Bhava",   "Career, profession, status, authority, fame, public deeds, government"),
    11: ("Labha Bhava",   "Gains, income, elder siblings, friends, fulfilment of desires, networks"),
    12: ("Vyaya Bhava",   "Expenses, losses, foreign residence, spirituality, moksha, sleep, isolation"),
}

# Functional Nature per Lagna (BPHS Ch. 34 / PVR Narasimha Rao Table 30 / B.V. Raman)
# sign_index -> {yogakaraka, benefics, neutrals, malefics, marakas}
FUNCTIONAL_NATURE = {
    0:  {"yogakaraka": [],          "benefics": ["Sun", "Mars", "Jupiter"],       "neutrals": [],                                 "malefics": ["Mercury", "Venus", "Saturn"], "marakas": ["Venus", "Mercury", "Saturn"]},
    1:  {"yogakaraka": ["Saturn"],  "benefics": ["Sun", "Mercury", "Saturn"],     "neutrals": ["Mars"],                           "malefics": ["Moon", "Jupiter", "Venus"],   "marakas": ["Mars", "Jupiter"]},
    2:  {"yogakaraka": [],          "benefics": ["Venus"],                        "neutrals": ["Moon", "Mercury", "Saturn"],      "malefics": ["Sun", "Mars", "Jupiter"],     "marakas": ["Mars", "Jupiter"]},
    3:  {"yogakaraka": ["Mars"],    "benefics": ["Moon", "Mars", "Jupiter"],      "neutrals": ["Sun", "Saturn"],                  "malefics": ["Mercury", "Venus"],           "marakas": ["Saturn", "Venus", "Mercury"]},
    4:  {"yogakaraka": ["Mars"],    "benefics": ["Sun", "Mars", "Jupiter"],       "neutrals": ["Moon"],                           "malefics": ["Mercury", "Venus", "Saturn"], "marakas": ["Saturn", "Mercury", "Venus"]},
    5:  {"yogakaraka": [],          "benefics": ["Mercury", "Venus"],             "neutrals": ["Sun", "Saturn"],                  "malefics": ["Moon", "Mars", "Jupiter"],    "marakas": ["Mars", "Jupiter"]},
    6:  {"yogakaraka": ["Saturn"],  "benefics": ["Mercury", "Venus", "Saturn"],   "neutrals": [],                                 "malefics": ["Sun", "Mars", "Jupiter"],     "marakas": ["Mars", "Jupiter"]},
    7:  {"yogakaraka": [],          "benefics": ["Moon", "Jupiter", "Sun"],       "neutrals": ["Mars"],                           "malefics": ["Mercury", "Venus", "Saturn"], "marakas": ["Venus", "Mercury", "Saturn"]},
    8:  {"yogakaraka": [],          "benefics": ["Sun", "Mars"],                  "neutrals": ["Moon", "Mercury", "Jupiter"],     "malefics": ["Venus", "Saturn"],            "marakas": ["Saturn", "Venus"]},
    9:  {"yogakaraka": ["Venus"],   "benefics": ["Venus", "Mercury", "Saturn"],   "neutrals": ["Sun"],                            "malefics": ["Mars", "Jupiter"],            "marakas": ["Mars", "Jupiter", "Moon"]},
    10: {"yogakaraka": ["Venus"],   "benefics": ["Venus", "Saturn"],              "neutrals": ["Sun", "Mercury"],                 "malefics": ["Moon", "Mars", "Jupiter"],    "marakas": ["Jupiter", "Mars"]},
    11: {"yogakaraka": [],          "benefics": ["Moon", "Mars"],                 "neutrals": ["Jupiter"],                        "malefics": ["Sun", "Mercury", "Venus", "Saturn"], "marakas": ["Mercury", "Saturn", "Venus"]},
}


def get_functional_nature(asc_sign: int, moon_is_waxing: bool = True) -> dict:
    """
    Return functional nature per Lagna (BPHS Ch. 34 & PVR Table 30, p. 167).
    For Movable Lagnas where Moon owns a Kendra (Aries=4th, Libra=10th, Capricorn=7th):
      - Waxing Moon (natural benefic owning a Kendra) -> Functional Malefic (Kendradhipatya Dosha)
      - Waning Moon (natural malefic owning a Kendra) -> Functionally Neutral
    """
    base = FUNCTIONAL_NATURE[asc_sign]
    res = {k: list(v) for k, v in base.items()}
    if asc_sign in (0, 6, 9):  # Aries, Libra, Capricorn
        if moon_is_waxing:
            if "Moon" not in res["malefics"]:
                res["malefics"].append("Moon")
        else:
            if "Moon" not in res["neutrals"]:
                res["neutrals"].append("Moon")
    return res

# 60 Shashtiamsa (D-60) Names & Nature (BPHS Ch. 6 v.34-41): (name, is_benefic)
SHASHTIAMSA_DEITIES = [
    ("Ghora", False), ("Rakshasa", False), ("Deva", True), ("Kubera", True),
    ("Yaksha", True), ("Kinnara", True), ("Bhrashta", False), ("Kulaghna", False),
    ("Garala", False), ("Vahni", False), ("Maya", False), ("Purishaka", False),
    ("Apampathi", True), ("Marutwan", True), ("Kala", False), ("Sarpa", False),
    ("Amrita", True), ("Indu", True), ("Mridu", True), ("Komala", True),
    ("Heramba", True), ("Brahma", True), ("Vishnu", True), ("Maheshwara", True),
    ("Deva", True), ("Ardra", True), ("Kalinasha", True), ("Kshiteesa", True),
    ("Kamalakara", True), ("Gulika", False), ("Mrityu", False), ("Kala", False),
    ("Davagni", False), ("Ghora", False), ("Yama", False), ("Kantaka", False),
    ("Sudha", True), ("Amrita", True), ("Purnachandra", True), ("Vishadagdha", False),
    ("Kulanasha", False), ("Vamsakshaya", False), ("Utpata", False), ("Kala", False),
    ("Saumya", True), ("Komala", True), ("Sheetala", True), ("Karaladamshtra", False),
    ("Chandramukhi", True), ("Praveena", True), ("Kalapavaka", False), ("Dandayudha", False),
    ("Nirmala", True), ("Saumya", True), ("Kroora", False), ("Atisheetala", True),
    ("Amrita", True), ("Payodhi", True), ("Bhramana", False), ("Chandrarekha", True),
]

# Built-in world cities database (181 cities with aliases & IANA timezones)
from .cities import WORLD_CITIES, DEFAULT_CHART, CITY_PRESETS, find_city, search_cities, resolve_tz_offset


# Presiding Deities of the 27 Nakshatras (BPHS Vol. 1 Ch. 3 Notes p. 30 & Ch. 6 v.24-26 pp. 78-79)
NAKSHATRA_DEITIES = [
    "Aswini Kumara", "Yama", "Agni", "Brahma", "Moon (Chandra)", "Siva (Isa)",
    "Aditi", "Jupiter (Jiva)", "Rahu (Ahi/Sarpa)", "Pitara", "Aryama", "Bhaga",
    "Sun (Surya)", "Tvashta (Viswakarma)", "Vayu (Marut)", "Indragni (Sakragni)", "Mitra", "Indra (Vasava)",
    "Niruti (Rakshasa)", "Varuna (Apas)", "Viswadeva", "Vishnu (Govinda)", "Vasu", "Varuna",
    "Ajapada (Ajacharana)", "Ahirbudhanya", "Pusha",
]

# Complete Bhava Groupings (BPHS Vol. 1 Ch. 7 v.33-36, pp. 101-102)
PANAPHARA_HOUSES = {2, 5, 8, 11}
APOKLIMA_HOUSES = {3, 6, 9, 12}
CHATURASRA_HOUSES = {4, 8}

# Secondary Karaka-to-House Reference Map (BPHS Vol. 1 Ch. 7 v.39-43, pp. 103-105)
BPHS_KARAKA_HOUSE_REFS = {
    1:  ("Moon", "Physique & general strength from Lagna and Moon"),
    2:  ("Moon", "Wealth, speech & sight from Lagna and Moon"),
    3:  ("Mars", "Co-born, courage & initiative from Lagna and Mars"),
    4:  ("Moon", "Mother, home & comforts from Lagna and Moon"),
    5:  ("Jupiter", "Progeny, learning & Poorva Punya from Lagna and Jupiter"),
    6:  ("Mercury", "Enemies, diseases, debts & cousins from Lagna and Mercury"),
    7:  ("Venus", "Marriage, spouse & partnerships from Lagna and Venus"),
    8:  ("Saturn", "Longevity & death from Lagna and Saturn"),
    9:  ("Sun", "Father & fortune from Lagna, Sun, and Moon"),
    10: ("Sun", "Career, authority & patrimony from Lagna and Sun"),
    11: ("Sun", "Gains & fulfillment from Lagna, Sun, and Moon"),
    12: ("Saturn", "Expenses & final end from Lagna and Saturn"),
}


# Verbatim 12-House Significations from BPHS Vol. 1 Ch. 11 v.2-13 (pp. 121-123)
BPHS_HOUSE_SIGNIFICATIONS = {
    1:  ("Thanu",   "Physique, appearance, intellect/brain, complexion, vigour, weakness, happiness, grief, innate nature"),
    2:  ("Dhana",   "Wealth, grains/food, family, death, enemies, metals, precious stones"),
    3:  ("Sahaja",  "Valour, servants/attendants, younger brothers/sisters, initiatory instruction (Upadesa), journey, parents' death"),
    4:  ("Bandhu",  "Conveyances, relatives, mother, happiness, treasure, lands, houses"),
    5:  ("Putra",   "Amulets (Yantra), sacred spells (Mantra), learning, knowledge, sons/progeny, royalty/authority, fall of position"),
    6:  ("Ari",     "Maternal uncle, doubts about death, enemies, ulcers/bruises, step-mother"),
    7:  ("Yuvati",  "Wife/spouse, travel, trade, loss of sight, death of self"),
    8:  ("Randhra", "Longevity, battle, enemies, forts, wealth of the dead, past and future births"),
    9:  ("Dharma",  "Fortunes, wife's brother, religion, brother's wife, visits to shrines"),
    10: ("Karma",   "Royalty/authority, place, profession/livelihood, honour, father (status/final rites), living in foreign lands, debts"),
    11: ("Laabha",  "All articles, son's wife, income, prosperity, quadrupeds"),
    12: ("Vyaya",   "Expenses, history of enemies, one's own death"),
}


# Constant / Sthira Significators (BPHS Vol. 1 Ch. 32 v.18-21, pp. 319-320)
BPHS_STHIRA_KARAKAS = {
    "Father": ("Sun", "Venus", "Stronger of Sun and Venus indicates father"),
    "Mother": ("Moon", "Mars", "Stronger of Moon and Mars indicates mother"),
    "Siblings_InLaws": ("Mars", None, "Sister, brother-in-law, younger brother and mother"),
    "Maternal_Relatives": ("Mercury", None, "Maternal relatives"),
    "Paternal_Grandfather": ("Jupiter", None, "Paternal grandfather"),
    "Husband": ("Venus", None, "Husband / spouse"),
    "Sons": ("Saturn", None, "Sons (per Ch. 32 v.20; also Jupiter per v.23)"),
    "Extended_Family": ("Ketu", None, "Wife, father, mother, parents-in-law, maternal grandfather"),
}

# Primary Significator of Each Bhava 1-12 (BPHS Vol. 1 Ch. 32 v.34, pp. 324-325)
BPHS_BHAVA_KARAKAS = {
    1: "Sun", 2: "Jupiter", 3: "Mars", 4: "Moon", 5: "Jupiter", 6: "Mars",
    7: "Venus", 8: "Saturn", 9: "Jupiter", 10: "Mercury", 11: "Jupiter", 12: "Saturn",
}
