"""
Comprehensive Book-Backed Classical Prediction Engine for All 15 Tabs (v2.24.0).

Synthesizes verbatim predictive delineations from all 7 audited classical texts:
  1. Brihat Parashara Hora Shastra (BPHS Vols. 1 & 2)
  2. P.V.R. Narasimha Rao (Vedic Astrology: An Integrated Approach)
  3. Mantreswara's Phaladeepika
  4. Varahamihira's Brihat Jataka
  5. Dr. B.V. Raman & Gayatri Devi Vasudev (How to Judge a Horoscope Vols. 1 & 2)
"""

from .constants import (
    SIGNS, SIGN_LORDS, PLANETS_7, PLANETS_9, HOUSE_INFO,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_OWN_SIGNS,
)

LAGNA_DETAILED_PREDICTIONS = {
    0: {
        "mental": "Independent thinking, courageous, sensitive, enterprising, and quick to act; dislikes being dictated to (B.V. Raman HTJ1 Ch. 4).",
        "physical": "Middle stature, ruddy complexion, sharp sight, broad temples, well-set teeth, hot/pitta constitution, prone to head marks or fevers.",
        "general": "Lover of scientific and practical ideas with strong planning ability. Frank and ambitious, though quick-tempered and prone to extremes if Mars is afflicted.",
    },
    1: {
        "mental": "Steadfast, proud, ambitious, affectionate, and deeply loyal; can be stubborn or fixed once a conviction forms (B.V. Raman HTJ1 Ch. 4).",
        "physical": "Square sturdy build, attractive face, full forehead, large eyes, tendency toward corpulence with age, magnetic bearing.",
        "general": "Self-reliant with remarkable physical and mental endurance. Loves beauty, music, luxury, and putting ideas into concrete practice; watch nervous strain after 50.",
    },
    2: {
        "mental": "Ingenious, quick-witted, vivacious, fond of reading and writing; mentally active and adaptable, though occasionally restless or wavering (B.V. Raman HTJ1 Ch. 4).",
        "physical": "Tall, straight, agile frame, clear expressive eyes, active gestures, nervous-system sensitivity.",
        "general": "Inherent conversational, literary, commercial, and technical talent. Thrives in fast-moving, communication-rich careers; guard against nervous exhaustion.",
    },
    3: {
        "mental": "Highly sensitive, intuitive, perceptive, inquisitive, and emotionally deep; deeply attached to family, roots, and justice (B.V. Raman HTJ1 Ch. 4).",
        "physical": "Medium build, full expressive face, fair complexion, wide chest, watery/kapha constitution.",
        "general": "Bright, industrious, and frugal with strong psychic receptivity and adaptability. Thrives in public-facing, nurturing, or fluctuating enterprises.",
    },
    4: {
        "mental": "Dignified, warm-hearted, ambitious, forgiving, and unimpulsive; appreciates art, literature, music, and philosophy (B.V. Raman HTJ1 Ch. 4).",
        "physical": "Magnetic presence, broad shoulders, oval thoughtful countenance, strong upper body, bilious/pitta constitution.",
        "general": "Sincere in affection, tolerant yet principled in faith, and voracious in learning. Forgives easily; guard against office politics or misunderstood pride.",
    },
    5: {
        "mental": "Methodical, analytical, discriminating, ingenious, and fond of learning and fine arts; shows early intellectual maturity (B.V. Raman HTJ1 Ch. 4).",
        "physical": "Medium well-proportioned build, prominent forehead and chest, youthful appearance, sensitive nerves and digestion.",
        "general": "Prudent, economical, diplomatic, and shrewd. Excels in physical sciences, writing, accounting, analysis, and organized leadership; cultivate self-confidence.",
    },
    6: {
        "mental": "Idealistic, quick-witted, forceful, and deeply drawn to justice, peace, harmony, and aesthetic refinement (B.V. Raman HTJ1 Ch. 4).",
        "physical": "Fair complexion, balanced youthful features, handsome appearance, medium stature, phlegmatic-airy balance.",
        "general": "Keen observer of human nature with foresight and persuasive charm. Naturally influential in law, diplomacy, public leadership, arts, and reform.",
    },
    7: {
        "mental": "Intense, penetrating, subtle, resourceful, and hard to sway; strong aptitude for research, strategy, and occult inquiry (B.V. Raman HTJ1 Ch. 4).",
        "physical": "Forceful magnetic bearing, prominent brows, well-formed bones, curly hair, hot/pitta constitution.",
        "general": "Generous yet protective of personal views, fond of challenge, music, and fine arts. Strong conversational and investigative power; guard against brusqueness.",
    },
    8: {
        "mental": "Philosophical, humane, enterprising, honest, and conventional in dharma; loves higher wisdom and hates hypocrisy (B.V. Raman HTJ1 Ch. 4).",
        "physical": "Full dignified stature, almond eyes, pleasant smile, phlegmatic-fiery vitality; watch lungs and joints in later years.",
        "general": "Sympathetic, business-like, prompt, and endowed with foresight. Disciplined in habits and straightforward in dealings; sometimes misunderstood for blunt honesty.",
    },
    9: {
        "mental": "Stoical, self-willed, persevering, strategic, and deeply determined; sympathetic and philanthropic once secure (B.V. Raman HTJ1 Ch. 4).",
        "physical": "Lean, tall, bony frame, prominent features, enduring stamina, earthy-vata constitution.",
        "general": "Exceptional perseverance and adaptability to circumstances. High aspirations and industriousness; practice flexibility in domestic life and measured speech.",
    },
    10: {
        "mental": "Philosophical, humanitarian, intelligent, retentive memory, reserved yet deeply sympathetic and eager to uplift others (B.V. Raman HTJ1 Ch. 4).",
        "physical": "Tall, elegant, handsome countenance, broad cheeks and temples; watch chest or colic sensitivity.",
        "general": "Natural teacher, writer, thinker, and specialist in scientific or occult disciplines. Quick to befriend and devoted to partner; humanitarian ideals may be misunderstood.",
    },
    11: {
        "mental": "Psychically receptive, compassionate, devout, principled, and drawn to history, scriptures, and deeper truths (B.V. Raman HTJ1 Ch. 4).",
        "physical": "Fair, medium stature tending toward softness, expressive piscean eyes, watery/kapha temperament.",
        "general": "Just and truthful in dealings, frugal yet dignified, fond of antiquarian and spiritual wisdom. Cultivate steady self-confidence to realize lofty ambitions.",
    },
}

MOON_IN_SIGN_PREDICTIONS = {
    0:  "Moon in Aries (Brihat Jataka Ch. 17): Active, bold, quick-minded, fond of travel, leadership, and decisive action; warm-hearted though impulsive.",
    1:  "Moon in Taurus (Exalted — Brihat Jataka Ch. 17): Steadfast, charming, wealthy, liberal, patient, blessed with comforts, arts, and rising prosperity from mid-life.",
    2:  "Moon in Gemini (Brihat Jataka Ch. 17): Learned, witty, eloquent, skilled in sciences, arts, and communication; adaptable and intellectually curious.",
    3:  "Moon in Cancer (Own Sign — Brihat Jataka Ch. 17): Wise, intuitive, protective, fond of home, water, travel, and loyal friends; acquires property and public respect.",
    4:  "Moon in Leo (Brihat Jataka Ch. 17): Noble, proud, courageous, generous, broad-chested, loyal to mother, ambitious for authority and lasting reputation.",
    5:  "Moon in Virgo (Brihat Jataka Ch. 17): Modest, scholarly, sweet-spoken, skilled in scriptures, music, and analytical craft; truthful and discerning.",
    6:  "Moon in Libra (Brihat Jataka Ch. 17): Principled, diplomatic, respectful of elders and dharma, skilled in trade/negotiation, fond of fairness and beauty.",
    7:  "Moon in Scorpio (Debilitated — Brihat Jataka Ch. 17): Emotionally intense, shrewd, fearless, deeply perceptive; channels inner restlessness into research or resilience.",
    8:  "Moon in Sagittarius (Brihat Jataka Ch. 17): Virtuous, generous, poetic, fond of teaching, dharma, and charitable deeds; respected by leaders and scholars.",
    9:  "Moon in Capricorn (Brihat Jataka Ch. 17): Dutiful, practical, persistent, family-devoted, thrifty, steady climber who builds durable security through discipline.",
    10: "Moon in Aquarius (Brihat Jataka Ch. 17): Humanitarian, contemplative, skilled in arts/systems, charitable, original thinker with wide social empathy.",
    11: "Moon in Pisces (Brihat Jataka Ch. 17): Learned, graceful, intuitive, fond of sea/foreign trade, music, and spiritual depth; conquers rivals through wisdom.",
}

SUN_IN_SIGN_PREDICTIONS = {
    0:  "Sun in Aries (Exalted — Brihat Jataka Ch. 18): Famous, energetic, courageous, authoritative, skilled in leadership and enterprise.",
    1:  "Sun in Taurus (Brihat Jataka Ch. 18): Practical, fond of fine goods, music, perfumes, and comforts; steady worker who values material beauty.",
    2:  "Sun in Gemini (Brihat Jataka Ch. 18): Scholarly, articulate, skilled in astronomy, writing, commerce, and versatile intellectual pursuits.",
    3:  "Sun in Cancer (Brihat Jataka Ch. 18): Emotionally driven, independent, proud, capable of serving authority; thrives when balancing mood and ambition.",
    4:  "Sun in Leo (Own Sign — Brihat Jataka Ch. 18): Royal bearing, fearless, steadfast, respected commander/organizer with strong vitality and self-reliance.",
    5:  "Sun in Virgo (Brihat Jataka Ch. 18): Skilled in writing, mathematics, painting, and fine scholarship; refined speech and meticulous intellect.",
    6:  "Sun in Libra (Debilitated — Brihat Jataka Ch. 18): Diplomatic, traveler, trade-oriented; rises strongly when Neechabhanga or Kendra support is present.",
    7:  "Sun in Scorpio (Brihat Jataka Ch. 18): Bold, sharp-minded, adventurous, skilled in medicine, surgery, strategy, or technical domains.",
    8:  "Sun in Sagittarius (Brihat Jataka Ch. 18): Honored by righteous people, wealthy, dignified, skilled in law, medicine, teaching, and craftsmanship.",
    9:  "Sun in Capricorn (Brihat Jataka Ch. 18): Hard-working, pragmatic, resourceful, achieves gradual solid gains through perseverance and trade.",
    10: "Sun in Aquarius (Brihat Jataka Ch. 18): Humanitarian, unconventional, independent thinker; excels in group causes, reform, and technical innovation.",
    11: "Sun in Pisces (Brihat Jataka Ch. 18): Wealthy, intuitive, respected, drawn to water/foreign links, philanthropy, and spiritual leadership.",
}

PLANET_IN_HOUSE_PREDICTIONS = {
    "Sun": {
        1:  "Strong moral nature, ambition, vitality, optimism, and leadership; watch pitta/heat or eye strain if afflicted (HTJ1 Ch. 4).",
        2:  "Earns through industrious effort and authority; guard against blunt speech, tax/authority friction, or eye strain (HTJ1 Ch. 5).",
        3:  "Courageous, resourceful, enterprising, and victorious over rivals; one of the strongest placements for the Sun (HTJ1 Ch. 6).",
        4:  "Interest in philosophy, occult, and inheritance; restless mind or political hurdles if afflicted by Saturn/Mars (HTJ1 Ch. 7).",
        5:  "Sharp intellect, leadership, and independent spirit; watch heart/pitta balance and extra care in progeny matters (HTJ1 Ch. 8).",
        6:  "Strong administrative and political victory, conquers enemies and gains wealth; watch chronic heat/chest strain if afflicted (HTJ1 Ch. 9).",
        7:  "Independent partner, foreign inclinations, and travel; needs humility and patience in marriage to avoid ego clashes (HTJ2 Ch. 11).",
        8:  "Interest in hidden wealth, speculation, or longevity if exalted; protect eyes and vitality when afflicted (HTJ2 Ch. 12).",
        9:  "Ambitious, enterprising, spiritual inquiry; strong bond with father if unafflicted, or ideological differences if afflicted (HTJ2 Ch. 13).",
        10: "Eminent career success, government/executive authority, fame, wealth, vehicles, and personal magnetism (HTJ2 Ch. 14).",
        11: "Steady gains, inheritance, influential network, leadership honors, and fulfillment of ambitions (HTJ2 Ch. 15).",
        12: "Interest in occult/spiritual retreats, foreign links, and charitable spending; guard eyesight and avoid secret hostility (HTJ2 Ch. 16).",
    },
    "Moon": {
        1:  "Imaginative, sociable, romantic, traveler, thrives in public-facing roles; emotional stability depends on waxing/benefic support (HTJ1 Ch. 4).",
        2:  "Large supportive family, sweet speech, fair appearance, financial flow through public/female channels (HTJ1 Ch. 5).",
        3:  "Active mind, fond of travel, scholarly, courageous, good partner; emotional peace thrives when waxing (HTJ1 Ch. 6).",
        4:  "Cheerful, contented, acquires home, land, vehicles, and public leadership; deep bond with mother (HTJ1 Ch. 7).",
        5:  "Clear mind, truthfulness, happiness from children, land/gem gains, state recognition, and creative/speculative intuition (HTJ1 Ch. 8).",
        6:  "Success in service, healthcare, hospitality, or catering; protect childhood health and digestion when waning/afflicted (HTJ1 Ch. 9).",
        7:  "Attractive sociable partner, energetic and successful in partnerships; nurture emotional steadiness (HTJ2 Ch. 11).",
        8:  "Deep psychological sensitivity, intuition, and legacies/inheritance; prioritize mental calm and regular rest (HTJ2 Ch. 12).",
        9:  "Fortunate, prosperous, principled, generous, builds charitable works, acquires property and travels abroad (HTJ2 Ch. 13).",
        10: "Religious, wealthy, bold, skilled in arts, public trust, and trustee/leadership roles in institutions (HTJ2 Ch. 14).",
        11: "Gains through mother, public networks, liquids/farms/hospitality, loyal friends, and comfort (HTJ2 Ch. 15).",
        12: "Contemplative, fond of solitude, foreign stays, and charitable spending; protect eyesight and sleep quality (HTJ2 Ch. 16).",
    },
    "Mars": {
        1:  "Courageous, self-confident, enterprising, practical, athletic, hot constitution; guard against rashness or minor cuts/accidents (HTJ1 Ch. 4).",
        2:  "Strong earning drive and frank conversation; practice gentleness in speech and family finances (HTJ1 Ch. 5).",
        3:  "Fearless, pioneering, bold leadership, triumphs over obstacles; balance assertiveness with siblings (HTJ1 Ch. 6).",
        4:  "Acquires real estate and political/technical clout; cultivate patience at home and with mother (HTJ1 Ch. 7).",
        5:  "Dynamic sharp intellect and competitive drive; avoid rash speculation and moderate fiery emotions (HTJ1 Ch. 8).",
        6:  "Highly victorious over rivals, strong executive/political/military clout, conquers debts and competitors (HTJ1 Ch. 9).",
        7:  "Passionate, enterprising partnerships; manage Kuja Dosha assertiveness through mutual respect and teamwork (HTJ2 Ch. 11).",
        8:  "Resilient investigator with command over people; protect blood/pitta health and avoid impulsive risks (HTJ2 Ch. 12).",
        9:  "Wields authority, affluent, bold convictions, generous; excels in law, strategy, or foreign enterprise (HTJ2 Ch. 13).",
        10: "Dynamic executive/engineering/military rise, bold decision-maker, substantial wealth and recognition (HTJ2 Ch. 14).",
        11: "Strong material gains through factories, real estate, rentals, technical skill, and self-exertion (HTJ2 Ch. 15).",
        12: "High energy in foreign ventures or behind-the-scenes work; guard against litigation, heat, or impulsive spending (HTJ2 Ch. 16).",
    },
    "Mercury": {
        1:  "Humorous, quick-witted, adaptable, intellectual, well-read in sciences and occult arts, musical if linked with Venus (HTJ1 Ch. 4).",
        2:  "Learned in philosophy and commerce, earns through speaking, writing, advising, and thrifty financial management (HTJ1 Ch. 5).",
        3:  "Sharp diplomatic mind, thorough finisher, successful in trade, writing, communication, and supportive siblings (HTJ1 Ch. 6).",
        4:  "Shines as an educationist, diplomat, astrologer, or scholar; witty speech, conveyances, and refined home (HTJ1 Ch. 7).",
        5:  "Highly intelligent advisor/ministerial intellect, learned in mantras/sciences, articulate and blessed with bright children (HTJ1 Ch. 8).",
        6:  "Respected debater who outsmarts rivals; avoid overthinking or nervous burnout and protect steady schooling (HTJ1 Ch. 9).",
        7:  "Virtuous, genial, tasteful, skilled in law, business, writing, mathematics, and astrology; prosperous partner (HTJ2 Ch. 11).",
        8:  "Courteous, scholarly, renowned for deep research, long-lived, gains through inheritance and earned expertise (HTJ2 Ch. 12).",
        9:  "Great scholar interested in metaphysics, science, and teaching; invited to lecture/travel abroad, cordial with father (HTJ2 Ch. 13).",
        10: "Straightforward, renowned multi-disciplinary scholar, excels in mathematics, astronomy, writing, and career achievement (HTJ2 Ch. 14).",
        11: "Gains through teaching, writing, commerce, media, uncles, and intelligent social networks (HTJ2 Ch. 15).",
        12: "Imaginative, research-minded, foreign communication links; keep financial dealings disciplined and transparent (HTJ2 Ch. 16).",
    },
    "Jupiter": {
        1:  "Magnetic, optimistic, jovial, influential leader, professor/lawyer/advisor archetype; strong shield against life's hardships (HTJ1 Ch. 4).",
        2:  "Eloquent writer, poet, astrologer, or scholar; accumulates wealth, harmonious family, and honored speech (HTJ1 Ch. 5).",
        3:  "Optimistic, philosophical mind, supportive siblings, prudent with money, steady ethical judgment (HTJ1 Ch. 6).",
        4:  "Learned, happy, peaceful domestic environment, respected by authorities, spiritual growth, and fine home/vehicles (HTJ1 Ch. 7).",
        5:  "Learned in logic, law, and scriptures; wise advisor, strong discrimination, blessed with good children and friends (HTJ1 Ch. 8).",
        6:  "Feared by rivals and overcomes opposition through wisdom; watch digestion/dietary moderation (HTJ1 Ch. 9).",
        7:  "Diplomatic, kind-hearted, virtuous and devoted partner, gains through marriage, higher learning, and pilgrimages (HTJ2 Ch. 11).",
        8:  "Generous, long-lived, peaceful passing, interest in occult/philosophy; watch colitis/dietary discipline (HTJ2 Ch. 12).",
        9:  "Exponent of law, philosophy, and dharma; acquires property, lectures abroad, austere and principled leadership (HTJ2 Ch. 13).",
        10: "High executive/judicial/academic authority, rich, virtuous, principled, leads research or educational institutions (HTJ2 Ch. 14).",
        11: "Abundant gains through knowledge, science, publishing, law, mentoring, and well-placed children (HTJ2 Ch. 15).",
        12: "Honest taxpayer, charitable spender, deep spiritual liberation quest, peaceful foreign stays (HTJ2 Ch. 16).",
    },
    "Venus": {
        1:  "Amiable, cheerful, attractive magnetic personality, artistic and musical taste, fortunate and admired (HTJ1 Ch. 4).",
        2:  "Large affectionate family, fine food, conveyances, handsome bearing, financial ease through goodwill and artistry (HTJ1 Ch. 5).",
        3:  "Refined mind, delights in music, singing, and fine arts, cordial siblings; manage finances steadily (HTJ1 Ch. 6).",
        4:  "Polished manners, musical talent, deep devotion to mother, fine homes, vehicles, and domestic harmony (HTJ1 Ch. 7).",
        5:  "Poetic, wise, discriminating, acquires wealth, state respect, charming children, and success in creative investments (HTJ1 Ch. 8).",
        6:  "Few enemies, excels in healing/nursing/arts/media; maintain healthy lifestyle and relationship boundaries (HTJ1 Ch. 9).",
        7:  "Suave, charming, devoted and happy marriage, successful in partnerships and arts; practice moderation (HTJ2 Ch. 11).",
        8:  "Comfortable affluent lifestyle, unexpected material blessings, evolves toward piety and depth over time (HTJ2 Ch. 12).",
        9:  "Born fortunate with fame, learning, family harmony, diplomacy, and balanced worldly/spiritual grace (HTJ2 Ch. 13).",
        10: "Influential career in real estate, hospitality, design, luxury, arts, or trade; social renown and healing touch (HTJ2 Ch. 14).",
        11: "Rich gains through arts, cinema, music, design, partnerships, luxury goods, and wide friendships (HTJ2 Ch. 15).",
        12: "Enjoys bed comforts, luxury, and generous pleasures (especially when exalted); budget wisely against extravagance (HTJ2 Ch. 16).",
    },
    "Saturn": {
        1:  "Calm, grave, morally steady, self-reliant; slow but durable rise in life, compassionate toward others when unafflicted (HTJ1 Ch. 4).",
        2:  "Builds lasting wealth through steady hard work, metals, storage, real estate, or labor leadership; soften speech (HTJ1 Ch. 5).",
        3:  "Courageous, wealthy, respected in civic/public institutions; lasting success arrives after initial perseverance (HTJ1 Ch. 6).",
        4:  "Contemplative, self-made, disciplined; early domestic duties build resilience, watch vata/chest care (HTJ1 Ch. 7).",
        5:  "Serious analytical thinker; rewards disciplined long-term study/mining/investments over short-term speculation (HTJ1 Ch. 8).",
        6:  "Courageous, overcomes enemies completely, gains through contracts, industry, engineering, or structured work (HTJ1 Ch. 9).",
        7:  "Stable, loyal, mature marriage, diplomatic enterprise, political success and honors in foreign lands (HTJ2 Ch. 11).",
        8:  "Confers strong longevity and enduring stamina through major responsibilities; protect eyes and lungs (HTJ2 Ch. 12).",
        9:  "Thrifty, resilient, valorous, excels in law or founding charitable institutions; keep warm communication with father (HTJ2 Ch. 13).",
        10: "Rises to judicial, administrative, agricultural, or mass-leadership roles; later life turns philosophical/spiritual (HTJ2 Ch. 14).",
        11: "Durable gains through industries, real estate, labor management, agriculture, and loyal elder networks (HTJ2 Ch. 15).",
        12: "Deep solitary thinker, detached spiritual discipline, foreign work; guard against secret losses or pessimism (HTJ2 Ch. 16).",
    },
    "Rahu": {
        1:  "Strong willpower, unconventional original presence, drawn to occult/innovation; prioritize holistic health balance (HTJ1 Ch. 4).",
        2:  "Gains through business, foreign networks, and bold communication; cultivate diplomacy in family life (HTJ1 Ch. 5).",
        3:  "Bold, courageous, original mental vision, unexpected profitable travels, overcomes opposition decisively (HTJ1 Ch. 6).",
        4:  "Unconventional home/foreign residence and diplomatic insight; verify property contracts carefully (HTJ1 Ch. 7).",
        5:  "Sharp unconventional creativity and diplomacy; avoid high-risk gambling and watch stomach health (HTJ1 Ch. 8).",
        6:  "Long-lived, wealthy, crushes rivals and hidden competition; watch subtle/allergic health triggers (HTJ1 Ch. 9).",
        7:  "Unconventional or cross-cultural partnerships, luxurious tastes, international business flair; keep marriage transparent (HTJ2 Ch. 11).",
        8:  "Deep occult/research drive and sudden transformation; stay aboveboard in shared finances and guard stress (HTJ2 Ch. 12).",
        9:  "Fame and wealth through unconventional paths or foreign lands; cultivate reverence for teachers and parents (HTJ2 Ch. 13).",
        10: "Skilled artist, writer, or mass communicator; wide travels, fame, and bold commercial ambition (HTJ2 Ch. 14).",
        11: "Strong material windfalls, influential unconventional network, rapid fulfillment of ambitions (HTJ2 Ch. 15).",
        12: "Prosperous in foreign countries, helpful nature, occult intuition; protect eyesight and sleep (HTJ2 Ch. 16).",
    },
    "Ketu": {
        1:  "Intuitive, psychic, spiritual, independent, deeply perceptive; maintain steady physical grounding and nourishment (HTJ1 Ch. 4).",
        2:  "Success in spiritualism, medicine, mystical arts, or research; guard against financial carelessness (HTJ1 Ch. 5).",
        3:  "Strong, adventurous, intuitive courage, musical/spiritual depth; quieten anxious overthinking (HTJ1 Ch. 6).",
        4:  "Philosophical detachment, residence away from birthplace, profound spiritual realizations later in life (HTJ1 Ch. 7).",
        5:  "Sharp intuitive wisdom, mantra/occult mastery, deep spiritual evolution over time; watch stomach sensitivity (HTJ1 Ch. 8).",
        6:  "One of Ketu's best placements: fame, authority, foeless victory, and sharp intuitive/occult power (HTJ1 Ch. 9).",
        7:  "Spiritualized, karmic partnerships; cultivate warmth and emotional presence in married life (HTJ2 Ch. 11).",
        8:  "Wealth and longevity when aspected by benefics; deep mystical insight and research mastery (HTJ2 Ch. 12).",
        9:  "Eloquent, valorous, frugal saver, independent spiritual seeker; nurture gentle relations with elders (HTJ2 Ch. 13).",
        10: "Clever, bold, well-known, well-read in scriptures, travels to sacred places when beneficially disposed (HTJ2 Ch. 14).",
        11: "Quiet, sudden gains, spiritual/charitable friendships, fulfillment of noble goals (HTJ2 Ch. 15).",
        12: "Classic Moksha/liberation indicator: contemplative mind, foreign stays, detachment, and spiritual attainment (HTJ2 Ch. 16).",
    },
}

GOCHARA_PREDICTIONS_PD26 = {
    "Sun": {
        1: "Fatigue, travel, or pitta heat; pace your schedule and avoid ego friction (PD Ch. 26 v.2).",
        2: "Extra expenses or eye/speech strain; verify financial deals carefully.",
        3: "AUSPICIOUS: Promotions, honors, financial gains, good health, and victory over rivals.",
        4: "Domestic restlessness or property/vehicle upkeep; keep home peace first.",
        5: "Mental restlessness or concern over plans/children; avoid risky speculation.",
        6: "AUSPICIOUS: Relief from illness, defeat of rivals, success in competition and work.",
        7: "Long journeys, partnership stress, or digestive heat; communicate patiently.",
        8: "Watch health, authority friction, and unexpected expenses; stay conservative.",
        9: "Obstacles in long-distance plans or elder health; stay patient with dharma.",
        10: "AUSPICIOUS: Career breakthrough, recognition, accomplishment of major projects.",
        11: "AUSPICIOUS: Peak period for honors, income gains, promotions, and robust health.",
        12: "Higher expenditure, travel, or sleep disturbance; channel into charity/rest.",
    },
    "Moon": {
        1: "AUSPICIOUS: Good food, comfort, mental freshness, and pleasant social time.",
        2: "Minor expenses or hesitation; pause before big purchases.",
        3: "AUSPICIOUS: Gains, joyful news, courage, and smooth short trips.",
        4: "Emotional sensitivity or domestic worry; keep calm around family.",
        5: "Distraction or delays in creative tasks; stay focused.",
        6: "AUSPICIOUS: Good health, financial inflow, and victory over small hurdles.",
        7: "AUSPICIOUS: Pleasant partnerships, hospitality, travel, and honors.",
        8: "Chandrashtama (caution): Low energy or unexpected delays; avoid major new starts.",
        9: "Fatigue or minor hurdles in plans; rely on routine.",
        10: "AUSPICIOUS: Work progresses smoothly; recognition and task completion.",
        11: "AUSPICIOUS: Gains, cheerful meetings with friends, and wish fulfillment.",
        12: "Higher expenses or restlessness; ideal for quiet reflection and rest.",
    },
    "Mars": {
        1: "High energy with heat/impatience; avoid rash arguments or physical haste.",
        2: "Sharp speech or unexpected outlay; protect family harmony.",
        3: "AUSPICIOUS: Bold initiative, financial gains, property progress, and victory.",
        4: "Domestic heat, vehicle/home repairs, or blood/pitta strain; stay calm.",
        5: "Impatience in plans or with children; avoid speculative risks.",
        6: "AUSPICIOUS: Crushes competition, clears debts, strengthens vitality and authority.",
        7: "Partnership friction or eye/pitta irritation; practice diplomacy.",
        8: "Watch accidents, inflammatory strain, and sudden expenses; drive carefully.",
        9: "Delays in travel or ideological friction; temper impatience.",
        10: "Intense career push with mixed hurdles; channel energy into disciplined execution.",
        11: "AUSPICIOUS: Strong income gains, real-estate progress, and ambitious breakthroughs.",
        12: "Unexpected outlays, heat, or restless sleep; guard against impulsive spending.",
    },
    "Mercury": {
        1: "Watch overthinking, gossip, or hasty words; keep communication clear.",
        2: "AUSPICIOUS: Financial inflow, sharp intellect, eloquence, and academic/business gains.",
        3: "Guard against miscommunication or workplace rivalry; double-check agreements.",
        4: "AUSPICIOUS: Family happiness, property/education gains, and pleasant company.",
        5: "Mental distraction or minor friction with youth/colleagues; stay methodical.",
        6: "AUSPICIOUS: Intellectual victory, promotions, fame, and smooth problem-solving.",
        7: "Minor misunderstandings in partnerships or travel delays; stay diplomatic.",
        8: "AUSPICIOUS: Gains through research, inheritance, children, and sharp analytical wins.",
        9: "Obstacles in paperwork or travel; verify documents carefully.",
        10: "AUSPICIOUS: Career success, business profits, recognition, and smart partnerships.",
        11: "AUSPICIOUS: Abundant commercial gains, helpful friends, and happy news.",
        12: "Expenses on travel/studies or mental fatigue; rest your nerves.",
    },
    "Jupiter": {
        1: "Heavy responsibilities, relocation, or expenses; rely on patience and wisdom.",
        2: "AUSPICIOUS: Financial growth, family joy, eloquent speech, and new assets.",
        3: "Extra effort needed in initiatives; maintain steady perseverance.",
        4: "Domestic obligations or property restructuring; stay grounded.",
        5: "AUSPICIOUS: Wisdom, auspicious events, children's progress, honors, and wealth.",
        6: "Manage routine disputes and dietary moderation; steady service pays off.",
        7: "AUSPICIOUS: Marriage/partnership blessings, auspicious travel, and prosperity.",
        8: "Slower pace, deep inner transformation, and careful health/budget discipline.",
        9: "AUSPICIOUS: Peak fortune, higher learning, mentors, spiritual grace, and wealth.",
        10: "Career transitions or heavier duties; keep ethics high for long-term payoff.",
        11: "AUSPICIOUS: Major income growth, honors, career elevation, and dream fulfillment.",
        12: "Charitable or spiritual expenditure, foreign travel, and quiet inner growth.",
    },
    "Venus": {
        1: "AUSPICIOUS: Charm, luxury, fine attire, romance, and joyful social life.",
        2: "AUSPICIOUS: Wealth inflow, family harmony, sweet speech, and pleasant dining.",
        3: "AUSPICIOUS: Honors, new clothes/gifts, artistic inspiration, and helpful siblings.",
        4: "AUSPICIOUS: Domestic bliss, new vehicle/home comforts, and supportive friends.",
        5: "AUSPICIOUS: Joy through children, creativity, romance, and material gains.",
        6: "Watch relationship misunderstandings or lifestyle indulgence; stay balanced.",
        7: "Partnership sensitivity; avoid ego or over-expectation with spouse/partners.",
        8: "AUSPICIOUS: Unexpected comforts, shared resources, luxury, and partner support.",
        9: "AUSPICIOUS: Good fortune, auspicious celebrations, travel, and prosperity.",
        10: "Workplace diplomacy needed; keep professional boundaries spotless.",
        11: "AUSPICIOUS: Financial gains, luxury, friendships, and artistic rewards.",
        12: "AUSPICIOUS: Pleasures, comfortable travel, and enjoyable spending.",
    },
    "Saturn": {
        1: "Sade Sati Peak: Intense karmic discipline, slow pace, health/stress care; builds iron resilience.",
        2: "Sade Sati Setting: Careful budgeting, family duties, and disciplined speech pay off steadily.",
        3: "AUSPICIOUS: Major career rise, wealth, property, victory over rivals, and robust stamina.",
        4: "Ardhastama Dhaiya: Domestic/property duties and career effort; prioritize mother's health & rest.",
        5: "Measured progress in studies/investments; avoid speculation and stay patient.",
        6: "AUSPICIOUS: Complete defeat of enemies, debt clearance, strong health, and material gains.",
        7: "Partnership restructuring or long business travel; patience strengthens bonds.",
        8: "Ashtama Shani (Dhaiya): Deep structural testing, slow movement; prioritize health & caution.",
        9: "Extra effort in long-term plans or elder care; steady dharma protects you.",
        10: "Heavy career workload and serious responsibility; disciplined labor builds lasting status.",
        11: "AUSPICIOUS: Peak Saturn transit — durable wealth, honors, real estate, and leadership.",
        12: "Sade Sati Rising: Higher expenses, foreign/solitary work, spiritual maturity, and sleep care.",
    },
    "Rahu": {
        1: "Restlessness or unconventional urges; stay grounded in health and routine.",
        2: "Unexpected expenses or blunt speech; double-check financial commitments.",
        3: "AUSPICIOUS: Bold breakthroughs, sudden gains, travel, and victory over rivals.",
        4: "Domestic restlessness or relocation thoughts; inspect property details carefully.",
        5: "Creative restlessness; avoid speculative gambles and stay steady.",
        6: "AUSPICIOUS: Strong triumph over competitors, financial gains, and vitality.",
        7: "Unconventional partnership dynamics; prioritize transparent communication.",
        8: "Sudden turns or hidden stress; keep health checkups and finances conservative.",
        9: "Unusual travel or shifting beliefs; verify mentors and long-term plans.",
        10: "AUSPICIOUS (Phaladeepika Ch. 26 v.24): Gains of wealth, bold career visibility, and recognition.",
        11: "AUSPICIOUS: Windfall gains, rapid network expansion, and ambitious achievements.",
        12: "Foreign travel, unusual dreams, or elevated spending; budget deliberately.",
    },
    "Ketu": {
        1: "Inward reflection and spiritual detachment; nourish physical stamina.",
        2: "Detachment from material chatter; watch budget and dental/eye care.",
        3: "AUSPICIOUS: Quiet courage, intuitive breakthroughs, and victory over obstacles.",
        4: "Desire for peace/solitude or change of residence; care for mother and home.",
        5: "Deep spiritual/mantra focus; avoid impulsive financial speculation.",
        6: "AUSPICIOUS: Defeats hidden rivals, sharp intuition, and career/health relief.",
        7: "Need for emotional presence in partnerships; avoid aloofness.",
        8: "Deep occult/research insights; stay cautious with health and sharp objects.",
        9: "Pilgrimage, spiritual questioning, and independent philosophical growth.",
        10: "AUSPICIOUS (Phaladeepika Ch. 26): Quiet authority, focused craft, and karmic milestones.",
        11: "AUSPICIOUS: Sudden gains, spiritual allies, and quiet goal fulfillment.",
        12: "Deep meditation, spiritual retreat, charitable spending, and foreign links.",
    },
}

MAHADASA_BOOK_PREDICTIONS = {
    "Sun": {
        "strong": "Rise in authority, government/executive recognition, vitality, leadership honors, paternal blessings, and bright public stature (BPHS Ch. 47 / PD Ch. 20).",
        "challenging": "Extra effort with authorities/superiors, relocation, pitta/eye/heart care, and disciplined patience; Surya Puja / Aditya Hridaya brings clarity.",
    },
    "Moon": {
        "strong": "Mental peace, domestic happiness, public popularity, financial comfort, creative intuition, travel, and maternal blessings (BPHS Ch. 47 / PD Ch. 20).",
        "challenging": "Emotional fluctuations, heightened sensitivity, or domestic duties; protect sleep, hydration, and calm routines.",
    },
    "Mars": {
        "strong": "Bold career breakthroughs, real estate/property acquisition, victory over rivals, technical/engineering mastery, and vibrant energy (BPHS Ch. 47 / PD Ch. 20).",
        "challenging": "Guard against impatience, heated disputes, or physical haste; channel drive into structured projects and fitness.",
    },
    "Mercury": {
        "strong": "Intellectual distinction, business/trade expansion, writing, academic success, eloquent networking, and financial versatility (BPHS Ch. 47 / PD Ch. 20).",
        "challenging": "Guard against over-analysis, nervous fatigue, or scattered commitments; verify contracts and prioritize rest.",
    },
    "Jupiter": {
        "strong": "Golden period of wisdom, wealth, marriage/children's blessings, higher learning, mentors, spiritual grace, and lasting honor (BPHS Ch. 47 / PD Ch. 20).",
        "challenging": "Heavy responsibilities, optimism tested by reality, or dietary/liver moderation; stay grounded in dharma and mentorship.",
    },
    "Venus": {
        "strong": "Prosperity, vehicles, comfortable homes, marriage/relationship joy, artistic success, luxury, and social charm (BPHS Ch. 47 / PD Ch. 20).",
        "challenging": "Relationship adjustments, lifestyle spending, or over-indulgence; balance pleasure with financial and emotional discipline.",
    },
    "Saturn": {
        "strong": "Durable career elevation, real estate, leadership over organizations/masses, mastery through patience, and long-term wealth (BPHS Ch. 47 / PD Ch. 20).",
        "challenging": "Testing period of hard work, delays, and karmic discipline; steady persistence and service convert early hurdles into permanent gains.",
    },
    "Rahu": {
        "strong": "Rapid worldly rise, foreign travel/settlement, unconventional breakthroughs, tech/media visibility, and ambitious wealth gains (BPHS Ch. 47 / PD Ch. 20).",
        "challenging": "Unpredictable turns, restless desires, or unconventional pressures; stay ethical, grounded, and verify advisors carefully.",
    },
    "Ketu": {
        "strong": "Intuitive mastery, spiritual awakening, deep research, liberation from clutter, pilgrimages, and quiet unexpected gains (BPHS Ch. 47 / PD Ch. 20).",
        "challenging": "Detachment, sudden career/personal pivots, or inner restlessness; embrace simplicity, meditation, and skill depth.",
    },
}

VARGA_PREDICTION_GUIDE = {
    "D-1":  ("Overall Life Blueprint & Physical Self", "Sun", "BPHS Ch. 6"),
    "D-2":  ("Wealth, Resources & Material Sustenance (Hora)", "Jupiter", "BPHS Ch. 6"),
    "D-3":  ("Siblings, Courage, Initiative & Skills (Drekkana)", "Mars", "BPHS Ch. 6"),
    "D-4":  ("Home, Real Estate, Fixed Assets & Happiness (Chaturthamsa)", "Moon", "BPHS Ch. 6"),
    "D-7":  ("Children, Creativity & Lineage (Saptamsa)", "Jupiter", "BPHS Ch. 6"),
    "D-9":  ("Marriage, Dharma, Fortune & Inner Planetary Strength (Navamsa)", "Venus", "BPHS Ch. 6"),
    "D-10": ("Career, Profession, Achievements & Public Status (Dasamsa)", "Mercury", "BPHS Ch. 6"),
    "D-12": ("Parents, Ancestors & Hereditary Roots (Dwadasamsa)", "Sun", "BPHS Ch. 6"),
    "D-16": ("Vehicles, Luxury Comforts & Inner Peace (Shodasamsa)", "Venus", "BPHS Ch. 6"),
    "D-20": ("Spiritual Progress, Devotion & Meditation (Vimsamsa)", "Jupiter", "BPHS Ch. 6"),
    "D-24": ("Formal Education, Degrees & Scholarly Learning (Chaturvimsamsa)", "Mercury", "BPHS Ch. 6"),
    "D-27": ("Physical Stamina, Vitality & Hidden Strengths (Saptavimsamsa)", "Mars", "BPHS Ch. 6"),
    "D-30": ("Karmic Trials, Health Safeguards & Resilience (Trimsamsa)", "Saturn", "BPHS Ch. 6"),
    "D-40": ("Maternal Lineage & Auspicious/Inauspicious Tendencies (Khavedamsa)", "Moon", "BPHS Ch. 6"),
    "D-45": ("Paternal Lineage, Character & Moral Fiber (Akshavedamsa)", "Sun", "BPHS Ch. 6"),
    "D-60": ("Deep Past-Life Karma & Root Destiny Verification (Shashtiamsa)", "Saturn", "BPHS Ch. 6"),
    "D-5":  ("Fame, Authority, Following & Spiritual Merit (Panchamsa)", "Sun", "PVR Ch. 6"),
    "D-6":  ("Health Resilience, Litigation & Daily Obstacles (Shashthamsa)", "Mars", "PVR Ch. 6"),
    "D-8":  ("Sudden Events, Research & Longevity Depth (Ashtamsa)", "Saturn", "PVR Ch. 6"),
    "D-11": ("Windfalls, Gains & Unearned Wealth (Rudramsa)", "Jupiter", "PVR Ch. 6"),
}

MUNTHA_HOUSE_PREDICTIONS = {
    1:  "A dynamic year of personal initiative, good health, recognition, and new beginnings; you stand at the center of events.",
    2:  "Strong focus on income growth, family celebrations, savings, and persuasive communication.",
    3:  "Courageous enterprise, helpful siblings/allies, short profitable trips, and skill development.",
    4:  "Watch domestic peace, home/property upkeep, or mother's health; patience turns responsibilities into lasting assets.",
    5:  "Auspicious year for intellect, creativity, children's progress, awards, and smart investments.",
    6:  "Extra effort required against routine competition, workload, or health maintenance; disciplined habits bring victory.",
    7:  "Major year for partnerships, marriage talks, public dealings, or travel; balance cooperation with patience.",
    8:  "Year of deep transformation, research, or unexpected turns; avoid rash risks and prioritize regular health checkups.",
    9:  "Highly fortunate year for mentors, higher learning, long-distance travel, pilgrimages, and dharmic rise.",
    10: "Peak career year: promotions, professional achievements, leadership visibility, and public honors.",
    11: "Abundant year of financial gains, influential friendships, fulfillment of key goals, and celebrations.",
    12: "Higher expenditure, foreign travel, spiritual reflection, or behind-the-scenes planning; budget wisely.",
}


def _dignity_label_short(p: str, sign_idx: int) -> str:
    if p in ("Rahu", "Ketu"):
        if PLANET_EXALTATION.get(p, (-1, 0))[0] == sign_idx: return "Exalted"
        if PLANET_DEBILITATION.get(p, (-1, 0))[0] == sign_idx: return "Debilitated"
        return "Active"
    if PLANET_EXALTATION[p][0] == sign_idx: return "Exalted"
    if PLANET_DEBILITATION[p][0] == sign_idx: return "Debilitated"
    if sign_idx in PLANET_OWN_SIGNS.get(p, []): return "Own Sign"
    return "Standard"


def build_all_tab_predictions(chart, transit_dict: dict = None, varshaphal_dict: dict = None, match_res: dict = None) -> dict:
    """
    Build rich, chart-specific, book-backed predictions for EVERY SINGLE TAB (Tabs 1 through 15).
    Reads directly from `chart` attributes (zero recursion with `to_dict()`).
    """
    asc_s = chart.asc_sign
    planets = chart.planets

    # --- TAB 1: OVERVIEW ---
    l_prof = LAGNA_DETAILED_PREDICTIONS[asc_s]
    mo_s = planets["Moon"]["sign_index"]
    su_s = planets["Sun"]["sign_index"]
    lagna_occ = [p for p in PLANETS_9 if planets[p]["house"] == 1]
    lagna_occ_preds = [
        {"planet": p, "prediction": PLANET_IN_HOUSE_PREDICTIONS[p][1], "source": "B.V. Raman HTJ1 Ch. 4"}
        for p in lagna_occ
    ]
    t1_overview = {
        "lagna_sign": SIGNS[asc_s],
        "lagna_mental": l_prof["mental"],
        "lagna_physical": l_prof["physical"],
        "lagna_general": l_prof["general"],
        "moon_sign_prediction": MOON_IN_SIGN_PREDICTIONS[mo_s],
        "sun_sign_prediction": SUN_IN_SIGN_PREDICTIONS[su_s],
        "janma_nakshatra_prediction": f"{chart.varga_karaka_bj15_22['janma_nakshatra_bj16']['nakshatra']}: {chart.varga_karaka_bj15_22['janma_nakshatra_bj16']['delineation']}",
        "rising_drekkana_prediction": f"{chart.rising_drekkana_swarupa_bj27['label']} (Lord {chart.rising_drekkana_swarupa_bj27['lord']}): {chart.rising_drekkana_swarupa_bj27['iconography']} (Brihat Jataka Ch. 27)",
        "lagna_occupant_predictions": lagna_occ_preds,
        "planetary_house_predictions": [
            {
                "planet": p, "house": planets[p]["house"], "sign": planets[p]["sign"],
                "dignity": planets[p]["dignity"],
                "prediction": PLANET_IN_HOUSE_PREDICTIONS[p][planets[p]["house"]],
            }
            for p in PLANETS_9
        ],
    }

    # --- TAB 2: UNFILTERED AUDIT ---
    med = chart.medical_ayurveda_raman1
    t2_candid = {
        "ayurvedic_health_prediction": (
            f"Dominant planet {med['dominant_planet_constitution']['strongest_planet']} gives a constitution of "
            f"{med['dominant_planet_constitution']['tridosha']} (focus organ: {med['dominant_planet_constitution']['governed_organ']}; "
            f"Lagna modality seat: {med['lagna_disease_seat_ch9']}) (B.V. Raman HTJ1 Ch. 9)."
        ),
        "mental_stress_prediction": (
            ("Classical strain patterns noted: " + "; ".join(med["mental_stress_caution_patterns_ch9"]["patterns_triggered"]))
            if med["mental_stress_caution_patterns_ch9"]["patterns_triggered"]
            else "No classical Unmada mental-strain patterns triggered."
        ) + f" Jupiter protective shield: {'Active' if med['mental_stress_caution_patterns_ch9']['jupiter_antidote_present'] else 'Not directly aspecting Moon/Lagna'}.",
        "conjunction_predictions_pd18": chart.conjunctions_pd18,
        "curse_predictions_bphs83": chart.curses_bphs83.get("curses", []),
        "birth_dosha_predictions_bphs85_94": chart.inauspicious_births_bphs85_94.get("doshas", []),
        "balarishta_shield_bj6": (
            f"Protected by {chart.balarishta_cancellations_bj6['cancellation_count']} classical Brihat Jataka Ch. 6 Balarishta Bhanga rule(s): "
            + "; ".join(chart.balarishta_cancellations_bj6["cancellations"])
            if chart.balarishta_cancellations_bj6["cancellations"]
            else "No special early-childhood Balarishta Bhanga rules needed/triggered (Brihat Jataka Ch. 6)."
        ),
    }

    # --- TAB 3: 16+4 DIVISIONAL CHARTS ---
    all_vargas = {}
    for vk, vd in chart.vargas.items():
        all_vargas[vk] = vd
    for vk, vd in chart.extended_vargas_pvr6.items():
        all_vargas[vk] = vd
    varga_preds = []
    vargottama_pls = [p for p in PLANETS_9 if chart.vimsopaka[p]["vargottama"]]
    for vk, (focus, karaka, src) in VARGA_PREDICTION_GUIDE.items():
        if vk not in all_vargas:
            continue
        vd = all_vargas[vk]
        vasc = vd["asc_sign"]
        vlord = SIGN_LORDS[vasc]
        vl_s = vd["planets"][vlord]
        vl_h = ((vl_s - vasc) % 12) + 1
        vl_dig = _dignity_label_short(vlord, vl_s)
        k_s = vd["planets"][karaka]
        k_h = ((k_s - vasc) % 12) + 1
        k_dig = _dignity_label_short(karaka, k_s)
        good_h = (1, 2, 4, 5, 7, 9, 10, 11)
        tone = (
            "Strong & Supportive" if (vl_h in good_h and k_h in good_h and vl_dig != "Debilitated")
            else ("Challenged / Requires Conscious Effort" if (vl_h in (6, 8, 12) and k_h in (6, 8, 12)) else "Balanced / Mixed Delivery")
        )
        pred_txt = (
            f"{vk} Lagna is {SIGNS[vasc]} ruled by {vlord} in House {vl_h} ({SIGNS[vl_s]}, {vl_dig}); "
            f"natural significator {karaka} sits in House {k_h} ({SIGNS[k_s]}, {k_dig}). "
            + (
                f"Both the Varga Lagna lord and {karaka} occupy supportive houses — promising smooth, durable fulfillment in {focus.lower()}."
                if tone.startswith("Strong") else
                f"Dusthana placement in {vk} indicates growth through discipline, patience, and periodic adjustments in {focus.lower()}."
                if tone.startswith("Challenged") else
                f"Mixed house placement shows steady gains in {focus.lower()} especially during the Dasas of {vlord} and {karaka}."
            )
        )
        varga_preds.append({"varga": vk, "focus": focus, "tone": tone, "prediction": pred_txt, "source": src})
    cnt21 = chart.varga_karaka_bj15_22["varga_dignity_counts_bj21"]
    t3_vargas = {
        "vargottama_prediction": (
            f"Vargottama planet(s): {', '.join(vargottama_pls)} — same sign in D-1 and D-9 grants royal-grade stability, authenticity, and unshakeable results (Phaladeepika Ch. 3 / BPHS Ch. 7)."
            if vargottama_pls else "No planets are Vargottama; planetary results evolve noticeably between outer D-1 circumstances and inner D-9 maturity."
        ),
        "brihat_jataka_ch21_dignity_summary": (
            f"Own-sign planets: {cnt21['own_sign_count']} | Friendly-sign: {cnt21['friendly_sign_count']} | Enemy/Debil: {cnt21['enemy_or_debil_count']} (Brihat Jataka Ch. 21 v.1–2)."
        ),
        "by_varga": varga_preds,
    }

    # --- TAB 4: SHADBALA & STRENGTHS ---
    sb_sorted = sorted(PLANETS_7, key=lambda p: -chart.shadbala[p]["total_rupas"])
    strongest_p, weakest_p = sb_sorted[0], sb_sorted[-1]
    bb_sorted = sorted(chart.bhava_bala, key=lambda x: x["rank"])
    top_houses = bb_sorted[:3]
    weak_houses = bb_sorted[-2:]
    planet_strength_preds = []
    for p in PLANETS_7:
        sb = chart.shadbala[p]
        ik = chart.ishta_kashta[p]
        sa = chart.sayanadi_avasthas_bphs45["by_planet"][p]
        pd3 = chart.phaladeepika_avasthas_pd3[p]
        planet_strength_preds.append({
            "planet": p,
            "verdict": f"{sb['total_rupas']:.2f}R (Ratio {sb['strength_ratio']:.2f}) | Ishta {ik['ishta']:.1f} vs Kashta {ik['kashta']:.1f} | Pradeepta {pd3['effect_pct']:+d}%",
            "prediction": (
                f"{'Meets/exceeds' if sb['strength_ratio'] >= 1.0 else 'Below'} BPHS minimum Shadbala. "
                f"Ishta/Kashta tendency: {ik['tendency']}. "
                f"Sayanadi Avastha ({sa['avastha']} — {sa['sub_state']}/{sa['effect_intensity']}): {sa['effect']} "
                f"Phaladeepika Ch. 3 state: {pd3['avastha']}."
            ),
        })
    top_h_str = ", ".join("H{} ({}, {:.2f}R)".format(b["house"], b["sign"], b["total_rupas"]) for b in top_houses)
    weak_h_str = ", ".join("H{} ({}, {:.2f}R)".format(b["house"], b["sign"], b["total_rupas"]) for b in weak_houses)
    t4_strength = {
        "headline_prediction": (
            f"Strongest planet is {strongest_p} ({chart.shadbala[strongest_p]['total_rupas']:.2f}R) — its themes and Dasas drive your greatest breakthroughs; "
            f"lowest Shadbala is {weakest_p} ({chart.shadbala[weakest_p]['total_rupas']:.2f}R), which benefits from conscious discipline or Shanti. "
            f"Top empowered houses (Bhava Bala): {top_h_str}. Houses needing extra care: {weak_h_str}."
        ),
        "planetary_rays_prediction": f"BPHS Ch. 73 Total Rays = {chart.planetary_rays_bphs73['total_rays']:.2f}: {chart.planetary_rays_bphs73['tier_interpretation']}.",
        "by_planet": planet_strength_preds,
    }

    # --- TAB 5: ASHTAKAVARGA ---
    sav_h = chart.ashtakavarga["sav_by_house"]
    best_h = sorted(range(1, 13), key=lambda h: -sav_h[h])[:3]
    low_h = sorted(range(1, 13), key=lambda h: sav_h[h])[:3]
    sav72 = chart.samudaya_ashtakavarga_bphs72
    ls72 = sav72["life_stages_v9_10"]
    bj9 = chart.sav_sections_vastu_bj9
    pd24 = chart.ashtakavarga_formulas_pd24
    best_h_str = ", ".join(f"H{h} ({HOUSE_INFO[h][0]}: {sav_h[h]} pts)" for h in best_h)
    low_h_str = ", ".join(f"H{h} ({HOUSE_INFO[h][0]}: {sav_h[h]} pts)" for h in low_h)
    t5_ashtaka = {
        "house_power_prediction": (
            f"Strongest life arenas by SAV bindus: {best_h_str} — transits and ventures through these houses yield abundant support. "
            f"More sensitive arenas (<25–27 pts): {low_h_str} — require steady planning (BPHS Ch. 66–72)."
        ),
        "life_stages_prediction": (
            f"BPHS Ch. 72 Life Stages: Childhood (H1–4) = {ls72['childhood_h1_4']['verdict']}; "
            f"Youth/Midlife (H5–8) = {ls72['youth_h5_8']['verdict']}; Later Life (H9–12) = {ls72['old_age_h9_12']['verdict']}. "
            f"Brihat Jataka Ch. 9 Strongest Life Third: {bj9['three_life_sections']['strongest_section']} "
            f"(Early Pi–Ge: {bj9['three_life_sections']['early_Pi_Ge']}, Mid Cn–Li: {bj9['three_life_sections']['middle_Cn_Li']}, Late Sc–Aq: {bj9['three_life_sections']['late_Sc_Aq']})."
        ),
        "prosperity_and_ages_prediction": (
            f"Phaladeepika Ch. 24 v.38 Wealth Ratio (H11>H10, H12<H11, H1>H12): {'Satisfied — natural savings & wealth accumulation' if pd24['financial_prosperity_v38']['satisfied'] else 'Partially met — conscious expense budgeting enhances savings'}. "
            f"Auspicious Benefic SAV Milestone Age: ~{pd24['sav_event_ages_v41_43']['benefic_auspicious_age']} yrs. "
            f"Saturn BAV Stress Ages: ~{pd24['saturn_bav_stress_ages_v14']['lagna_to_saturn']} & ~{pd24['saturn_bav_stress_ages_v14']['saturn_to_lagna']} yrs. "
            f"Prosperous Solar Months (SAV 30+): {', '.join(x['sign'] for x in sav72['prosperous_solar_months_30_plus']) or 'Balanced'}."
        ),
        "vastu_prediction": (
            "Brihat Jataka Ch. 9 Personal Home Vastu Directions: "
            + ", ".join(f"{v['room']} -> {v['best_direction']}" for v in bj9["vastu_room_directions"].values()) + "."
        ),
    }

    # --- TAB 6: DASAS ---
    rad = chart.running_antardasa_bphs52_60
    v5 = chart.vimshottari_5level
    md_preds = []
    for md in chart.vimshottari["mahadasas"]:
        lord = md["lord"]
        dig = planets[lord]["dignity"]
        is_strong = any(k in dig for k in ("Exalt", "Own", "Moola", "Friend")) or (planets[lord]["house"] in (1, 4, 5, 7, 9, 10, 11))
        dq_pd = chart.dasa_quality_pd20["by_planet"].get(lord, {})
        dq_bp = chart.dasa_timing_quality_bphs47_50["by_planet"].get(lord, {})
        core_txt = MAHADASA_BOOK_PREDICTIONS[lord]["strong" if is_strong else "challenging"]
        md_preds.append({
            "lord": lord,
            "span": f"{md['start']} -> {md['end']}",
            "house_dignity": f"H{planets[lord]['house']} ({planets[lord]['sign']}, {dig})",
            "timing_class": f"{dq_pd.get('dasa_class_v56', dq_bp.get('dasa_quality_class_ch50', 'Standard'))} | Peak Delivery: {dq_bp.get('drekkana_timing_ch47', 'Balanced')}",
            "prediction": core_txt,
        })
    t6_dasas = {
        "running_5level_prediction": (
            f"Active 5-Level Vimshottari Clock: {v5['mahadasa']['lord']} MD -> {v5['antardasa']['lord']} AD -> "
            f"{v5['pratyantar']['lord']} PD -> {v5['sookshma']['lord']} SD -> {v5['prana']['lord']} Prana. "
            f"BPHS Ch. 52–60 Running Antardasa Verdict: {rad['verdict']}. Recommended focus/remedy: {rad.get('remedial_measure', 'Steady ethical effort')}."
        ),
        "kalachakra_prediction": (
            f"Kalachakra Deha (Body) = {chart.kalachakra_effects_bphs46_49['deha_sign']}, Jeeva (Soul) = {chart.kalachakra_effects_bphs46_49['jeeva_sign']}: "
            f"{chart.kalachakra_effects_bphs46_49['deha_jeeva_verdict']} Birth Amsa Trait: {chart.kalachakra_effects_bphs46_49['birth_amsa_trait']}. "
            f"BPHS Ch. 64 AD Modifier: {chart.kalachakra_amsa_bphs64_65['ad_friendship_modifier_ch64']}."
        ),
        "sequence_cautions_pd20": chart.dasa_quality_pd20.get("sequence_cautions_v24", []),
        "mahadasa_predictions": md_preds,
    }

    # --- TAB 7: YOGAS & TIMING ---
    md_windows = {}
    for md in chart.vimshottari["mahadasas"]:
        md_windows.setdefault(md["lord"], []).append(f"{md['start'][:4]}–{md['end'][:4]}")
    extra_yogas = []
    for y in chart.bphs_yogas_ch34_42["yogas"]:
        pls = y.get("planets", [])
        wins = ", ".join(f"{p} ({'/'.join(md_windows.get(p, []))})" for p in pls if p in md_windows)
        extra_yogas.append({"source": f"BPHS Ch. {y.get('chapter','')}", "name": y["name"], "planets": pls, "effect": y["effect"], "timing": wins or "Active via transit/Bhukti"})
    for y in (chart.phaladeepika_yogas_pd6_7 + chart.pravrajya_yogas_pd27):
        pls = y.get("planets", [])
        wins = ", ".join(f"{p} ({'/'.join(md_windows.get(p, []))})" for p in pls if p in md_windows)
        extra_yogas.append({"source": y["source"], "name": y["name"], "planets": pls, "effect": y["effect"], "timing": wins or "Active via transit/Bhukti"})
    for y in chart.pvr_yogas_ch11_13:
        pls = y.get("planets", [])
        wins = ", ".join(f"{p} ({'/'.join(md_windows.get(p, []))})" for p in pls if p in md_windows)
        extra_yogas.append({"source": y["source"], "name": y["name"], "planets": pls, "effect": y["effect"], "timing": wins or "Active via transit/Bhukti"})
    for np in chart.wealth_siblings_raman1.get("nakshatra_parivartana_ch6", []):
        pls = np["planets"]
        wins = ", ".join(f"{p} ({'/'.join(md_windows.get(p, []))})" for p in pls if p in md_windows)
        extra_yogas.append({"source": "B.V. Raman HTJ1 Ch. 6", "name": f"Subtle Nakshatra Parivartana ({'–'.join(pls)})", "planets": pls, "effect": np["note"], "timing": wins})
    for vy in chart.edu_vehicles_progeny_raman1.get("vahana_yogas_ch7_10", []):
        extra_yogas.append({"source": "B.V. Raman HTJ1 Ch. 7/10", "name": "Vahana (Vehicle/Comfort) Yoga", "planets": ["Venus"], "effect": vy, "timing": "Venus / 4th-lord periods"})
    t7_yogas = {
        "timing_principle": "Per Jataka Chandrika Stanza 73 & B.V. Raman HTJ1 Ch. 2, Yogas bear their peak tangible fruit during the Mahadasa and Antardasa of the planets forming them.",
        "additional_book_yogas": extra_yogas,
    }

    # --- TAB 8: SPECIAL POINTS ---
    ak = chart.chara_karakas[0]
    amk = chart.chara_karakas[1]
    indu = chart.wealth_siblings_raman1["indu_lagna_wealth_ch5"]
    pf = chart.paaka_family_lagnas_pvr13["paaka_lagna"]
    rm = chart.rudra_maheswara_pvr14
    t8_special = {
        "atmakaraka_karakamsa_prediction": (
            f"Soul Planet (Atmakaraka) is {ak['planet']} in {ak['sign']} (Karakamsa in D-9: {chart.karakamsa['karakamsa_sign']}); "
            f"Career Minister (Amatyakaraka) is {amk['planet']} in {amk['sign']}. "
            f"Spiritual Guide (Ishta Devata): {chart.karakamsa['ishta_devata']['deity']}. "
            + (" ".join(f"{x['section']}: {x['effect']}" for x in chart.karakamsa_bphs33.get("findings", [])[:4]) or "")
        ),
        "arudha_upapada_prediction": (
            "Public Image (AL) & Marriage Bond (UL) (BPHS Ch. 29–30): "
            + ("; ".join(f"{x['title']} — {x['effect']}" for x in (chart.arudha_upapada_bphs29_30.get("al_findings", []) + chart.arudha_upapada_bphs29_30.get("ul_findings", []))) or "Balanced material projection and marital stability.")
        ),
        "special_lagnas_prediction": (
            f"Indu Lagna ({indu['indu_sign']}): {indu['grade']} (wealth Dasas: {', '.join(indu['wealth_giving_dasas'])}). "
            f"Paaka Lagna ({pf['sign']}, H{pf['house']}): physical/mental nourishment centers around House {pf['house']} ({HOUSE_INFO[pf['house']][0]}) (PVR Ch. 13). "
            f"Pranapada: {chart.special_lagnas['Pranapada']['verdict']}. "
            f"Rudra={rm['rudra']} ({rm['rudra_sign']}), Maheswara={rm['maheswara']}."
        ),
        "upagraha_predictions": [
            {"point": u["point"], "house": u["house"], "sign": u["sign"], "prediction": f"{u['effect']} {u['v86_caveat']}"}
            for u in chart.upagraha_effects_bphs25
        ],
    }

    # --- TAB 9: 12-HOUSE BOOK-BACKED PREDICTIONS ---
    h12_act = {**chart.timing_marakas_raman1["house_timing_influencers_H1_H6"], **chart.gains_expenses_moksha_raman2["house_timing_influencers_H7_H12"]}
    bphs_pros_map = {x["house"]: x for x in chart.bhava_prosperity_bphs11}
    bphs_lord_map = {x["source_house"]: x for x in chart.bhava_lord_effects}
    house_book_preds = []
    for hn in range(1, 13):
        occ = [p for p in PLANETS_9 if planets[p]["house"] == hn]
        occ_txts = [f"{p} in H{hn}: {PLANET_IN_HOUSE_PREDICTIONS[p][hn]}" for p in occ]
        bl_eff = bphs_lord_map.get(hn, {})
        bp = bphs_pros_map.get(hn, {})
        bhe_list = chart.bphs_house_effects["by_house"].get(str(hn), chart.bphs_house_effects["by_house"].get(hn, []))
        act_pls = h12_act[f"H{hn}"]["primary_timing_planets"]

        special_note = ""
        if hn == 1:
            special_note = f"Rising Drekkana ({chart.rising_drekkana_swarupa_bj27['label']}): {chart.rising_drekkana_swarupa_bj27['iconography']} | Dominant Element/Guna: {chart.elements_gunas_bphs76_77['dominant_element']} / {chart.elements_gunas_bphs76_77['dominant_guna']}."
        elif hn == 2:
            fy = chart.wealth_siblings_raman1["financial_turning_years_ch5"]
            special_note = f"Indu Lagna ({indu['indu_sign']}): {indu['grade']} | Key Financial Ages (Drekkana #{fy['drekkana_1_to_3']}): {', '.join(str(x) for x in fy['important_years'])}."
        elif hn == 3:
            sib = chart.wealth_siblings_raman1["sibling_navamsa_count_ch6"]
            special_note = f"3rd Lord {sib['third_lord']} in Navamsa #{sib['third_lord_navamsa_number']} (B.V. Raman HTJ1 Ch. 6)."
        elif hn == 4:
            evp = chart.edu_vehicles_progeny_raman1
            special_note = f"Education Aptitudes: {', '.join(evp['education_aptitudes_ch7']) or 'Multidisciplinary'} | Vahana Yogas: {'; '.join(evp['vahana_yogas_ch7_10']) or 'Standard comfort'}."
        elif hn == 5:
            evp = chart.edu_vehicles_progeny_raman1
            pr12 = chart.progeny_sphutas_pd12
            special_note = f"Emotional Tattva: {evp['fifth_house_tattva_ch8']['temperament']} | Beeja: {pr12['beeja_sphuta_male']['fecundity']} | Kshetra: {pr12['kshetra_sphuta_female']['fecundity']} | Santhana Tithi: {pr12['santhana_tithi']['verdict']}."
        elif hn == 6:
            special_note = f"Ayurvedic Tridosha: {med['dominant_planet_constitution']['tridosha']} (Organ: {med['dominant_planet_constitution']['governed_organ']}; Seat: {med['lagna_disease_seat_ch9']})."
        elif hn == 7:
            mt2 = chart.marriage_timing_raman2
            special_note = f"Kuja/Malefic Dosha Units: {chart.dosha_units_raman2['total_dosha_units']}u | Marriage Jupiter Triggers: {mt2['jupiter_transit_points_p19']['L1_plus_L7']['formatted']} & {mt2['jupiter_transit_points_p19']['Moon_plus_L7']['formatted']} | Delays: {', '.join(mt2['delay_indicators']) or 'None'}."
        elif hn == 8:
            ay7 = chart.ayurdaya_systems_bj7
            cg = chart.chidra_maraka_units_raman2["seven_chidra_grahas_p111"]
            special_note = f"Longevity Benchmarks: Pindayu {ay7['pindayurdaya_bj7']['total_years_navamsa_lagna']:.1f}y, Satyacharya Amsayu {ay7['satyacharya_amsayurdaya_bj7']['total_years']:.1f}y | 22nd Drekkana Lord: {cg['4_22nd_drekkana_lord']} | 64th Navamsa(Mo) Lord: {cg['6_64th_navamsa_from_moon_lord']}."
        elif hn == 9:
            ft2 = chart.foreign_travel_father_raman2
            special_note = f"Homeland vs. Abroad: {ft2['homeland_vs_abroad_p218']['verdict']} | Paradesa Saham: {ft2['paradesa_saham_p229']['formatted']} | Purposes: {', '.join(ft2['foreign_travel_purposes_p218'])}."
        elif hn == 10:
            pr2 = chart.profession_raman2
            lv5 = chart.livelihood_pd5["by_reference"]["Lagna"]
            special_note = f"Primary Career Planet (HTJ2 Ch. 14): {pr2['primary_vocational_planet']} ({pr2['career_category']}) — {pr2['vocational_profile']}. Phaladeepika Ch. 5 D-9 Livelihood ({lv5['tenth_lord_d9_lord']}): {lv5['livelihood_indication']}"
        elif hn == 11:
            ge2 = chart.gains_expenses_moksha_raman2
            g_src = ", ".join(f"{list(x.keys())[0]} ({list(x.values())[0]})" for x in ge2["eleventh_house_gain_sources_ch15"]) or "Driven by 11th lord placement"
            special_note = f"Gain Channels (HTJ2 Ch. 15): {g_src}."
        elif hn == 12:
            ge2 = chart.gains_expenses_moksha_raman2
            special_note = f"Bhavartha Ratnakara H12 Fortune: {'; '.join(ge2['bhavartha_ratnakara_h12_fortunes_p422']) or 'Standard H12'} | Moksha Yogas: {'; '.join(ge2['moksha_spiritual_yogas_p422']) or 'Spiritual growth via 12th lord & Jupiter/Ketu'}."

        house_book_preds.append({
            "house": hn,
            "bhava_name": HOUSE_INFO[hn][0],
            "prosperity_verdict": bp.get("verdict", "Balanced"),
            "lord_in_house_bphs24": bl_eff.get("effect", ""),
            "occupant_predictions": occ_txts,
            "bphs_verse_highlights": [f"{x['title']}: {x['effect']}" for x in bhe_list[:3]],
            "special_book_insight": special_note,
            "timing_activators": act_pls,
        })
    t9_houses = {"by_house": house_book_preds}

    # --- TAB 10: TRANSITS & SADE SATI ---
    t10_transits = {"gochara_predictions": [], "sade_sati_guidance": ""}
    if transit_dict:
        ss = transit_dict.get("sade_sati_status", "")
        if "Rising" in ss:
            ss_txt = "Sade Sati Rising Phase (12th from Moon): Saturn asks for deliberate budgeting, restful sleep, inner decluttering, and laying patient groundwork — often brings foreign travel or behind-the-scenes restructuring (Phaladeepika Ch. 26 / B.V. Raman)."
        elif "Peak" in ss:
            ss_txt = "Sade Sati Peak Phase (1st / Janma Shani): Highest karmic maturity test — pace health, avoid impulsive decisions, and stay disciplined; hard work done now builds permanent foundations."
        elif "Setting" in ss:
            ss_txt = "Sade Sati Setting Phase (2nd from Moon): Gradual relief and consolidation — watch speech, family responsibilities, and disciplined financial savings as Saturn completes its 7.5-year lesson."
        elif "Dhaiya" in ss or "Panoti" in ss:
            ss_txt = f"{ss}: 2.5-year Saturn testing window — prioritize patience, health routines, and methodical work over shortcuts."
        else:
            ss_txt = f"{ss}: Clear of Sade Sati & Dhaiya — Saturn is not imposing peak lunar pressure right now."
        t10_transits["sade_sati_guidance"] = ss_txt
        for row in transit_dict.get("planets", []):
            p = row["planet"]
            hm = row["house_from_moon"]
            deg = float(row.get("longitude", 0.0)) % 30.0
            drek_win = "1st Decanate (0–10°: Sun/Mars peak)" if deg < 10 else ("2nd Decanate (10–20°: Jupiter/Venus peak)" if deg < 20 else "3rd Decanate (20–30°: Moon/Saturn peak)")
            base_pred = GOCHARA_PREDICTIONS_PD26.get(p, {}).get(hm, "")
            vedha_note = f" [Obstructed by Vedha from {row['vedha_by']} — results muted!]" if row.get("vedha_by") else ""
            t10_transits["gochara_predictions"].append({
                "planet": p, "house_from_moon": hm, "verdict": row["verdict"],
                "decanate_note": drek_win,
                "prediction": base_pred + vedha_note,
            })

    # --- TAB 11: VARSHAPHAL ---
    t11_varshaphal = {}
    if varshaphal_dict:
        mh = varshaphal_dict["muntha"]["house"]
        vl_lord = varshaphal_dict["varsha_lagna"]["lord"]
        yl = varshaphal_dict["varsheshwara"]
        yl_pvb = varshaphal_dict["panchavargeeya_bala"].get(yl, {})
        ty_list = varshaphal_dict.get("all_16_tajaka_yogas_pvr29") or varshaphal_dict.get("tajaka_yogas", [])
        ben_ty = [y["name"] for y in ty_list if y.get("nature") == "Benefic" or "Ithasala" in y["name"]]
        chal_ty = [y["name"] for y in ty_list if y.get("nature") == "Challenging" or "Eesarpha" in y["name"]]
        t11_varshaphal = {
            "year": varshaphal_dict["target_year"],
            "muntha_prediction": f"Muntha in House {mh} ({varshaphal_dict['muntha']['sign']}): {MUNTHA_HOUSE_PREDICTIONS.get(mh, '')} (Tajaka Neelakanthi / PVR Ch. 28).",
            "year_lord_prediction": (
                f"Year Lord (Varsheshwara) is {yl} with PVB = {yl_pvb.get('total', 0)}/20 ({yl_pvb.get('status', '')}) "
                f"and Varsha Lagna Lord is {vl_lord}. "
                + (
                    f"Strong Varsheshwara ({yl}) empowers smooth accomplishment, honors, and tangible progress throughout solar year {varshaphal_dict['target_year']}."
                    if float(yl_pvb.get("total", 0)) >= 10.0 else
                    f"Moderate Varsheshwara ({yl}) advises steady pacing, careful planning, and focusing on high-priority goals during solar year {varshaphal_dict['target_year']}."
                )
            ),
            "tajaka_yoga_summary": (
                f"Supportive applying Yogas ({len(ben_ty)}): {', '.join(ben_ty[:5]) or 'None'}. "
                f"Separating/caution Yogas ({len(chal_ty)}): {', '.join(chal_ty[:5]) or 'None'}."
            ),
        }

    # --- TAB 12: COMPATIBILITY ---
    mt2 = chart.marriage_timing_raman2
    du2 = chart.dosha_units_raman2
    match_pred = ""
    if match_res:
        sc = match_res["total_score"]
        rd = match_res.get("raman_dosha_comparison", {})
        match_pred = (
            f"Ashtakoota Score {sc}/36 ({match_res['verdict']}): "
            f"{match_res['kuja_dosha_match']}. {match_res['navamsa_synastry']} "
            + (f"B.V. Raman Quantitative Dosha Check: {rd.get('verdict', '')}." if rd else "")
        )
    t12_compat = {
        "natal_marriage_forecast": (
            f"7th House ({SIGNS[(asc_s + 6) % 12]}, Lord {SIGN_LORDS[(asc_s + 6) % 12]}) & Kalatrakaraka Venus (H{planets['Venus']['house']}, {planets['Venus']['dignity']}): "
            f"Kuja/Malefic Dosha total is {du2['total_dosha_units']}u (Lagna {du2['lagna_dosha_units']}u). "
            f"Jupiter transit triggers for marriage/relationship milestones: {mt2['jupiter_transit_points_p19']['L1_plus_L7']['formatted']} (L1+L7) and {mt2['jupiter_transit_points_p19']['Moon_plus_L7']['formatted']} (Moon+L7). "
            f"Delay factors: {', '.join(mt2['delay_indicators']) or 'None — smooth natural timing'}. "
            f"Dual-sign 7th-lord + Venus check: {'Present — nurture clear commitment' if mt2['dual_sign_L7_and_Venus'] else 'Single stable commitment indicator'} (B.V. Raman HTJ2 Ch. XI)."
        ),
        "partner_match_prediction": match_pred,
    }

    # --- TAB 13: REMEDIES ---
    ff34 = chart.fasting_finger_remedies_pvr34
    t13_remedies = {
        "spiritual_path_prediction": (
            f"Your Ishta Devata (12th from Karakamsa {chart.karakamsa['karakamsa_sign']}) is {chart.karakamsa['ishta_devata']['deity']} (ruled by {chart.karakamsa['ishta_devata']['planet']}). "
            f"Worship and contemplation of this form aligns your soul's deepest dharmic evolution (BPHS Ch. 33 / PVR Ch. 34)."
        ),
        "fasting_and_gem_prediction": (
            f"PVR Ch. 34 Weekday Fasting: Fast on {ff34['marriage_fasting_day']['recommended_weekday']}s (Upapada lord {ff34['marriage_fasting_day']['upapada_lord']}) for relationship harmony, "
            f"and {ff34['career_fasting_day']['recommended_weekday']}s (Rajyapada A10 lord {ff34['career_fasting_day']['rajyapada_lord']}) for career stability. "
            f"Wear functional-benefic gemstones strictly on Dharma (Ring), Artha (Middle), or Kama (Little) fingers — never strengthen Dusthana malefics with gemstones."
        ),
        "shanti_outcome": (
            f"BPHS Ch. 83 Curses active: {len(chart.curses_bphs83.get('curses', []))} | Ch. 85–94 Birth Doshas active: {len(chart.inauspicious_births_bphs85_94.get('doshas', []))}. "
            "Classical texts emphasize that sincere Dana (charity), Mantra Japa, and ethical conduct steadily neutralize karmic friction."
        ),
    }

    # --- TAB 15: GOLDEN PREDICTION PRINCIPLES ---
    t15_principles = [
        ("1. Promise First, Timing Second (B.V. Raman HTJ1 Ch. 1–2)", "A chart's D-1 Rasi shows the outer promise of an event, the relevant Divisional Chart (D-9 marriage, D-10 career, D-7 children) confirms its inner vitality, Dasas open the multi-year window, and Transits (Gochara) pull the trigger."),
        ("2. No Dasa, No Delivery (Jataka Chandrika Stanza 73)", "Even an exalted planet or grand Raja Yoga delivers its signature results primarily during its own Mahadasa, Antardasa, or Pratyantar — not continuously at all ages."),
        ("3. Weigh Three Factors for Every House (B.V. Raman & BPHS)", "Never judge a house from a single planet alone. Always weigh (a) the House itself & its occupants/aspects, (b) the House Lord's dignity & placement in D-1 and D-9, and (c) the natural Karaka (e.g., Jupiter for wealth/children, Venus for marriage, Sun for father, Moon for mother)."),
        ("4. Reconciling Mixed Indications (Bhatta Utpala & B.V. Raman)", "When one indicator is strong and another is strained (e.g., strong 4th house for property but afflicted Moon for mother), the strong factor flourishes while the afflicted factor requires conscious care — astrology indicates tendencies (Adrishta) that informed effort can elevate."),
    ]

    return {
        "overview": t1_overview,
        "candid": t2_candid,
        "vargas": t3_vargas,
        "strength": t4_strength,
        "ashtaka": t5_ashtaka,
        "dasas": t6_dasas,
        "yogas": t7_yogas,
        "special": t8_special,
        "houses": t9_houses,
        "transits": t10_transits,
        "varshaphal": t11_varshaphal,
        "compat": t12_compat,
        "remedies": t13_remedies,
        "principles": t15_principles,
    }
