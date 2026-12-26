"""
Plain-English Jyotish Guidance, Personalized Walkthrough, Tab Explainers,
Hover Tooltips, 12-House Cheat Sheet, and Searchable Glossary.
Designed so anyone—from a complete beginner to an astrology student—can immediately
understand what every chart, number, badge, and period means.
"""

from .constants import HOUSE_INFO, PLANET_INFO, SIGNS


TOOLTIPS = {
    "lagna": "Lagna (Ascendant): The zodiac sign rising on the eastern horizon at your exact birth minute. It anchors House 1 and maps all 12 houses of your life.",
    "ayanamsa": "Ayanamsa: The ~24-degree precession offset between the Western (Tropical) and Vedic (Sidereal) zodiacs. Lahiri (Chitrapaksha) is the Indian standard.",
    "nakshatra": "Nakshatra: One of 27 lunar constellations (13°20' each), divided into 4 Padas (quarters). Your Moon's Nakshatra sets your personality flavor and starting Dasa.",
    "panchanga": "Panchanga: The 5 traditional limbs of Vedic time at birth — Vara (weekday), Tithi (lunar day), Nakshatra (lunar star), Yoga, and Karana.",
    "dignity": "Dignity: How comfortable and powerful a planet feels in its sign (Exalted = peak power, Own/Moolatrikona = at home, Friend = supported, Debilitated/Enemy = needs effort).",
    "baladi": "Baladi Avastha: Planetary age state based on degrees in a sign (Yuva/Adult = strongest results; Kumara = strong; Bala/Vriddha = moderate; Mrita = subtle).",
    "deeptadi": "Deeptadi Avastha: Planetary mood (BPHS Ch. 45) — Deepta/Swastha/Pramudita are radiant & supportive; Kopa = combust near Sun; Vikala = with a malefic.",
    "d60": "D-60 (Shashtiamsa): Deepest 1/60th divisional chart showing root karmic patterns (Poorva Punya) behind a planet's results.",
    "vargottama": "Vargottama: Planet occupies the exact same zodiac sign in both Rasi (D-1) and Navamsa (D-9), giving extra stability and strength.",
    "retrograde": "Retrograde (Vakra): Planet appears to move backward from Earth's view (Mars–Saturn). In Jyotish this grants strong continuous Chesta Bala (~38–60V via Chesta Kendra), Satrukshetra Harana exemption (BPHS Ch. 43), and intense internalized focus.",
    "combust": "Combust (Astangata): Planet is very close to the Sun's glare, making its outward expression more subdued or pressurized (Kopa Avastha).",
    "sthana": "Sthana Bala: Positional strength (Exaltation, 7-Varga placement, Odd/Even sign, Kendra/Panapara house, Decanate).",
    "dig": "Dig Bala: Directional strength (0–60). Jupiter & Mercury peak in House 1 (East), Moon & Venus in House 4 (North), Saturn in House 7 (West), Sun & Mars in House 10 (South).",
    "kala": "Kala Bala: Time strength (Day/Night Nathonnatha, Lunar phase Paksha, Tribhaga 1/3rd ruler, Year/Month/Day/Hour lords, and Declination Ayana Bala).",
    "chesta": "Chesta Bala: Continuous motional strength (0–60 Virupas) via BPHS Ch. 27 Chesta Kendra. Peaks near 60V at exact opposition (Mars–Saturn) or inferior conjunction (Mercury/Venus) and typically runs ~38–60V while retrograde; Sun uses Ayana and Moon uses Paksha.",
    "naisargika": "Naisargika Bala: Fixed natural luminosity strength (Sun 60 > Moon 51.4 > Venus 42.9 > Jupiter 34.3 > Mercury 25.7 > Mars 17.1 > Saturn 8.6).",
    "drig": "Drig Bala: Aspectual strength gained from benefic planetary glances (+) and reduced by malefic glances (-).",
    "vimsopaka": "Vimsopaka Bala (out of 20): Weighted average dignity across all 16 divisional charts (Shodashavarga). Above 14/20 indicates consistent multi-chart support.",
    "sav": "Sarvashtakavarga (SAV): Total benefic points (Bindus) across all 7 planets per sign/house (grand total always = 337). 30+ = thriving, 25-29 = steady, <25 = needs care.",
    "bav": "Bhinna Ashtakavarga (BAV): Individual planet's benefic score (0-8) in each sign. 5+ points indicates a very favorable sign for natal placement or transits.",
    "sodhya_pinda": "Sodhya Pinda: Reduced Ashtakavarga mathematical total (Rasi + Graha Pinda) used in classical transit timing and longevity analysis.",
    "vimshottari": "Vimshottari Dasa: The primary 120-year Vedic life-timeline broken into major chapters (Mahadasas) and sub-chapters (Antardasas), anchored to your birth Moon.",
    "ashtottari": "Ashtottari Dasa: Classical 108-year 8-planet Dasa (excludes Ketu) that becomes specifically active under BPHS Ch. 46 conditions (Rahu placement or Paksha/day-night).",
    "yogini": "Yogini Dasa: Fast-moving 36-year repeating cycle of 8 planetary energies, great for spotting shorter-term waves.",
    "chara_dasa": "Chara Dasa: Sign-based (Rasi) Jaimini/Parasari timeline showing which zodiac sign and life arena take center stage each decade.",
    "karaka": "Chara Karakas: 8 soul-to-spouse planetary roles ranked by degree advancement inside their signs (highest degree = Atmakaraka, Soul Planet).",
    "arudha": "Arudha Padas: How each house manifests externally in the material world (e.g. AL = your public image & status; UL = marriage institution).",
    "maraka": "Marakas: Lords/occupants of Houses 2 and 7 (classical longevity/health sensitivity indicators — never a standalone prediction of death).",
    "pindayurdaya": "Pindayurdaya: Classical Brihat Jataka Ch. 7 mathematical longevity index combining planetary arcs, Lagnayurdaya, and 4 Harana reductions.",
    "bhava_chalit": "Bhava Chalit: Exact house-cusp chart (Sripati/Equal). A planet near a sign border can shift into an adjacent house's real-world results.",
    "bhava_bala": "Bhava Bala: 3-component strength of each house (Bhavadhipati lord strength + Bhava Digbala + Bhava Drigbala). Higher Rupas = stronger life arena.",
    "ishta_kashta": "Ishta & Kashta Phala (BPHS Ch. 28): Compares a planet's Uchcha (exaltation) and Chesta (motion) rays. Positive Net = smooth blessings; Negative Net = effort/lessons.",
    "gochara": "Gochara (Transits): Current sky positions overlaid on your natal Moon sign. Vedha checks whether another transiting planet blocks a favorable transit.",
    "sade_sati": "Sade Sati: Saturn's ~7.5-year transit across the 12th (Rising), 1st (Peak), and 2nd (Setting) signs from your natal Moon—a cycle of maturity, discipline, and restructuring.",
    "varshaphal": "Varshaphal (Tajaka Solar Return): An annual chart cast for the exact second the Sun returns to its birth degree each year, forecasting that year's key themes.",
    "muntha": "Muntha: An annual progressed sensitive point moving 1 sign per year of life from your birth Lagna; its house in the Solar Return chart spotlights the year's focus.",
    "ashtakoota": "Ashtakoota (36-Point Matching): Traditional 8-factor synastry from Moon signs & Nakshatras (18+ acceptable, 24+ very good, 28+ excellent), always checked alongside Kuja Dosha & D-9.",
    "muhurta": "Muhurta (Electional Timing): Daily auspicious/cautious windows calculated from local sunrise & sunset (Abhijit & Amrit/Shubh Choghadiya are favored; Rahu Kalam avoided for new starts).",
    "badhaka": "Badhaka Sthana & Badhakesh (BPHS Vol. 2 Ch. 50): The house/lord of hidden or sudden obstacles (11th for Movable, 9th for Fixed, 7th for Dual Lagnas).",
    "gandanta": "Gandanta (Water-Fire Junction): Last 3°20' of Pi/Cn/Sc or first 3°20' of Ar/Le/Sg — raw karmic knots bringing intense lessons and sudden pivots.",
    "mrityu_bhaga": "Mrityu Bhaga (Phaladeepika Ch. 13): Specific fateful degree per sign/planet; placements within ±1° demand extra caution in that planet's periods.",
    "khara": "22nd Drekkana (Khara) & 64th Navamsa: Classical crisis/health trigger signs & lords (8th from Lagna in D-3 and 4th from Moon/Lagna in D-9).",
    "sayanadi": "Sayanadi Avasthas (BPHS Vol. 1 Ch. 45): 12 activity states (Sayana..Nidra) + 3 intensity sub-states (Drishti/Cheshta/Vicheshta) computed from Nakshatra, Navamsa, birth ghati, Lagna, and name Anka.",
    "vimshottari_5level": "5-Level Vimshottari (BPHS Vol. 2 Ch. 61-63): Drills down from Mahadasa -> Antardasa -> Pratyantar -> Sookshmantar -> Prana Dasa for fine event timing.",
    "bphs_extended_dasas": "Extended Classical Dasas (BPHS Vol. 2 Ch. 46): Includes Kala, Chakra, Brahma Graha & Sthira, Yogardha, Karaka, Mandooka, Trikona, Lagnadi Rasi, Sandhya/Pachaka, and Tara Dasas.",
    "planetary_rays": "Planetary Rays / Graha Rasmis (BPHS Vol. 2 Ch. 73): Quantitative ray score (0-10 base x dignity multiplier) summarizing overall material rise, leadership, and distinction.",
    "shodhya_pinda_trigger": "Shodhya Pinda Transit Trigger (BPHS Vol. 2 Ch. 70): (BAV rekhas x Yoga Pinda) mod 27 & mod 12 pinpoints sensitive Nakshatra/Rasi trines during Saturn transits.",
    "ashtakavarga_longevity": "Ashtakavarga Longevity (BPHS Vol. 2 Ch. 71): Classical rekha-to-lifespan table summed across all 8 BAV charts and halved.",
    "sudarshana": "Sudarshana Chakra (BPHS Vol. 2 Ch. 74): 3-ring Lagna/Moon/Sun chart with Saptavarga polarity shift; applies in full when Lagna, Moon, and Sun occupy 3 distinct signs.",
    "elements_gunas": "Five Elements & Three Gunas (BPHS Vol. 2 Ch. 76-77): Identifies dominant Pancha Mahabhuta (Fire/Earth/Ether/Water/Air) and Sattwa/Rajas/Tamas temperament from planetary Shadbala.",
    "pravrajya": "Pravrajya / Asceticism Yogas (BPHS Vol. 2 Ch. 79): Classical spiritual-renunciation combinations (4+ strong planets in one house, Moon-Saturn links, H9 Saturn/Jupiter).",
    "stri_jataka": "Female Horoscopy / Stri Jataka (BPHS Vol. 2 Ch. 80): Classical Trimsamsa (D-30), 7th-lord spouse traits, Visha Kanya + cancellation, and BPHS Manglik analysis.",
    "paraspara_yogakaraka": "Paraspara Yogakarakas (BPHS Vol. 1 Ch. 32): Two dignified planets in mutual angles (1/4/7/10) acting as co-workers—especially powerful when one occupies House 10.",
    "bhava_prosperity": "Bhava Prosperity vs. Annihilation (BPHS Vol. 1 Ch. 11 v.14-16): Evaluates every house using benefic/own-lord support, Baladi/Jagradadi Avasthas, Trika links, and Planetary War.",
    "drekkana_body_marks": "Drekkana Bodily Limbs (BPHS Vol. 1 Ch. 12 v.12-15): Maps rising Drekkana (1st/2nd/3rd) and visible/invisible hemispheres to 36 body parts for moles (benefics) or scars (malefics).",
    "shapa_curses": "Past-Life Curses / Shapa Yogas (BPHS Vol. 2 Ch. 83): 8 classical progeny-obstacle signatures (Sarpa, Pitri, Matri, Bhratri, Matula, Brahmana, Kalatra, Preta) paired with traditional Shanti remedies.",
    "graha_shanti": "Graha Shanti (BPHS Vol. 2 Ch. 84): Classical planetary appeasement prescriptions including exact Vedic mantra counts (7,000–23,000), idol materials, Havana Samidha woods, and charities.",
    "inauspicious_births": "Inauspicious Birth Doshas (BPHS Vol. 2 Ch. 85–94): Checks Amavasya, Krishna Chaturdashi 6-part division, Bhadra/Vyatipata, Sankranti, Eclipses, strict 3-fold Gandanta & Abhukta Moola with Shanti remedies.",
    "extended_vargas_20": "Extended 20 Divisional Charts (PVR Ch. 6): Adds D-5 (Panchamsa: fame/power), D-6 (Shashthamsa: health), D-8 (Ashtamsa: sudden events), and D-11 (Rudramsa: destruction/gains) to the 16 Shodashavargas.",
    "paaka_lagna": "Paaka Lagna (PVR Ch. 7.3.5): The sign occupied by your Lagna lord, representing your physical self and vitality (distinct from conceptual Lagna and perceived AL).",
    "rudra_maheswara": "Rudra, Trishoola & Maheswara (PVR Ch. 14.3): Classical Shiva-based longevity indicators — Rudra & its 3 Trishoola trines time physical crises, while Maheswara shows the soul's channel of liberation.",
    "tapaswi_yoga": "Tapaswi Yoga (PVR Ch. 13.5): Saturn, Ketu, and Venus mutually linked (amplified by AK), producing single-minded austerity, research, and deep discovery.",
    "varga_narayana": "Varga Narayana Dasa (PVR Ch. 18.5): Divisional Narayana Dasa seeded from the n-th house lord in Rasi (e.g., D-10 career from Rasi 10th lord, D-9 marriage from Rasi 9th lord).",
    "niryaana_shoola": "Niryaana Shoola Dasa (PVR Ch. 22): Classical Ayur Dasa seeded from stronger of 2nd/8th house with Sthira (7/8/9y) durations and Trishoola killer flags.",
    "sarvatobhadra": "Sarvatobhadra Chakra (PVR Ch. 26.8): 9x9 transit Vedha grid across 28 Nakshatras (incl. Abhijit), 12 Rasis, Tithi groups, weekdays, and sounds.",
    "special_taras": "11 Special Taras (PVR Ch. 26.4.2): Janma (1), Jaati (4), Naidhana (7), Karma (10), Desa (12), Abhisheka (13), Sanghaatika (16), Saamudaayika (18), Aadhaana (19), Vainaasika (22), Maanasa (25).",
    "all_36_sahams": "36 Tajaka Sahams (PVR Ch. 28.8): Sensitive annual/natal zodiac points (Punya, Vidya, Yasas, Rajya, Vivaha, Paradesa, Artha, Labha, etc.) with exact day/night and 30-deg arc rules.",
    "all_16_tajaka_yogas": "16 Tajaka Yogas (PVR Ch. 29): Full annual-chart yoga suite including Ishkavala, Induvara, Poorna/Vartamaana/Bhavishya Ithasala, Eesarpha, Nakta, Yamaya, Manahoo, Kamboola, Radda, Duttota, Thambira, Kutta & Durupha.",
    "varsha_narayana": "Varsha Narayana Dasa (PVR Ch. 30.4): Compressed 1-year Narayana Dasa (3 solar days per year) seeded from Muntha for Rasi or Divisional annual charts.",
    "upapada_fasting": "Upapada & Rajyapada Fasting (PVR Ch. 34.3): Fasting on the weekday of your Upapada (UL) lord supports marriage; fasting on your Rajyapada (A10) lord's weekday supports career.",
    "chandrakriya_pd4": "Chandrakriya, Chandra Avastha & Chandravela (Phaladeepika Ch. 4): Divides Moon's Nakshatra into 60 Kriyas, 12 Avasthas, and 36 Velas to reveal micro-level life and Muhurta tone.",
    "beeja_kshetra_pd12": "Beeja & Kshetra Sphuta + Santhana Tithi (Phaladeepika Ch. 12): Classical fertility points (Sun+Ven+Jup for male; Moon+Mars+Jup for female) and 5*(Moon-Sun) Santhana Tithi.",
    "vishaghatika_pd13": "Dinamrityu, Dinaroga & Vishaghatika (Phaladeepika Ch. 13): Classical Nakshatra-time sensitivity windows and 3-pair D-3/D-9/D-12 longevity cross-checks.",
    "arohini_pd20": "Arohini & Avarohini Dasas (Phaladeepika Ch. 20 v.56): Planets moving from deep debilitation toward exaltation give ascending (Arohini) progress; planets moving away from exaltation give descending (Avarohini) Dasas.",
    "saptashalaka_pd26": "Saptashalaka Chakra & Decanate Transits (Phaladeepika Ch. 26): 28-star orthogonal Vedha pairs and exact sign-decanate activation windows (Sun/Mars 0–10°, Jup/Ven 10–20°, Moon/Sat 20–30°).",
    "pravrajya_pd27": "Pravrajya / Asceticism Yogas (Phaladeepika Ch. 27): Classical renunciation signatures (4+ planets in one sign led by strongest graha, Saturn-aspected Moon dispositor, etc.).",
    "satyacharya_amsayurdaya": "Satyacharya Amsayurdaya (Brihat Jataka Ch. 7): Longevity from planetary Navamsas mod 12 (trebled if exalted/retrograde, doubled if own/Vargottama/own-D9/own-D3, max single multiplier, no Krurodaya Harana).",
    "varahamihira_dasa": "Varahamihira Ayurdaya Dasa (Brihat Jataka Ch. 8): Starts from strongest of Lagna/Sun/Moon then Kendras->Panapharas->Apoklimas with exact 1 : 1/2 : 1/3 : 1/7 : 1/4 Antardasa shares.",
    "drekkana_swarupa_bj27": "36 Drekkana Swarupas (Brihat Jataka Ch. 27): Varahamihira's 36 iconic decanate images (armed, serpent, quadruped, bird, fetters, fire) used for Lagna nature, Yatra & Prashna.",
    "nashta_jataka_bj26": "Varahamihira Nashta Jataka (Brihat Jataka Ch. 26): Reconstructs unknown birth Ayana, Jupiter sign, Ritu, Tithi, Nakshatra & Lagna via Prasna Lagna and Rasi/Graha Gunakara multipliers.",
    "indu_lagna_raman": "Indu Lagna / Special Dhana Lagna (B.V. Raman HTJ Vol. 1 Ch. 5): Sums Kalas of 9th lords from Lagna & Moon mod 12 counted from Moon; benefics/Kendras from Indu Lagna time wealth.",
    "nakshatra_parivartana": "Subtle Nakshatra Parivartana (B.V. Raman HTJ Vol. 1 Ch. 6): Two planets occupying each other's lunar mansions (e.g., Jupiter in Pushya & Saturn in Vishakha) form a subtle wealth/fortune exchange.",
    "house_timing_5factor": "5-Factor House Timing Map (B.V. Raman HTJ Vol. 1 & 2, H1–H12): Identifies exact Dasa/Bhukti planets activating any house via lord, occupants, house aspects, lord aspects, lord conjunctions, Chandra-lord & Karaka.",
    "dosha_units_raman2": "Quantitative Kuja & Malefic Dosha Units (B.V. Raman HTJ Vol. 2 Ch. XI p. 64): Scores Mars, Saturn, Rahu, Ketu & Sun in H7/8 vs H2/4/12 by dignity with classical exceptions and 25% matching tolerance.",
    "chidra_grahas_raman2": "7 Chidra Grahas & Maraka Power Units (B.V. Raman HTJ Vol. 2 Ch. XII): Identifies 64th Navamsa from Moon, 22nd Drekkana lord & quantitative Maraka units across Rasi/Navamsa Lagna & Moon.",
    "bhavartha_h12_fortune": "Bhavartha Ratnakara H12 Karaka Fortune (B.V. Raman HTJ Vol. 2 Ch. XVI p. 422): A natural Karaka placed in the 12th house confers unexpected fortune in the house it signifies (e.g., Moon in H12 -> fortunate mother).",
}


TAB_GUIDES = {
    "overview": {
        "title": "How to Read This Overview (10-Second Guide)",
        "summary": (
            "Start with the three charts side-by-side: D-1 (Rasi) is your overall life blueprint, "
            "D-9 (Navamsa) shows inner planetary strength & marriage/dharma, and D-10 (Dasamsa) focuses on career & achievements."
        ),
        "bullets": [
            "North Indian (Diamond): Houses are FIXED (House 1 is always the top center diamond, counting counter-clockwise). The small brown numbers inside each box are Zodiac Signs (1=Aries ... 12=Pisces).",
            "South Indian (Square): Signs are FIXED (Aries is always top row, 2nd box from left, counting clockwise). The highlighted box with a diagonal corner line is your Lagna (House 1).",
            "Planetary Table: Scan the Dignity badge (green/teal = strong & comfortable; amber/red = challenged) and Flags (Vargottama = extra stable, Retro = strong inward focus, Combust = close to Sun).",
        ],
    },
    "vargas": {
        "title": "What Are the 16 Divisional Charts (Shodashavarga)?",
        "summary": (
            "Think of Divisional Charts as magnifying glasses zoomed into one specific slice of life. "
            "Even if a planet looks average in the main D-1 chart, its strength in D-9 or D-10 reveals how well it delivers in marriage or career."
        ),
        "bullets": [
            "Most-used charts for beginners: D-1 (Overall Life), D-9 (Marriage, Dharma & true planetary strength), D-10 (Career & Status), D-7 (Children), D-24 (Education).",
            "Use the search box on the right to jump straight to a chart (for example, type 'D-10' or 'Navamsa').",
        ],
    },
    "strength": {
        "title": "How to Read Shadbala & Vimsopaka Strengths",
        "summary": (
            "Shadbala measures a planet's 'engine horsepower' across 6 dimensions (Position, Direction, Time, Motion, Natural brightness, and Aspects). "
            "Strength doesn't tell you whether a planet is good or bad—it tells you how strongly it can deliver its results."
        ),
        "bullets": [
            "Strength Ratio >= 1.00x (Green 'Strong' badge): The planet meets or exceeds Sage Parasara's minimum requirement and delivers results reliably.",
            "Strength Ratio < 1.00x (Amber 'Below Min'): That planet's themes may take extra patience, skill-building, or support from stronger planets.",
            "Vimsopaka (/20): Shows consistency across all 16 divisional charts. Scores above 14/20 signify deep multi-layered support.",
        ],
    },
    "ashtakavarga": {
        "title": "How to Read Ashtakavarga (SAV & BAV Points)",
        "summary": (
            "Ashtakavarga is a clean 337-point scoreboard showing where life flows effortlessly vs. where effort is needed. "
            "Look at the 12 colored House Chips across the top first."
        ),
        "bullets": [
            "Green (30+ Bindus): High-energy, prosperous house—areas of life that naturally thrive and cushion tough transits.",
            "Yellow (25–29 Bindus): Balanced, steady house—delivers solid results proportional to your effort.",
            "Red (<25 Bindus): Sensitive house—requires conscious care, planning, and patience.",
            "In the table below, any planet's individual BAV score of 5 or higher in a sign highlights favorable natal or transit territory.",
        ],
    },
    "dasas": {
        "title": "Understanding Dasas (Your Life Chapters & Timing)",
        "summary": (
            "A birth chart shows WHAT is promised; Dasas show WHEN those promises unfold. "
            "You are always living through one major chapter (Mahadasa) and one active sub-chapter (Antardasa)."
        ),
        "bullets": [
            "Vimshottari (120 years): The primary Vedic timeline—click any Mahadasa bar to expand its sub-periods (the currently active chapter is open and highlighted in gold).",
            "Ashtottari (108 years): Classical conditional Dasa checked automatically against BPHS Ch. 46 rules.",
            "Yogini (36 years) & Chara Dasa (Sign-based): Complementary timelines that cross-confirm major life milestones.",
        ],
    },
    "yogas": {
        "title": "How to Read Yogas & Kuja Dosha Without Confusion",
        "summary": (
            "A 'Yoga' simply means a notable planetary combination formed by signs, houses, conjunctions, or mutual aspects. "
            "Yogas shine brightest during the Dasa (time period) of the planets involved."
        ),
        "bullets": [
            "Green/Blue badges (Raja, Dhana, Mahapurusha, Lunar/Solar Yogas): Highlight natural talents, leadership, wealth potential, or resilience.",
            "Neechabhanga Raja Yoga: Shows a debilitated planet whose weakness is cancelled—often turning early struggle into major achievement.",
            "Kuja Dosha (Manglik): Classical Mars placement check that always includes B.V. Raman's cancellations—'Cancelled/Mild' or 'No Kuja Dosha' means no cause for alarm.",
        ],
    },
    "special": {
        "title": "What Are Chara Karakas, Arudha Padas & Special Lagnas?",
        "summary": (
            "These Parasari & Jaimini tools add high-resolution insight into your soul's purpose, public reputation, and relationship dynamics."
        ),
        "bullets": [
            "Chara Karakas: AK (Atmakaraka) is the 'King of the Chart' (soul lessons & core drive); AmK guides career; DK reflects partner qualities.",
            "Arudha Padas: While Lagna is who you truly are inside, AL (Arudha Lagna) shows how society perceives your status, and UL (Upapada) reflects marriage.",
            "Special Lagnas & Upagrahas: HL (Hora Lagna) relates to wealth, GL (Ghati Lagna) to authority, SL (Sree Lagna) to prosperity, and Gulika/Mandi mark sensitive karmic degrees.",
        ],
    },
    "interp": {
        "title": "How to Read the 12-House Judgment & Longevity",
        "summary": (
            "Following Dr. B.V. Raman's classical method, every one of the 12 houses is evaluated by combining three pillars: "
            "(1) the Sign & Planets inside the house, (2) where its Ruling Lord sits, and (3) its Ashtakavarga SAV score."
        ),
        "bullets": [
            "Functional Benefics & Yogakaraka: Planets whose house lordships actively support your specific Ascendant.",
            "Longevity & Marakas: Classical textbook indicators (Three Pairs, Pindayurdaya, Amsayurdaya, Naisargayurdaya) presented strictly for educational study—never deterministic.",
        ],
    },
    "transits": {
        "title": "How to Read Transits (Gochara) & Sade Sati",
        "summary": (
            "Transits compare where planets are in the sky on any chosen date against your birth Moon sign (Janma Rasi) and Ashtakavarga scores."
        ),
        "bullets": [
            "Favorable + No Vedha + High BAV (5+) + Kaksha Bindu (1): Strongest green light for that planet's themes.",
            "Sade Sati & Dhaiya Timeline: Shows Saturn's 100-year schedule across your Moon's 12th/1st/2nd (Sade Sati) and 4th/8th (Dhaiya) houses, including retrograde re-entries.",
            "Tara Bala & Latta: Quick daily lunar-star favorability check for the selected transit date.",
        ],
    },
    "varshaphal": {
        "title": "What Is Varshaphal (Tajaka Annual Solar Return)?",
        "summary": (
            "Each birthday, the Sun returns to the exact degree it held when you were born. The chart cast for that exact second acts as a 12-month weather map."
        ),
        "bullets": [
            "Varsheshwara (Year Lord) & Muntha: The planet with highest Panchavargeeya Bala among the 5 Panchadhikaris steers the year's tone, while Muntha's house shows where attention centers.",
            "Sahams & Tajaka Yogas: Applying Ithasala Yogas favor fruition; Mudda & Patyayini Dasas break the 12 months into short sub-chapters.",
        ],
    },
    "compatibility": {
        "title": "How to Use Ashtakoota Matching & Avakhada Chakra",
        "summary": (
            "Enter a partner's birth details below to compute the complete 36-point Ashtakoota compatibility breakdown, Nadi/Bhakoot cancellations, mutual Kuja Dosha balance, and Navamsa (D-9) alignment."
        ),
        "bullets": [
            "Scores of 18–23 are acceptable, 24–27 very good, and 28+ excellent—always weigh Bhakoot/Nadi cancellations and D-9 synastry before drawing conclusions.",
            "Avakhada & Tara Chakra below summarize your own birth Nakshatra attributes (Gana, Yoni, Nadi, Varna, Vashya, Paya, and naming syllable).",
        ],
    },
    "candid": {
        "title": "Genuine Astrologer Audit — Honest Strengths & Hard Truths (Zero Sugarcoating)",
        "summary": "A genuine Jyotishi never hides difficult placements. This tab lays out EVERY classical strength alongside EVERY challenging factor—Badhaka, Gandanta, Mrityu Bhaga, 22nd Drekkana/64th Navamsa, Balarishta/Antidotes, planetary conjunctions, and unfiltered 6-pillar life blind spots.",
        "bullets": [
            "Both Sides Shown Clearly: Green cards show real chart advantages; red/amber cards expose exact pitfalls, delays, and health/financial/relationship risks directly from BPHS, Phaladeepika, Brihat Jataka, PVR & B.V. Raman.",
            "Scroll to the bottom for the complete BPHS Ch. 3–4 & Phaladeepika Ch. 1–2, 14 Reference Tables for all 12 Signs and 9 Planets.",
        ],
    },
    "research": {
        "title": "Tier-1 Research & Data-Science Analytics (Monte Carlo Calibrated)",
        "summary": (
            "Combines four high-signal orthogonal research tools — H.R. Seshadri Iyer's Yogi/Zero-Rasi system, "
            "C.S. Patel's Pushkara Navamsas & 64th Navamsa, K.N. Rao's Double-Transit Marriage Scanner, and "
            "Monte Carlo population percentiles, Yoga rarity badges & the 2D Planetary Power Quadrant."
        ),
        "bullets": [
            "Start with the 4 Calibrated Multi-Book Ensemble Indices (0–100) and the 2D Planetary Power Quadrant to see your chart's true pillars in 10 seconds.",
            "Use Seshadri Iyer's Dagdha (Zero) Rasis to see why a strong planet might stall unless retrograde, and Pushkara Navamsas to spot nourished planets.",
            "Use K.N. Rao's Marriage Window Scanner to spot years where Saturn+Jupiter Double Transit, Vivah Saham, Vimshottari, and Chara Dasa converge.",
        ],
    },
    "classical": {
        "title": "Complete 7-Book Classical Library (All 207 Audited Chapters)",
        "summary": (
            "Explore every classical engine verified verbatim across all 7 foundational Jyotish books: "
            "BPHS Vols. 1–2, P.V.R. Narasimha Rao, Mantreswara's Phaladeepika, Varahamihira's Brihat Jataka, "
            "and Dr. B.V. Raman & G.D. Vasudev's How to Judge a Horoscope Vols. 1–2."
        ),
        "bullets": [
            "Use the Book Filter buttons at the top to view all 7 books together or isolate a single classical author.",
            "Use the Search box to jump straight to any rule (e.g., Indu Lagna, Chandrakriya, Sayanadi, Chidra Grahas, Vastu, Paradesa Saham).",
            "Expand any collapsible details panel to inspect full planetary tables, Dasa sequences, and chapter-level readings.",
        ],
    },
    "remedies": {
        "title": "Remedies (Upaya), 144 Bhava-Lord Effects, Muhurta & Rectification",
        "summary": (
            "Combines BPHS Ch. 24 house-lord placements, PVR Ch. 34 classical remedies (strictly filtering gemstones to functional benefics), daily Muhurta windows, and a Birth-Time Sensitivity table."
        ),
        "bullets": [
            "Birth-Time Rectification Table: Shows at a glance if a ±2 to ±10 minute uncertainty in your birth clock flips your D-9, D-10, D-24, or D-60 Ascendant.",
            "Daily Muhurta: Pick any date to see Rahu Kalam, Yamagandam, Abhijit Muhurta, and all 8 daytime Choghadiya slots.",
        ],
    },
}


HOUSE_QUICK_GUIDE = [
    {"house": 1,  "title": "Self & Vitality",        "short": "Appearance, personality, health, life direction"},
    {"house": 2,  "title": "Wealth & Family",        "short": "Savings, speech, food, early family values"},
    {"house": 3,  "title": "Courage & Skills",       "short": "Initiative, communication, siblings, short trips"},
    {"house": 4,  "title": "Home & Inner Peace",     "short": "Mother, property, vehicles, emotional roots"},
    {"house": 5,  "title": "Creativity & Children",  "short": "Intelligence, romance, children, past-life merit"},
    {"house": 6,  "title": "Work & Resilience",      "short": "Daily routine, service, health habits, competition"},
    {"house": 7,  "title": "Marriage & Partners",    "short": "Spouse, business partnerships, public dealings"},
    {"house": 8,  "title": "Transformation",         "short": "Deep change, research, occult, shared resources"},
    {"house": 9,  "title": "Fortune & Wisdom",       "short": "Father, mentors, higher learning, dharma, travel"},
    {"house": 10, "title": "Career & Reputation",    "short": "Profession, authority, achievements, public role"},
    {"house": 11, "title": "Gains & Networks",       "short": "Income growth, friends, elder siblings, ambitions"},
    {"house": 12, "title": "Rest & Liberation",      "short": "Foreign lands, spirituality, expenses, solitude"},
]


GLOSSARY = [
    # Basics
    {"term": "Lagna (Ascendant)", "category": "Basics", "meaning": "The zodiac sign rising on the eastern horizon at birth. It defines House 1 and organizes all 12 houses of the horoscope.", "source": "BPHS Ch. 3"},
    {"term": "Rasi (Zodiac Sign)", "category": "Basics", "meaning": "One of the 12 equal 30-degree segments of the sidereal zodiac (Aries through Pisces).", "source": "BPHS Ch. 4"},
    {"term": "Bhava (House)", "category": "Basics", "meaning": "One of the 12 life arenas counted from Lagna (House 1 = Self, House 7 = Marriage, House 10 = Career, etc.).", "source": "BPHS Ch. 11"},
    {"term": "Janma Rasi (Moon Sign)", "category": "Basics", "meaning": "The sidereal sign occupied by the Moon at birth—governs emotional temperament, mind, and transit (Gochara) effects.", "source": "B.V. Raman Vol. 1"},
    {"term": "Nakshatra & Pada", "category": "Basics", "meaning": "One of 27 lunar stars (13°20' each), split into 4 Padas (3°20' each). Moon's birth Nakshatra determines your starting Vimshottari Dasa.", "source": "PVR Ch. 5"},
    {"term": "Ayanamsa (Lahiri)", "category": "Basics", "meaning": "The precession angle subtracted from Tropical (Western) longitudes to get Sidereal (Vedic/Nirayana) longitudes (~23°51' in 2000).", "source": "Indian Ephemeris"},
    {"term": "Panchanga", "category": "Basics", "meaning": "The 5 limbs of Vedic time at birth: Vara (weekday), Tithi (lunar phase), Nakshatra (star), Yoga (Sun+Moon), and Karana (half-tithi).", "source": "PVR Ch. 5"},
    {"term": "Kendra (Angles: 1, 4, 7, 10)", "category": "Basics", "meaning": "The 4 powerhouse pillar houses of action, visibility, and sustenance in a chart.", "source": "BPHS Ch. 7"},
    {"term": "Trikona (Trines: 1, 5, 9)", "category": "Basics", "meaning": "The 3 most auspicious houses of luck (Bhagya), dharma, creativity, and natural grace.", "source": "BPHS Ch. 7"},
    {"term": "Dusthana (Houses 6, 8, 12)", "category": "Basics", "meaning": "Challenging houses governing obstacles, transformation, service, and letting go—yet capable of Vipareeta Raja Yoga.", "source": "Phaladeepika Ch. 6"},
    {"term": "Upachaya (Houses 3, 6, 10, 11)", "category": "Basics", "meaning": "'Houses of growth' whose results steadily improve with age, persistence, and experience.", "source": "BPHS Ch. 7"},

    # Charts
    {"term": "D-1 (Rasi Chart)", "category": "Charts", "meaning": "The primary birth chart showing physical life, overall personality, and broad destiny.", "source": "BPHS Ch. 6"},
    {"term": "D-9 (Navamsa Chart)", "category": "Charts", "meaning": "The 1/9th harmonic chart—essential for judging marriage, dharma, and the hidden inner strength of every planet.", "source": "BPHS Ch. 6"},
    {"term": "D-10 (Dasamsa Chart)", "category": "Charts", "meaning": "The 1/10th divisional chart zoomed specifically into career, profession, status, and public impact.", "source": "PVR Ch. 6"},
    {"term": "D-60 (Shashtiamsa)", "category": "Charts", "meaning": "The finest 1/60th chart (0°30' slices) revealing deep past-life karma (Poorva Punya) and subtle differentiation.", "source": "BPHS Ch. 6"},
    {"term": "Vargottama", "category": "Charts", "meaning": "A planet placed in the exact same sign in both D-1 (Rasi) and D-9 (Navamsa), granting remarkable stability and resilience.", "source": "Phaladeepika Ch. 3"},
    {"term": "North vs. South Indian Chart", "category": "Charts", "meaning": "Two visual styles showing identical astronomical data: North Indian keeps Houses fixed (H1 = top diamond); South Indian keeps Signs fixed (Aries = top-left #2).", "source": "PVR Ch. 3"},

    # Strengths
    {"term": "Exalted (Uchcha) & Debilitated (Neecha)", "category": "Strengths", "meaning": "Every planet has one peak sign of maximum ease (Exaltation) and its opposite sign of maximum challenge (Debilitation).", "source": "BPHS Ch. 3"},
    {"term": "Moolatrikona & Own Sign", "category": "Strengths", "meaning": "Moolatrikona is a planet's 'office' (duty & focus); Own Sign (Swakshetra) is its 'home' (comfort & reliability).", "source": "BPHS Ch. 3 v.51-54"},
    {"term": "Shadbala (6-Fold Strength)", "category": "Strengths", "meaning": "Comprehensive quantitative strength in Virupas/Rupas across Sthana, Dig, Kala, Chesta, Naisargika, and Drig Balas.", "source": "BPHS Ch. 27"},
    {"term": "Vimsopaka Bala", "category": "Strengths", "meaning": "A 20-point strength score measuring how well-placed a planet is across 6, 7, 10, or all 16 divisional charts.", "source": "BPHS Ch. 7"},
    {"term": "Ashtakavarga (BAV & SAV)", "category": "Strengths", "meaning": "Point-based strength grid (SAV total always = 337). Houses with 30+ SAV points flourish; <25 need extra care.", "source": "BPHS Ch. 66-72"},
    {"term": "Avasthas (Baladi & Deeptadi)", "category": "Strengths", "meaning": "Planetary states of age (Bala..Mrita) and mood (Deepta, Swastha, Pramudita, Vikala, Kopa, etc.) showing how freely a planet expresses.", "source": "BPHS Ch. 45"},
    {"term": "Combust (Astangata / Kopa)", "category": "Strengths", "meaning": "When a planet sits too close to the Sun's orb, causing its outward significations to feel pressurized or overshadowed.", "source": "BPHS Ch. 45"},
    {"term": "Retrograde (Vakra)", "category": "Strengths", "meaning": "Apparent backward motion of Mars–Saturn (part of the 8 BPHS Ch. 27 Gati states: Vakra, Anuvakra, Vikala/Stationary, Mandatara, Manda, Sama, Chara, Atichara). Produces high continuous Chesta Bala (~38–60V peaking at opposition/inferior conjunction), exempts from Satrukshetra Harana (BPHS Ch. 43), and creates deep internalized drive.", "source": "BPHS Ch. 27 & 43"},
    {"term": "Graha Yuddha (Planetary War)", "category": "Strengths", "meaning": "When two starry planets (Mars–Saturn) lie within 1° longitude, transferring Shadbala difference from loser to winner.", "source": "BPHS Ch. 27 v.20"},
    {"term": "Functional Benefic / Yogakaraka", "category": "Strengths", "meaning": "Planets that work FOR your specific Lagna by ruling Trines (1,5,9). A Yogakaraka rules both a Kendra and a Trikona (star player of the chart).", "source": "BPHS Ch. 34"},

    # Dasas
    {"term": "Mahadasa & Antardasa", "category": "Dasas", "meaning": "Mahadasa is a major multi-year life chapter; Antardasa (Bhukti) is the active sub-chapter coloring events right now.", "source": "BPHS Ch. 46"},
    {"term": "Vimshottari Dasa (120y)", "category": "Dasas", "meaning": "The universal 120-year Nakshatra Dasa sequence (Ke 7, Ve 20, Su 6, Mo 10, Ma 7, Ra 18, Ju 16, Sa 19, Me 17).", "source": "BPHS Ch. 46"},
    {"term": "Ashtottari Dasa (108y)", "category": "Dasas", "meaning": "8-planet 108-year Dasa (omits Ketu) starting from Ardra, applicable under specific Rahu or Paksha/day-night birth rules.", "source": "PVR Ch. 17"},
    {"term": "Yogini Dasa (36y)", "category": "Dasas", "meaning": "Fast 36-year repeating cycle of 8 Yoginis (Mangala through Sankata) useful for quick trend verification.", "source": "BPHS Ch. 46"},
    {"term": "Chara Dasa (Rasi Dasa)", "category": "Dasas", "meaning": "Sign-based timeline whose durations (1–12 yrs) depend on how far each sign's lord sits from its sign.", "source": "BPHS Ch. 46"},

    # Yogas
    {"term": "Raja Yoga & Dhana Yoga", "category": "Yogas", "meaning": "Raja Yoga links Kendra & Trikona lords for status/rise; Dhana Yoga links wealth-house lords (1, 2, 5, 9, 11) for prosperity.", "source": "BPHS Ch. 41"},
    {"term": "Pancha Mahapurusha Yogas", "category": "Yogas", "meaning": "5 great-person yogas (Ruchaka, Bhadra, Hamsa, Malavya, Sasa) formed when Mars, Mercury, Jupiter, Venus, or Saturn is exalted/own in a Kendra.", "source": "Phaladeepika Ch. 6"},
    {"term": "Gajakesari Yoga", "category": "Yogas", "meaning": "Jupiter in a Kendra (1, 4, 7, 10) from the Moon—bestows wisdom, good reputation, and enduring support.", "source": "Phaladeepika Ch. 6"},
    {"term": "Neechabhanga Raja Yoga", "category": "Yogas", "meaning": "Cancellation of a planet's debilitation through Kendra/aspect/Navamsa support—often turning early hurdles into notable rise.", "source": "Phaladeepika Ch. 7"},
    {"term": "Parivartana Yoga", "category": "Yogas", "meaning": "Mutual sign exchange between two planets (each sits in the other's sign), creating an inseparable link between their two houses.", "source": "Phaladeepika Ch. 6"},
    {"term": "Kuja Dosha (Manglik)", "category": "Yogas", "meaning": "Mars in Houses 1, 2, 4, 7, 8, or 12 from Lagna/Moon/Venus—frequently cancelled by own/exalted sign, Leo/Aquarius, or Jupiter/Moon support.", "source": "B.V. Raman Vol. 2"},

    # Special Points
    {"term": "Atmakaraka (AK) & Chara Karakas", "category": "Special Points", "meaning": "The planet with the highest degree in its sign is the Atmakaraka (soul indicator), followed by AmK (career) down to DK (spouse).", "source": "BPHS Ch. 32"},
    {"term": "Arudha Lagna (AL) & Upapada (UL)", "category": "Special Points", "meaning": "AL shows worldly image and material status; UL (A12) shows marriage and partner commitment.", "source": "BPHS Ch. 29-30"},
    {"term": "Argala & Virodhargala", "category": "Special Points", "meaning": "Planetary interventions from the 2nd, 4th, 11th, and 5th houses (and their obstructions from 12th, 10th, 3rd, and 9th).", "source": "PVR Ch. 10"},
    {"term": "Gulika & Mandi", "category": "Special Points", "meaning": "Time-based Upagrahas (Kalavelas) linked to Saturn's 1/8th segment of day or night, marking sensitive karmic points.", "source": "BPHS Ch. 3"},
    {"term": "Three-Pairs Longevity & Pindayurdaya", "category": "Special Points", "meaning": "Classical longevity frameworks (Alpayu / Madhyayu / Purnayu with BPHS Ch. 43 v.40 Moon H1/H7 tie-breaker and Brihat Jataka Haranas) for educational chart analysis.", "source": "BPHS Ch. 43 / PVR Ch. 14"},
    {"term": "Sayanadi Avasthas (12 States)", "category": "Strengths", "meaning": "Mathematical 12-state activity cycle (Sayana through Nidra) with Drishti/Cheshta/Vicheshta sub-states computed from Nakshatra, Navamsa, birth ghati, Lagna, and name Anka.", "source": "BPHS Vol. 1 Ch. 45"},
    {"term": "Planetary Rays (Graha Rasmis)", "category": "Strengths", "meaning": "Total luminosity rays of Sun through Saturn adjusted by dignity multipliers (x3 Exalted down to x2/5 Great Enemy) to gauge overall worldly rise.", "source": "BPHS Vol. 2 Ch. 73"},
    {"term": "Shodhya Pinda Transit Trigger", "category": "Strengths", "meaning": "Multiplying BAV rekhas in a significator house by Yoga Pinda (mod 27 / mod 12) identifies sensitive Nakshatra and Rasi trines for Saturn transits.", "source": "BPHS Vol. 2 Ch. 70"},
    {"term": "5-Level Vimshottari (to Prana Dasa)", "category": "Dasas", "meaning": "Complete nested Vimshottari hierarchy: Mahadasa -> Antardasa -> Pratyantar -> Sookshmantar -> Prana Dasa (each = parent x planet_years / 120).", "source": "BPHS Vol. 2 Ch. 61-63"},
    {"term": "Kalachakra Dasa (Deha, Jeeva & Gatis)", "category": "Dasas", "meaning": "Paramayush Navamsa-based Rasi Dasa with Deha (body) & Jeeva (soul) signs, 10 Savya-1 stars (incl. Revati), and Manduki/Simhavalokana/Markati leaps.", "source": "BPHS Vol. 2 Ch. 46, 64-65"},
    {"term": "Extended BPHS Ch. 46 Dasas", "category": "Dasas", "meaning": "Kala, Chakra, Brahma Graha & Sthira, Yogardha, Karaka, Mandooka, Trikona, Lagnadi Rasi, Sandhya/Pachaka, and Tara Dasas.", "source": "BPHS Vol. 2 Ch. 46"},
    {"term": "Sudarshana Chakra (3-Ring Chart)", "category": "Charts", "meaning": "Simultaneous Lagna, Moon, and Sun house overlay with Saptavarga polarity shift; applies fully when Lagna, Moon, and Sun occupy 3 distinct signs.", "source": "BPHS Vol. 2 Ch. 74"},
    {"term": "Five Elements & Three Gunas", "category": "Basics", "meaning": "Classifies innate temperament by dominant Shadbala planet into Fire/Earth/Ether/Water/Air and Sattwa (Uttama), Rajas (Madhyama), Tamas (Adhama), or Balanced (Udaseena).", "source": "BPHS Vol. 2 Ch. 76-77"},
    {"term": "Pravrajya (Asceticism) Yogas", "category": "Yogas", "meaning": "Renunciation combinations (4+ strong planets in one sign, Moon-Saturn links, unaspected Saturn in H9) with combustion and planetary-war checks.", "source": "BPHS Vol. 2 Ch. 79"},
    {"term": "Paraspara Yogakarakas", "category": "Yogas", "meaning": "Two planets in mutual Kendras (1/4/7/10) both holding Exaltation, Own, Moolatrikona, or Friendly dignity, acting as mutual co-workers.", "source": "BPHS Vol. 1 Ch. 32"},
    {"term": "Visha Kanya & Stri Jataka", "category": "Special Points", "meaning": "Classical female horoscopy indicators (D-30 Trimsamsa matrix, 7th-lord spouse traits, Visha Kanya + v.46 benefic-in-7th cancellation, and BPHS H12/4/7/8 Manglik).", "source": "BPHS Vol. 2 Ch. 80"},
    {"term": "Lost Horoscopy (Nashta Jataka)", "category": "Special Points", "meaning": "Reconstructs unknown birth year, Ayana, Ritu (season), and month from Prasna Lagna D-12 (Jupiter sign), Hora, and Drekkana lord.", "source": "BPHS Vol. 2 Ch. 78"},
    {"term": "Shapa Yogas (Past-Life Curses)", "category": "Yogas", "meaning": "8 classical progeny-obstacle signatures (Serpent, Father, Mother, Brother, Uncle, Brahmin, Spouse, Departed Soul) paired with prescribed remedial rites.", "source": "BPHS Vol. 2 Ch. 83"},
    {"term": "Graha Shanti (Ch. 84 Mantra Counts)", "category": "Strengths", "meaning": "Verbatim Vedic Japa counts (Sun 7k, Moon 11k, Mars 11k, Merc 9k, Jup 19k, Ven 16k, Sat 23k, Rahu 18k, Ketu 17k), idol metals, Samidha woods & charities.", "source": "BPHS Vol. 2 Ch. 84"},
    {"term": "Abhukta Moola & 3-Fold Gandanta", "category": "Special Points", "meaning": "Strict Tithi (2 gh), Nakshatra (2 gh), and Lagna (0.5 gh) junctions plus Abhukta Moola (last 6 gh Jyestha / first 8 gh Moola) and Krishna Chaturdashi 6-part rules.", "source": "BPHS Vol. 2 Ch. 85-94"},
    {"term": "Extended Vargas (D-5, D-6, D-8, D-11)", "category": "Charts", "meaning": "4 Jaimini/Tajaka divisional charts completing the 20-Varga set: Panchamsa (fame), Shashthamsa (health), Ashtamsa (sudden events), and Rudramsa (destruction/gains).", "source": "PVR Ch. 6"},
    {"term": "Paaka Lagna & Family-Member Lagnas", "category": "Charts", "meaning": "Paaka Lagna (Lagna lord's sign) reflects physical self; divisional house-lord signs in D-3 (siblings), D-7 (children), and D-12 (parents) map family members.", "source": "PVR Ch. 7 & 13"},
    {"term": "Rudra, Trishoola & Maheswara", "category": "Special Points", "meaning": "Rudra (stronger Table-32 8th lord from Lagna/7th) and its 3 Trishoola trines mark longevity vulnerabilities; Maheswara (8th lord from AK with 3 exceptions) shows liberation.", "source": "PVR Ch. 14.3"},
    {"term": "Tapaswi Yoga", "category": "Yogas", "meaning": "Saturn, Ketu, and Venus linked by conjunction/aspect, indicating intense single-minded tapas, spiritual austerity, or breakthrough research.", "source": "PVR Ch. 13.5"},
    {"term": "Varga Narayana & Lagna Kendradi Rasi Dasa", "category": "Dasas", "meaning": "Divisional Narayana Dasas (D-4/D-9/D-10) and Lakshmi-ruled Lagna Kendradi Rasi Dasa for timing domain-specific breakthroughs.", "source": "PVR Ch. 18.5 & 19"},
    {"term": "Niryaana Shoola & Relative Shoola Dasas", "category": "Dasas", "meaning": "Praana-motion Niryaana Shoola Dasa (2nd/8th, 7/8/9y) and Pitri/Matri/Bhratri/Putra/Dara Shoola Dasas for longevity & family timing.", "source": "PVR Ch. 22 & 23.5"},
    {"term": "Sarvatobhadra Chakra & Murthi Nirnaya", "category": "Special Points", "meaning": "9x9 28-star Vedha grid (with Karma/Dhana Tithis), Swarna/Rajata/Taamra/Loha ingress Murthis, 11 Special Taras, and Nakshatra aspects.", "source": "PVR Ch. 26"},
    {"term": "36 Tajaka Sahams & 16 Tajaka Yogas", "category": "Yogas", "meaning": "Complete Varshaphal toolkit: Dwadasavargeeya Bala, all 36 Sahams, all 16 Tajaka Yogas (Ithasala..Durupha), Maasa/60h returns, and Varsha Narayana Dasa.", "source": "PVR Ch. 27-30"},
    {"term": "Upapada Fasting & Ceremony Muhurtas", "category": "Basics", "meaning": "Weekday fasting by UL/A10 lords, Purushartha finger mapping, Mundane house meanings, and Table 79 electional ceremony guidelines.", "source": "PVR Ch. 34-36"},
    {"term": "Chandrakriya / Chandra Avastha / Chandravela", "category": "Special Points", "meaning": "60-part, 12-part, and 36-part subdivisions of Moon's Nakshatra indicating subtle karmic states for natal, Prashna, and Muhurta charts.", "source": "Phaladeepika Ch. 4"},
    {"term": "Beeja & Kshetra Sphuta (Santhana Tithi)", "category": "Special Points", "meaning": "Progeny vitality longitudes (Sun+Venus+Jupiter for male; Moon+Mars+Jupiter for female) and 5*(Moon-Sun) Santhana Tithi with Chidra Tithi remedies.", "source": "Phaladeepika Ch. 12"},
    {"term": "Arohini / Avarohini Dasas & Ch. 24 AV Formulas", "category": "Dasas", "meaning": "Ascending vs. descending Dasa strength, 4th-Sat/5th-Mars-Rahu/6th-Jup sequence cautions, SAV prosperity ratio (H11>H10, H12<H11, H1>H12), and Ashtakavarga Ayurdaya.", "source": "Phaladeepika Ch. 20 & 24"},
    {"term": "Saptashalaka Chakra & Pravrajya Yogas", "category": "Yogas", "meaning": "28-star Saptashalaka orthogonal Vedha pairs, transit decanate windows, and Mantreswara's 7-planet renunciation/asceticism orders.", "source": "Phaladeepika Ch. 26 & 27"},
    {"term": "Satyacharya Amsayurdaya & Varahamihira Dasa", "category": "Dasas", "meaning": "Navamsa-based longevity (max single 3x/2x multiplier) and Ayurdaya Dasa with 1:1/2:1/3:1/7:1/4 Antardasa house ratios.", "source": "Brihat Jataka Ch. 7 & 8"},
    {"term": "36 Drekkana Swarupas & SAV Vastu Directions", "category": "Special Points", "meaning": "All 36 Varahamihira decanate images, 3-section life SAV sums (Pi-Ge / Cn-Li / Sc-Aq), and max-trikona BAV room directions.", "source": "Brihat Jataka Ch. 9 & 27"},
    {"term": "Indu Lagna Wealth & Nakshatra Parivartana", "category": "Yogas", "meaning": "Special Dhana Lagna wealth grading (9th-lord Kalas from Lagna & Moon) and subtle constellation-lord exchange between two planets.", "source": "B.V. Raman HTJ Vol. 1 Ch. 5-6"},
    {"term": "3-Tier Marakas & 5-Factor House Timing", "category": "Dasas", "meaning": "Dr. B.V. Raman's Primary/Secondary/Tertiary Maraka ranking and 5-factor house-activation Dasa/Bhukti selector across all 12 houses plus Ayurvedic Tridosha screening.", "source": "B.V. Raman HTJ Vol. 1 & 2"},
    {"term": "Quantitative Kuja Dosha Units & 7 Chidra Grahas", "category": "Special Points", "meaning": "Dignity-weighted Kuja/Malefic Dosha scoring with 25% match tolerance, 7 Chidra Grahas (incl. 64th Navamsa from Moon), Paradesa/Jalapathana Sahams, and 3-case vocational determinant.", "source": "B.V. Raman HTJ Vol. 2 Ch. XI-XVI"},
]


def build_personalized_walkthrough(chart_dict: dict) -> dict:
    """
    Generate a 4-step plain-English walkthrough tailored to the active chart so
    anyone opening the app immediately understands what their chart is saying.
    """
    meta = chart_dict["meta"]
    asc = chart_dict["ascendant"]
    planets = chart_dict["planets"]
    panch = chart_dict["panchanga"]
    shadbala = chart_dict["shadbala"]
    ashtaka = chart_dict["ashtakavarga"]
    yogas = chart_dict["yogas"]
    run_dasa = chart_dict["running_dasa"]
    karakas = chart_dict["chara_karakas"]
    interp = chart_dict["interpretations"]

    asc_sign = asc["sign"]
    asc_lord = asc["sign_lord"]
    asc_lord_h = planets[asc_lord]["house"]
    asc_lord_s = planets[asc_lord]["sign"]
    asc_lord_dig = planets[asc_lord]["dignity"]

    moon_s = planets["Moon"]["sign"]
    moon_h = planets["Moon"]["house"]
    nak_name = panch["nakshatra"]["name"]
    nak_pada = panch["nakshatra"]["pada"]
    nak_lord = panch["nakshatra"]["lord"]

    strongest_p = interp["strongest_planet"]
    strongest_r = shadbala[strongest_p]["strength_ratio"]
    ak_planet = karakas[0]["planet"] if karakas else "Sun"
    ak_sign = karakas[0]["sign"] if karakas else ""

    # Top 3 SAV houses
    sav_sorted = sorted(ashtaka["sav_by_house"].items(), key=lambda kv: kv[1], reverse=True)
    top_houses = [f"H{h} ({HOUSE_INFO[h][0].split()[0]}: {pts} pts)" for h, pts in sav_sorted[:3]]
    low_house, low_pts = sav_sorted[-1]

    benefic_yogas = [y["name"] for y in yogas if y["nature"] == "Benefic"]
    top_yogas_str = ", ".join(benefic_yogas[:4]) if benefic_yogas else "steady foundational placements"

    md = run_dasa.get("mahadasa", "")
    ad = run_dasa.get("antardasa", "")
    if md in planets and ad in planets:
        md_h = planets[md]["house"]
        md_theme = HOUSE_INFO[md_h][1].split(",")[0:3]
        dasa_plain = (
            f"Right now ({run_dasa['date']}), you are in the {md} Major Chapter (Mahadasa: {run_dasa['mahadasa_period']}) "
            f"and {ad} Sub-Chapter (Antardasa: {run_dasa['antardasa_period']}). "
            f"Since {md} sits in House {md_h}, this phase puts a spotlight on {', '.join(t.strip().lower() for t in md_theme)}."
        )
    else:
        dasa_plain = interp.get("dasa_reading", "Check the Dasas tab to explore your full 120-year life timeline.")

    steps = [
        {
            "step": 1,
            "badge": "Core Blueprint",
            "title": f"Rising Sign (Lagna): {asc_sign}",
            "text": (
                f"{meta['name']}'s chart opens with {asc_sign} rising ({asc['formatted']}). "
                f"Its ruling planet is {asc_lord}, placed in House {asc_lord_h} ({asc_lord_s}, {asc_lord_dig}), "
                f"steering core life focus toward {HOUSE_INFO[asc_lord_h][0]} ({HOUSE_INFO[asc_lord_h][1].split(',')[0].lower()} & {HOUSE_INFO[asc_lord_h][1].split(',')[1].strip().lower()})."
            ),
        },
        {
            "step": 2,
            "badge": "Mind & Emotions",
            "title": f"Moon in {moon_s} • {nak_name} (Pada {nak_pada})",
            "text": (
                f"Your Moon sits in House {moon_h} ({moon_s}) in the star {nak_name} (ruled by {nak_lord}). "
                f"This shapes how you process feelings, make instincts-based decisions, and sets your starting Vimshottari Dasa cycle."
            ),
        },
        {
            "step": 3,
            "badge": "Strengths & Combos",
            "title": f"Powerhouse: {strongest_p} ({strongest_r:.2f}x) • Soul Planet (AK): {ak_planet}",
            "text": (
                f"{strongest_p} has the highest Shadbala strength ratio ({strongest_r:.2f}x minimum), while {ak_planet} ({ak_sign}) "
                f"acts as your Atmakaraka (deepest soul-growth driver). Notable combos detected: {top_yogas_str}."
                + (f" Planetary Rays (BPHS Ch. 73): {chart_dict['planetary_rays_bphs73']['total_rays']} rays."                   if chart_dict.get("planetary_rays_bphs73") else "")
                + (f" Dominant temperament (Ch. 76–77): {chart_dict['elements_gunas_bphs76_77']['dominant_element']} element, "                   f"{chart_dict['elements_gunas_bphs76_77']['dominant_guna']} Guna."                   if chart_dict.get("elements_gunas_bphs76_77") else "")
            ),
        },
        {
            "step": 4,
            "badge": "Right Now & Hotspots",
            "title": f"Active Chapter: {md} / {ad}" if ad else "Life Timeline & SAV Hotspots",
            "text": (
                f"{dasa_plain} Your strongest Ashtakavarga (SAV) life arenas are {', '.join(top_houses)}, "
                f"while House {low_house} ({low_pts} pts) benefits most from deliberate patience."
                + (f" Active Antardasa guidance (BPHS Ch. 52–60): {chart_dict['running_antardasa_bphs52_60']['verdict']}."                   if chart_dict.get("running_antardasa_bphs52_60") else "")
            ),
        },
    ]

    return {
        "headline": f"Plain-English Guide to {meta['name']}'s Horoscope",
        "subtitle": "New to Vedic astrology? Follow these 4 steps to understand the big picture before exploring the detailed tabs.",
        "steps": steps,
    }
