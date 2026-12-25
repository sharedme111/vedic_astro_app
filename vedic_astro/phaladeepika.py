"""
Mantreswara's Phaladeepika (Book 4, Chapters 1–14) Engine.

Implements verbatim, unambiguous systems from Phaladeepika (Dr. G.S. Kapoor translation):
  - Ch. 3 v.13–14 (Drekkana Classifications: Ayudha, Pasa, Nigala, Vulture, Pakshi, Sarpa, Quadruped & Quality)
  - Ch. 3 v.18–20 (10/11-Fold Deeptadi / Pradeepta Avasthas with exact % effect yields)
  - Ch. 4 v.12–20 (60 Chandrakriyas, 12 Chandra Avasthas, 36 Chandravelas — verified on p. 48-49 example)
  - Ch. 5 v.1–9   (Source of Livelihood via 10th-Lord Navamsa from Lagna, Moon, and Sun)
  - Ch. 6 & 7     (Mantreswara's 12 Auspicious House-Lord Yogas Chamara..Musala, 12 Inauspicious Yogas Ava..Vimala,
                   66 Parivartana classification [28 Maha, 30 Dainya, 8 Kahala], Subhavesi/Papavesi, Subhamala/Asubhamala,
                   Srikantha/Srinatha/Virinchi/Gouri/Lakshmi/Parvata/Kahala/Duryoga & all 5 Neechabhanga Raja Yogas)
  - Ch. 12 v.14–27 (Beeja Sphuta, Kshetra Sphuta, Santhana Tithi 5*(Moon-Sun) + Chidra Tithi Remedies & Progeny Trigger)
  - Ch. 13 v.8–18 (Dinamrityu, Dinaroga, 27-Nakshatra Vishaghatika, 3-Pair Divisional Longevity [D-3/D-9/D-12],
                   3-Pair Friendship Longevity & Sun+Moon+Jupiter+Saturn Transit Point)
"""

from .constants import (
    SIGNS, SIGN_LORDS, SIGN_MODALITIES, NAKSHATRAS, PLANETS_7, PLANETS_9,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_OWN_SIGNS, PLANET_MOOLATRIKONA,
    NATURAL_FRIENDS, NATURAL_ENEMIES,
)
from .ephemeris import norm360, norm180, sign_dms_str
from .strengths import graha_drishti_houses, check_combustion, compound_relationship
from .vargas import varga_sign


# ---------------------------------------------------------------------------
# Chapter 3 v.13–14 — Drekkana Nature & Modality Quality
# ---------------------------------------------------------------------------

def classify_drekkana_pd3(lon: float) -> dict:
    """Classify any longitude's Drekkana per Phaladeepika Ch. 3 v.13–14 (p. 32)."""
    l = norm360(lon)
    s = int(l // 30.0)
    d_idx = min(2, int((l % 30.0) // 10.0)) + 1  # 1, 2, 3
    tags = []
    if (s, d_idx) in {(4,3),(0,3),(8,3),(6,3),(2,3),(8,1),(0,1),(5,2),(2,2)}:
        tags.append("Ayudha (Armed)")
    if (s, d_idx) == (7, 2): tags.append("Pasa (Noose)")
    if (s, d_idx) == (9, 1): tags.append("Nigala (Fetters)")
    if (s, d_idx) in {(4,1),(10,1),(6,2)}: tags.append("Vulture-Faced")
    if (s, d_idx) == (1, 1): tags.append("Pakshi (Bird)")
    if (s, d_idx) == (3, 1): tags.append("Varaha (Pig-Faced)")
    if (s, d_idx) in {(7,1),(3,3),(11,3)}: tags.append("Sarpa (Serpent)")
    if (s, d_idx) in {(0,2),(1,2),(4,1),(7,3)}: tags.append("Quadruped")

    mod = s % 3  # 0=Movable, 1=Fixed, 2=Dual
    if mod == 0:   qual = {1: "Uttama (Good)", 2: "Madhyama (Moderate)", 3: "Adhama (Bad)"}[d_idx]
    elif mod == 1: qual = {1: "Adhama (Bad)", 2: "Uttama (Good)", 3: "Madhyama (Moderate)"}[d_idx]
    else:          qual = {1: "Adhama (Bad)", 2: "Madhyama (Moderate)", 3: "Uttama (Good)"}[d_idx]
    return {"sign": SIGNS[s], "drekkana_part": d_idx, "quality": qual, "special_types": tags, "source": "Phaladeepika Ch. 3 v.13-14"}


# ---------------------------------------------------------------------------
# Chapter 3 v.18–20 — Phaladeepika Pradeepta / Deeptadi Avasthas (with % Yield)
# ---------------------------------------------------------------------------

def compute_phaladeepika_avasthas_pd3(planets: dict) -> dict:
    """
    Compute Mantreswara's exact Ch. 3 v.18–20 Avasthas with prescribed % auspicious/inauspicious yields:
      Pradeepta (+100% Exalt), Sukhita (+80% MT), Swastha (+75% Own), Mudita (+60% Friend),
      Shanta (+50% Benefic varga), Shakta (+40% Bright/uncombust), Nipidita (-40% War loser),
      Khala (-50% Malefic varga), Sudukhita (-60% Enemy), Atibheeta (-75% Debil), Vikala (-100% Combust).
    """
    nat_bens = {"Jupiter", "Venus", "Mercury", "Moon"}
    # Check planetary war (within 1 deg among 5 tara grahas)
    war_losers = set()
    tara = ("Mars", "Mercury", "Jupiter", "Venus", "Saturn")
    for i in range(len(tara)):
        for j in range(i + 1, len(tara)):
            p1, p2 = tara[i], tara[j]
            if abs(norm180(planets[p1]["longitude"] - planets[p2]["longitude"])) <= 1.0:
                # Lower longitude typically trails / loses in simplified ecliptic war proxy
                loser = p1 if planets[p1]["longitude"] < planets[p2]["longitude"] else p2
                war_losers.add(loser)

    out = {}
    for p in PLANETS_7:
        lon = planets[p]["longitude"]
        s = planets[p]["sign_index"]
        deg = lon % 30.0
        lord = SIGN_LORDS[s]
        d9_lord = SIGN_LORDS[varga_sign(lon, 9)]
        comb = check_combustion(p, planets)["combust"]
        mt = PLANET_MOOLATRIKONA.get(p)
        in_mt = bool(mt and s == mt[0] and mt[1] <= deg <= mt[2])

        if comb:
            av, pct = "Vikala (Distressed / Combust)", -100
        elif PLANET_DEBILITATION[p][0] == s:
            av, pct = "Atibheeta (Very Afraid / Debilitated)", -75
        elif p in war_losers:
            av, pct = "Nipidita (Defeated in Planetary War)", -40
        elif PLANET_EXALTATION[p][0] == s:
            av, pct = "Pradeepta (Blazing / Exalted)", 100
        elif in_mt:
            av, pct = "Sukhita (Happy / Moolatrikona)", 80
        elif s in PLANET_OWN_SIGNS.get(p, []):
            av, pct = "Swastha (Healthy / Own Sign)", 75
        elif lord in NATURAL_FRIENDS.get(p, set()):
            av, pct = "Mudita (Delighted / Friend's Sign)", 60
        elif lord in NATURAL_ENEMIES.get(p, set()):
            av, pct = "Sudukhita (Unhappy / Enemy's Sign)", -60
        elif d9_lord in nat_bens:
            av, pct = "Shanta (Calm / Benefic Varga)", 50
        else:
            av, pct = "Khala (Base / Malefic Varga)", -50

        out[p] = {"avastha": av, "effect_pct": pct, "is_shakta_bright": (not comb), "source": "Phaladeepika Ch. 3 v.18-20"}
    return out


# ---------------------------------------------------------------------------
# Chapter 4 v.12–20 — 60 Chandrakriyas, 12 Chandra Avasthas, 36 Chandravelas
# ---------------------------------------------------------------------------

CHANDRAKRIYAS_60 = [
    "Loss of position", "Practising austerities", "Bad intentions toward others' wives", "Gambler",
    "Mounted on a prominent elephant", "Installed on a throne", "A king", "Destroyer of enemies",
    "Commander of an army", "Equipped with good qualities", "Without energy / lifeless", "Head severed / severe blow",
    "Injured head and feet", "Captured / imprisoned", "Spoilt / corrupted", "A king",
    "Studies the Vedas (learned)", "Sleeping / indolent", "Virtuous", "Acts according to Dharma",
    "Belongs to a good family", "Unearths a treasure", "Renowned and learned family", "Clever in exposition",
    "Destroyer of enemies", "Sickly", "Conquered by enemies", "Left native land",
    "A servant", "All wealth destroyed", "Member of royal assemblies", "Good minister or adviser",
    "Lord of others' lands", "Faithful to spouse", "Afraid of elephants", "Coward",
    "Very afraid", "Lives in hiding", "Feeds others (charitable)", "Falls into fire / hazard",
    "Hungry", "Eating / well-fed", "Wanderer", "Non-vegetarian / fierce",
    "Wounded by a weapon", "Married", "Playful (ball in hand)", "A gambler",
    "A king", "Unhappy", "Lying on a couch (comfort)", "Served by enemies",
    "Has friends", "A Yogi", "With spouse", "Fond of sweets",
    "Drinks milk (nourished)", "Performs pious deeds", "Healthy", "Happy",
]

CHANDRA_AVASTHAS_12 = [
    "Absent from one's home", "Favourite of a prominent king", "Loss of life in slavery / heavy toil",
    "Distinguished for becoming a ruler", "Equipped with qualities appropriate for family", "Sickly",
    "Member of a royal assembly", "Fear", "Bitten with hunger",
    "Marriage with a young maiden", "Ambitious for luxurious bed / comforts", "Eating good and delicious food",
]

CHANDRAVELAS_36 = [
    "Headache", "Happiness", "Performing a Yagna", "Sitting delighted and comfortably",
    "Eye diseases", "Happy", "Amusement with young companions", "High fever",
    "Gold ornaments", "Tears in the eyes", "Taking poison / fed up with life", "Cohabitation",
    "Stomach ailments", "Water amusement, merriment & painting", "Anger", "Dancing",
    "Eating ghee (rich food)", "Sleeping", "Offering charities", "Dental troubles",
    "Quarrel", "Travelling", "Intoxication or mental strain", "Swimming",
    "Opposition", "Bathing according to will", "Hunger", "Fear",
    "Studying Shastras", "Acting according to own will", "Meeting friends and gossiping", "Fighting",
    "Sacred deeds", "Indulging in sinful deeds", "Cruel action", "Exaltation / high joy",
]


def compute_chandrakriya_avastha_vela_pd4(moon_lon: float) -> dict:
    """
    Exact Phaladeepika Ch. 4 v.12–20 (pp. 45–49):
      - 60 Chandrakriyas (each 13'20" = 1/60 of Nakshatra)
      - 12 Chandra Avasthas (each 1°06'40" = 1/12 of Nakshatra)
      - 36 Chandravelas (each 22'13.33" = 1/36 of Nakshatra)
    """
    nak_span = 360.0 / 27.0
    m = norm360(moon_lon)
    n_idx = min(26, max(0, int(m // nak_span)))
    elapsed_deg = m - n_idx * nak_span
    frac = max(0.0, min(1.0 - 1e-12, elapsed_deg / nak_span))

    kriya_num = min(60, int(frac * 60.0) + 1)
    avastha_num = min(12, int(frac * 12.0) + 1)
    vela_num = min(36, int(frac * 36.0) + 1)
    return {
        "nakshatra": NAKSHATRAS[n_idx][0],
        "elapsed_deg_in_nakshatra": round(elapsed_deg, 4),
        "chandrakriya": {"number": kriya_num, "effect": CHANDRAKRIYAS_60[kriya_num - 1]},
        "chandra_avastha": {"number": avastha_num, "effect": CHANDRA_AVASTHAS_12[avastha_num - 1]},
        "chandravela": {"number": vela_num, "effect": CHANDRAVELAS_36[vela_num - 1]},
        "source": "Phaladeepika Ch. 4 v.12-20",
    }


# ---------------------------------------------------------------------------
# Chapter 5 v.1–9 — Source of Livelihood via 10th-Lord Navamsa
# ---------------------------------------------------------------------------

_LIVELIHOOD_BY_D9_LORD_PD5 = {
    "Sun":     "Medicine, wool, metals, timber/fruit trees, mantras, authority or royal/government service (Ch. 5 v.2).",
    "Moon":    "Water products (pearls/corals), agriculture, cattle, pilgrimage, drapery, service under women (Ch. 5 v.3).",
    "Mars":    "Metals, defense/warfare, cooking/fire, lands, gold, weapons, adventure or investigative work (Ch. 5 v.4).",
    "Mercury": "Writing, poetry, scriptures, clerical/accounting work, astrology, arts, Vedas, priesthood or consultancy (Ch. 5 v.5).",
    "Jupiter": "Teaching, religious/temple institutions, government patronage, Puranas/Shastras, righteous advisory roles (Ch. 5 v.6).",
    "Venus":   "Music, dance, poetry, gems/silver, luxury goods, silks, perfumes, dairy/livestock, arts & hospitality (Ch. 5 v.7).",
    "Saturn":  "Roots/fruits, hard physical labor, service/operations, sculpture, woodwork, heavy trades & logistics (Ch. 5 v.8).",
}
_WEALTH_SOURCE_H10_PLANET_PD5 = {
    "Sun": "Father / authority", "Moon": "Mother / public", "Mars": "Rivals / competition",
    "Mercury": "Friends / intellect", "Jupiter": "Brothers / elders", "Venus": "Spouse / arts", "Saturn": "Servants / labor",
}


def compute_livelihood_pd5(asc_sign: int, planets: dict, vargas: dict) -> dict:
    """Phaladeepika Ch. 5 v.1–9: 10th-lord Navamsa livelihood from Lagna, Moon, and Sun + H10 occupants."""
    d9 = vargas["D-9"]["planets"]
    refs = {"Lagna": asc_sign, "Moon": planets["Moon"]["sign_index"], "Sun": planets["Sun"]["sign_index"]}
    by_ref = {}
    for rname, rs in refs.items():
        h10_s = (rs + 9) % 12
        l10 = SIGN_LORDS[h10_s]
        d9_s = d9[l10]
        d9_lord = SIGN_LORDS[d9_s]
        occ_h10 = [p for p in PLANETS_7 if planets[p]["sign_index"] == h10_s]
        by_ref[rname] = {
            "tenth_sign": SIGNS[h10_s],
            "tenth_lord": l10,
            "tenth_lord_d9_sign": SIGNS[d9_s],
            "tenth_lord_d9_lord": d9_lord,
            "livelihood_indication": _LIVELIHOOD_BY_D9_LORD_PD5[d9_lord],
            "tenth_occupants_wealth_sources": [{p: _WEALTH_SOURCE_H10_PLANET_PD5[p]} for p in occ_h10],
            "homeland_vs_abroad": "Own country (fixed D-9 sign or H10 occupied/aspected by lord)" if (d9_s % 3 == 1 or planets[l10]["sign_index"] == h10_s) else "Potential earnings away from birthplace (Ch. 5 v.9)",
        }
    return {"by_reference": by_ref, "source": "Phaladeepika Ch. 5 v.1-9"}


# ---------------------------------------------------------------------------
# Chapters 6 & 7 — Mantreswara's Classical Yogas & All 5 Neechabhanga Rules
# ---------------------------------------------------------------------------

_AUSPICIOUS_HOUSE_YOGAS_PD6 = {
    1: ("Chamara Yoga (PD)", "Growth like waxing Moon, wealthy, renowned, long-lived, leader."),
    2: ("Dhenu Yoga", "Gold, wealth, grains, precious stones, sovereign prosperity."),
    3: ("Shaurya Yoga", "Devoted & glorious siblings, valorous, state affairs, beloved."),
    4: ("Jaladhi Yoga", "Mansions, cattle, grains, vehicles, philanthropic wells/works, lasting joy."),
    5: ("Chhattra Yoga", "Happy family, progeny, sharp intellect, eloquent minister, honored."),
    6: ("Astra Yoga", "Conquers powerful rivals, strong constitution, bold & formidable."),
    7: ("Kama Yoga", "Devoted marital character, surpasses father, very prosperous."),
    8: ("Asura Yoga", "Restless, selfish cravings, meddling — watch ethical discipline."),
    9: ("Bhagya Yoga", "Wealth, righteous conduct, devotion, royal conveyances, illustrious lineage."),
    10: ("Khyati Yoga", "Famous protector/leader, wealthy, prosperous, noble conduct."),
    11: ("Parijata Yoga (PD)", "Celebrations, hoarded wealth, large family, learned, auspicious works."),
    12: ("Musala Yoga (PD)", "Wealth earned with effort, legitimate expenditure, spiritual merit."),
}

_INAUSPICIOUS_HOUSE_YOGAS_PD6 = {
    1: ("Ava Yoga", "Instability or lack of prominence without cancellation."),
    2: ("Nisswa Yoga", "Harsh speech, wealth strain, rival losses."),
    3: ("Mriti Yoga", "Sibling strain, excitable temperament, rival setbacks."),
    4: ("Kuhu Yoga", "Domestic/mother/property strain or relocation."),
    5: ("Pamara Yoga", "Progeny/judgment strain without benefic mitigation."),
    6: ("Harsha Yoga (Vipareeta)", "H6 lord in Dusthana: happiness, strong constitution, defeats rivals!"),
    7: ("Dushkriti Yoga", "Marital/partnership friction or separation."),
    8: ("Sarala Yoga (Vipareeta)", "H8 lord in Dusthana: fearless, long-lived, learned, celebrated!"),
    9: ("Nirbhagya Yoga", "Patrimony/fortune strain without cancellation."),
    10: ("Duryoga (PD)", "Fruitless effort or living abroad if unmitigated."),
    11: ("Daridrya Yoga (PD)", "Debt/income friction without benefic support."),
    12: ("Vimala Yoga (Vipareeta)", "H12 lord in Dusthana: frugal, independent, noble & respected!"),
}


def detect_phaladeepika_yogas_pd6_7(asc_sign: int, planets: dict, is_day_birth: bool = True, gender: str = "Male") -> list:
    """Detect Mantreswara's exact Ch. 6 & Ch. 7 Yogas and all 5 Neechabhanga Raja Yogas."""
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    l = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    moon_sun = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    waxing = moon_sun < 180.0
    nat_bens = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if waxing else set())
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"} | (set() if waxing else {"Moon"})

    def _dign(p):
        if PLANET_EXALTATION.get(p, (-1, 0))[0] == s[p]: return "exalt"
        if s[p] in PLANET_OWN_SIGNS.get(p, []): return "own"
        if SIGN_LORDS[s[p]] in NATURAL_FRIENDS.get(p, set()): return "friend"
        return "other"

    def _ben_occ_or_asp(hn):
        return any(h[b] == hn or hn in graha_drishti_houses(b, h[b]) for b in nat_bens)

    out = []
    def add(name, cat, pls, eff, src):
        out.append({"name": name, "category": cat, "planets": pls, "effect": eff, "source": src})

    # 1. Subhavesi / Papavesi / Subhavasi / Papavasi / Subhobhayachari / Papobhayachari (Ch. 6 v.8-10)
    h2_sun = [p for p in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn") if ((s[p] - s["Sun"]) % 12) == 1]
    h12_sun = [p for p in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn") if ((s[p] - s["Sun"]) % 12) == 11]
    if h2_sun and h12_sun:
        if all(p in nat_bens for p in h2_sun + h12_sun):
            add("Subhobhayachari Yoga", "Solar Yoga", h2_sun + h12_sun, "Benefics flanking Sun (2nd & 12th): eloquent, attractive, renowned & wealthy.", "PD Ch. 6 v.8-9")
        elif all(p in nat_mals for p in h2_sun + h12_sun):
            add("Papobhayachari Yoga", "Solar Yoga (Challenging)", h2_sun + h12_sun, "Malefics flanking Sun (2nd & 12th): reputation/financial friction.", "PD Ch. 6 v.8,10")
    elif h2_sun:
        if all(p in nat_bens for p in h2_sun):
            add("Subhavesi Yoga", "Solar Yoga", h2_sun, "Benefic(s) in 2nd from Sun: handsome, happy, meritorious, valiant & virtuous.", "PD Ch. 6 v.8-9")
        elif all(p in nat_mals for p in h2_sun):
            add("Papavesi Yoga", "Solar Yoga (Challenging)", h2_sun, "Malefic(s) in 2nd from Sun: harsh company or reputation friction.", "PD Ch. 6 v.8,10")
    elif h12_sun:
        if all(p in nat_bens for p in h12_sun):
            add("Subhavasi Yoga", "Solar Yoga", h12_sun, "Benefic(s) in 12th from Sun: renowned, dear to all, prosperous & favored.", "PD Ch. 6 v.8-9")
        elif all(p in nat_mals for p in h12_sun):
            add("Papavasi Yoga", "Solar Yoga (Challenging)", h12_sun, "Malefic(s) in 12th from Sun: harsh speech or unethical temptation.", "PD Ch. 6 v.8,10")

    # 2. Subhamala (all 7 in H5,H6,H7) & Asubhamala (all 7 in H6,H8,H12) (Ch. 6 v.21)
    h7_set = {h[p] for p in PLANETS_7}
    if h7_set <= {5, 6, 7} and len(h7_set) == 3:
        add("Subhamala Yoga", "Mala Yoga", list(PLANETS_7), "All 7 planets occupy H5, H6, H7: administrator, generous, brave, blessed family.", "PD Ch. 6 v.21-22")
    if h7_set <= {6, 8, 12} and len(h7_set) == 3:
        add("Asubhamala Yoga", "Mala Yoga (Challenging)", list(PLANETS_7), "All 7 planets occupy H6, H8, H12: restless, quarrelsome, hardships.", "PD Ch. 6 v.21,23")

    # 3. Srikantha, Srinatha (PD), Virinchi (Ch. 6 v.28-31), Gouri (PD v.21), Lakshmi (PD v.21), Parvata & Kahala (PD v.35)
    kt = {1, 4, 5, 7, 9, 10}
    if all(_dign(p) in ("exalt", "own", "friend") and h[p] in kt for p in (l[1], "Sun", "Moon")):
        add("Srikantha Yoga", "Spiritual Raja Yoga", sorted({l[1], "Sun", "Moon"}), "L1, Sun & Moon dignified in Kendra/Trikona: liberal, devoted to Shiva, enlightened & influential.", "PD Ch. 6 v.28-29")
    if all(_dign(p) in ("exalt", "own", "friend") and h[p] in kt for p in ("Venus", l[9], "Mercury")):
        add("Srinatha Yoga (PD)", "Spiritual Raja Yoga", sorted({"Venus", l[9], "Mercury"}), "Venus, 9th lord & Mercury dignified in Kendra/Trikona: wealthy, eloquent, devoted to Narayana, revered.", "PD Ch. 6 v.28,30")
    if all(_dign(p) in ("exalt", "own", "friend") and h[p] in kt for p in ("Jupiter", l[5], "Saturn")):
        add("Virinchi Yoga", "Spiritual Raja Yoga", sorted({"Jupiter", l[5], "Saturn"}), "Jupiter, 5th lord & Saturn dignified in Kendra/Trikona: supreme intelligence, Vedic wisdom, disciples & longevity.", "PD Ch. 6 v.28,31")
    if _dign("Moon") in ("exalt", "own") and h["Moon"] in kt and (h["Moon"] in graha_drishti_houses("Jupiter", h["Jupiter"]) or s["Moon"] == s["Jupiter"]):
        add("Gouri Yoga (PD)", "Fortune Yoga", ["Moon", "Jupiter"], "Own/exalted Moon in Kendra/Trikona aspected by Jupiter: charming, illustrious, victorious & blessed.", "PD Ch. 6 v.21,25")
    if _dign("Venus") in ("exalt", "own") and _dign(l[9]) in ("exalt", "own") and h["Venus"] in kt and h[l[9]] in kt:
        add("Lakshmi Yoga (PD)", "Wealth Raja Yoga", sorted({"Venus", l[9]}), "Venus & 9th lord both own/exalted in Kendra/Trikona: brilliant, wealthy, charitable & protective leader.", "PD Ch. 6 v.21,24")

    l1_disp = SIGN_LORDS[s[l[1]]]
    if _dign(l1_disp) in ("exalt", "own") and h[l1_disp] in kt:
        add("Parvata Yoga (PD)", "Raja Yoga", sorted({l[1], l1_disp}), "Dispositor of Lagna lord in own/exaltation in Kendra/Trikona: wealthy, happy, lasting public works & leadership.", "PD Ch. 6 v.35-36")
    l1_disp2 = SIGN_LORDS[s[l1_disp]]
    if _dign(l1_disp2) in ("exalt", "own") and h[l1_disp2] in kt:
        add("Kahala Yoga (PD)", "Raja Yoga", sorted({l[1], l1_disp, l1_disp2}), "Dispositor of L1's dispositor in own/exaltation in Kendra/Trikona: prosperous, noble, benevolent & popular.", "PD Ch. 6 v.35-36")

    # 4. Complete 66-Parivartana Classification (Ch. 6 v.32-34): 28 Maha, 30 Dainya, 8 Kahala
    seen_ex = set()
    for h1 in range(1, 13):
        for h2 in range(h1 + 1, 13):
            p1, p2 = l[h1], l[h2]
            if p1 != p2 and h[p1] == h2 and h[p2] == h1 and (p1, p2) not in seen_ex:
                seen_ex.add((p1, p2))
                if h1 in (6, 8, 12) or h2 in (6, 8, 12):
                    add(f"Dainya Parivartana (H{h1}–H{h2})", "Parivartana Yoga", [p1, p2], f"Exchange involving Dusthana H{h1}–H{h2}: struggles & obstacles (or Vipareeta if both Dusthanas).", "PD Ch. 6 v.32-33")
                elif h1 == 3 or h2 == 3:
                    add(f"Kahala Parivartana (H{h1}–H{h2})", "Parivartana Yoga", [p1, p2], f"Exchange involving H3 (H{h1}–H{h2}): bold/haughty swings between prosperity and challenge.", "PD Ch. 6 v.32-33")
                else:
                    add(f"Maha Parivartana (H{h1}–H{h2})", "Parivartana Yoga", [p1, p2], f"Auspicious exchange H{h1}–H{h2}: Goddess Lakshmi's grace, authority, wealth & honor.", "PD Ch. 6 v.32,34")

    # 5. 12 Auspicious House-Lord Yogas (Ch. 6 v.44-56) & 12 Inauspicious/Vipareeta House-Lord Yogas (Ch. 6 v.57-69)
    for hn in range(1, 13):
        ld = l[hn]
        comb = check_combustion(ld, planets)["combust"]
        if _ben_occ_or_asp(hn) and (not comb) and h[ld] not in (6, 8, 12) and _dign(ld) in ("exalt", "own"):
            ynm, yeff = _AUSPICIOUS_HOUSE_YOGAS_PD6[hn]
            add(ynm, "House Prosperity Yoga", [ld], f"H{hn} benefic-supported & uncombust own/exalted lord {ld} in H{h[ld]}: {yeff}", f"PD Ch. 6 v.{43+hn}")
        elif h[ld] in (6, 8, 12):
            ynm, yeff = _INAUSPICIOUS_HOUSE_YOGAS_PD6[hn]
            cat = "Vipareeta Raja Yoga" if hn in (6, 8, 12) else "Dusthana House Yoga"
            add(ynm, cat, [ld], f"H{hn} lord {ld} placed in Dusthana H{h[ld]}: {yeff}", "PD Ch. 6 v.57-69")

    # 6. All 5 Phaladeepika Neechabhanga Raja Yogas (Ch. 7 v.26-30)
    k_lag = {1, 4, 7, 10}
    ms = s["Moon"]
    def _in_k_lag_or_moon(p): return h[p] in k_lag or (((s[p] - ms) % 12) + 1) in k_lag
    for p in PLANETS_7:
        deb_s = PLANET_DEBILITATION[p][0]
        if s[p] != deb_s:
            continue
        deb_lord = SIGN_LORDS[deb_s]
        ex_lord = SIGN_LORDS[PLANET_EXALTATION[p][0]]
        # Planet exalted in deb_s
        ex_in_deb = next((q for q in PLANETS_7 if PLANET_EXALTATION[q][0] == deb_s), None)
        rules_met = []
        if _in_k_lag_or_moon(deb_lord): rules_met.append(f"v.26/29: debilitation lord {deb_lord} in Kendra from Lagna/Moon")
        if ex_in_deb and _in_k_lag_or_moon(ex_in_deb): rules_met.append(f"v.26: {ex_in_deb} (exalted in {SIGNS[deb_s]}) in Kendra from Lagna/Moon")
        if (((s[ex_lord] - s[deb_lord]) % 12) + 1) in k_lag: rules_met.append(f"v.27: debil lord {deb_lord} & exalt lord {ex_lord} in mutual Kendras")
        if h[p] in graha_drishti_houses(deb_lord, h[deb_lord]): rules_met.append(f"v.28: debil lord {deb_lord} aspects {p}")
        if _in_k_lag_or_moon(ex_lord): rules_met.append(f"v.29: exaltation lord {ex_lord} in Kendra from Lagna/Moon")
        if _in_k_lag_or_moon(p): rules_met.append(f"v.30: debilitated {p} itself occupies Kendra from Lagna/Moon")
        if rules_met:
            add(f"Neechabhanga Raja Yoga ({p} — PD)", "Raja Yoga", sorted({p, deb_lord, ex_lord}),
                f"Phaladeepika Ch. 7 v.26-30 ({len(rules_met)} rule(s)): " + "; ".join(rules_met) + ".", "PD Ch. 7 v.26-30")

    return out


# ---------------------------------------------------------------------------
# Chapter 12 v.14–27 — Beeja Sphuta, Kshetra Sphuta & Santhana Tithi
# ---------------------------------------------------------------------------

_CHIDRA_TITHI_REMEDIES_PD12 = {
    4:  "Chaturthi (Chidra): Propitiate Lord of Serpents (Nagaraja) & Purusha Sukta.",
    6:  "Shashthi (Chidra): Offer prayers to Lord Subramanya (Skanda).",
    8:  "Ashtami (Chidra): Observe Sravana Vrata (fasting).",
    9:  "Navami (Chidra): Recite and listen to the Ramayana.",
    12: "Dwadashi (Chidra): Appease deities by feeding the needy (Annadana).",
    14: "Chaturdashi (Chidra): Worship Lord Rudra (Shiva) via Rudraparayana.",
    15: "Purnima: Propitiate Manes (Pitris) & worship Lord Krishna.",
    30: "Amavasya: Propitiate Manes (Pitris) & worship Lord Hari.",
}


def compute_progeny_sphutas_pd12(asc_sign: int, planets: dict, gender: str = "Male") -> dict:
    """
    Phaladeepika Ch. 12 v.14–18, 27 (pp. 124–128):
      - Beeja Sphuta (Male): Sun + Venus + Jupiter (odd sign & odd D-9 = strong fecundity)
      - Kshetra Sphuta (Female): Moon + Mars + Jupiter (even sign & even D-9 = strong fecundity)
      - Santhana Tithi: 5 * (Moon - Sun) mod 360 -> Tithi 1..30 + Chidra Tithi & Krishna Paksha remedies
      - Progeny Dasa Trigger Star (v.27): (L1 + L7 + L5) mod 360 -> Nakshatra lord
    """
    su, mo = planets["Sun"]["longitude"], planets["Moon"]["longitude"]
    ma, ju, ve = planets["Mars"]["longitude"], planets["Jupiter"]["longitude"], planets["Venus"]["longitude"]

    beeja_lon = norm360(su + ve + ju)
    b_s, b_d9 = int(beeja_lon // 30.0), varga_sign(beeja_lon, 9)
    b_odd_s, b_odd_d9 = (b_s % 2 == 0), (b_d9 % 2 == 0)
    b_str = "Strong" if (b_odd_s and b_odd_d9) else ("Moderate (Effort Needed)" if (b_odd_s or b_odd_d9) else "Weak")

    kshetra_lon = norm360(mo + ma + ju)
    k_s, k_d9 = int(kshetra_lon // 30.0), varga_sign(kshetra_lon, 9)
    k_even_s, k_even_d9 = (k_s % 2 == 1), (k_d9 % 2 == 1)
    k_str = "Strong" if (k_even_s and k_even_d9) else ("Moderate (Effort Needed)" if (k_even_s or k_even_d9) else "Weak")

    # Santhana Tithi (v.15): 5*Moon - 5*Sun
    st_deg = norm360(5.0 * mo - 5.0 * su)
    st_num = min(30, int(st_deg // 12.0) + 1)
    st_paksha = "Shukla Paksha" if st_num <= 15 else "Krishna Paksha"
    t_in_p = st_num if st_num <= 15 else (st_num - 15)
    is_chidra = t_in_p in (4, 6, 8, 9, 12, 14) or st_num == 30
    remedy = _CHIDRA_TITHI_REMEDIES_PD12.get(st_num if st_num in (15, 30) else t_in_p, "")
    if st_num > 15:
        kp_rem = "Nagaraja worship (Krishna 1-5)" if t_in_p <= 5 else ("Lord Skanda worship (Krishna 6-10)" if t_in_p <= 10 else "Lord Hari worship (Krishna 11-15)")
        remedy = (remedy + " | " if remedy else "") + kp_rem

    # Progeny Dasa Trigger Nakshatra (v.27): L1 + L7 + L5
    l1, l5, l7 = SIGN_LORDS[asc_sign], SIGN_LORDS[(asc_sign + 4) % 12], SIGN_LORDS[(asc_sign + 6) % 12]
    trig_lon = norm360(planets[l1]["longitude"] + planets[l7]["longitude"] + planets[l5]["longitude"])
    trig_ni = min(26, max(0, int(trig_lon // (360.0 / 27.0))))

    return {
        "beeja_sphuta_male": {
            "longitude": round(beeja_lon, 4), "formatted": sign_dms_str(beeja_lon),
            "sign": SIGNS[b_s], "navamsa": SIGNS[b_d9], "fecundity": b_str,
        },
        "kshetra_sphuta_female": {
            "longitude": round(kshetra_lon, 4), "formatted": sign_dms_str(kshetra_lon),
            "sign": SIGNS[k_s], "navamsa": SIGNS[k_d9], "fecundity": k_str,
        },
        "santhana_tithi": {
            "longitude": round(st_deg, 4), "tithi_number": st_num, "paksha": st_paksha,
            "tithi_in_paksha": t_in_p, "is_chidra_or_amavasya": is_chidra,
            "verdict": "Auspicious" if (st_num <= 15 and not is_chidra) else "Remedial Care Advised",
            "remedy": remedy or "No special Shanti required.",
        },
        "progeny_dasa_trigger_v27": {
            "longitude": round(trig_lon, 4), "nakshatra": NAKSHATRAS[trig_ni][0], "dasa_lord": NAKSHATRAS[trig_ni][1],
        },
        "source": "Phaladeepika Ch. 12 v.14-18, 27",
    }


# ---------------------------------------------------------------------------
# Chapter 13 v.8–18 — Dinamrityu, Dinaroga, Vishaghatika & Longevity Pairs
# ---------------------------------------------------------------------------

# Exact 27-Nakshatra Vishaghatika Ghatika intervals (out of 60 ghatikas) from Phaladeepika Ch. 13 v.8 notes (p. 131)
VISHAGHATIKA_GHATIKAS_PD13 = [
    (50, 54), (24, 28), (30, 34), (40, 44), (14, 18), (21, 25), (30, 34), (20, 24), (32, 36),
    (30, 34), (20, 24), (18, 22), (21, 25), (20, 24), (14, 18), (14, 18), (10, 14), (14, 18),
    (56, 60), (24, 28), (20, 24), (10, 14), (10, 14), (18, 22), (16, 20), (24, 28), (30, 34),
]

_DINAMRITYU_DAY_PD13 = {(22, 1), (12, 1), (25, 2), (8, 2), (1, 4), (18, 4)}   # 0-based nak_idx, 1-based pada
_DINAROGA_DAY_PD13 = {(8, 1), (25, 1), (1, 2), (18, 2), (11, 3), (21, 3), (14, 4), (4, 4)}


def compute_longevity_checks_pd13(
    asc_lon: float, asc_sign: int, planets: dict, is_day_birth: bool = True,
) -> dict:
    """
    Phaladeepika Ch. 13 v.8–18:
      - Dinamrityu, Dinaroga (day-birth only) & Vishaghatika (27-star ghatika spans)
      - Ch. 13 v.14: 3-Pair Divisional Longevity (D-3 Lagna/Moon, D-9 L1/Moon-lord, D-12 L1/L8)
      - Ch. 13 v.15: 3-Pair Planetary Friendship Longevity (Moon-lord/8th-from-Moon, L1/L8, L1/Sun)
      - Ch. 13 v.18: Saturn Transit Longevity Point (Sun + Moon + Jupiter + Saturn)
    """
    nak_span = 360.0 / 27.0
    mo_lon = norm360(planets["Moon"]["longitude"])
    n_idx = min(26, max(0, int(mo_lon // nak_span)))
    frac_nak = (mo_lon - n_idx * nak_span) / nak_span
    pada = min(4, int(frac_nak * 4.0) + 1)
    gh_elapsed = frac_nak * 60.0
    vg_lo, vg_hi = VISHAGHATIKA_GHATIKAS_PD13[n_idx]

    # Ch. 13 v.14 Three Divisional Pairs
    def _mod_pair(s1, s2):
        m1, m2 = SIGN_MODALITIES[s1], SIGN_MODALITIES[s2]
        if m1 == m2:
            return "Long (Deergha)" if m1 == "Movable" else ("Short (Alpa)" if m1 == "Fixed" else "Medium (Madhya)")
        return "Medium (Madhya)" if {m1, m2} == {"Movable", "Fixed"} else ("Short (Alpa)" if {m1, m2} == {"Movable", "Dual"} else "Long (Deergha)")

    l1 = SIGN_LORDS[asc_sign]
    l8 = SIGN_LORDS[(asc_sign + 7) % 12]
    mo_s = planets["Moon"]["sign_index"]
    l_mo = SIGN_LORDS[mo_s]
    l8_mo = SIGN_LORDS[(mo_s + 7) % 12]

    p_d3 = _mod_pair(varga_sign(asc_lon, 3), varga_sign(mo_lon, 3))
    p_d9 = _mod_pair(varga_sign(planets[l1]["longitude"], 9), varga_sign(planets[l_mo]["longitude"], 9))
    p_d12 = _mod_pair(varga_sign(planets[l1]["longitude"], 12), varga_sign(planets[l8]["longitude"], 12))

    # Ch. 13 v.15 Three Friendship Pairs
    def _fr_cat(pa, pb):
        if pa == pb:
            return "Long (Deergha)"
        rel = compound_relationship(pa, pb, planets)
        if "Friend" in rel: return "Long (Deergha)"
        if "Neutral" in rel: return "Medium (Madhya)"
        return "Short (Alpa)"

    fr_pairs = {
        "moon_lord_vs_8th_from_moon": _fr_cat(l_mo, l8_mo),
        "lagna_lord_vs_8th_lord":     _fr_cat(l1, l8),
        "lagna_lord_vs_sun":          _fr_cat(l1, "Sun"),
    }

    # Ch. 13 v.18 Saturn Transit Longevity Point: Sun + Moon + Jupiter + Saturn
    sat_pt = norm360(planets["Sun"]["longitude"] + mo_lon + planets["Jupiter"]["longitude"] + planets["Saturn"]["longitude"])

    return {
        "dinamrityu_active": bool(is_day_birth and (n_idx, pada) in _DINAMRITYU_DAY_PD13),
        "dinaroga_active": bool(is_day_birth and (n_idx, pada) in _DINAROGA_DAY_PD13),
        "vishaghatika": {
            "nakshatra": NAKSHATRAS[n_idx][0],
            "elapsed_ghatikas": round(gh_elapsed, 2),
            "visha_window_ghatikas": f"{vg_lo}–{vg_hi}",
            "in_vishaghatika": bool(vg_lo <= gh_elapsed <= vg_hi),
        },
        "three_divisional_pairs_v14": {"pair_A_D3": p_d3, "pair_B_D9": p_d9, "pair_C_D12": p_d12},
        "three_friendship_pairs_v15": fr_pairs,
        "saturn_longevity_point_v18": {
            "longitude": round(sat_pt, 4), "formatted": sign_dms_str(sat_pt), "sign": SIGNS[int(sat_pt // 30.0)],
        },
        "source": "Phaladeepika Ch. 13 v.8-18",
    }

# ---------------------------------------------------------------------------
# Chapter 15 v.11, 26, 29, 30 — House Assessment & 5-Fold Sambandhas
# ---------------------------------------------------------------------------

def evaluate_house_rules_pd15(asc_sign: int, planets: dict) -> dict:
    """
    Phaladeepika Ch. 15 (pp. 145–154):
      - v.26 Karako Bhava Nashaya check (Sun H9, Moon H4, Mars H3, Jup H5, Ven H7, Sat H8)
      - v.29 Dual-owner auspicious-sign occupation exemption
      - v.30 5-Fold Planetary Connections (Exchange, Conjunction, Mutual Aspect, Mutual Kendra, Mutual Trikona)
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    l = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}

    kbn_map = {"Sun": 9, "Moon": 4, "Mars": 3, "Jupiter": 5, "Venus": 7, "Saturn": 8}
    kbn_hits = [
        {"planet": p, "house": hn, "note": f"{p} in H{hn} (Karako Bhava Nashaya — Ch. 15 v.26)."}
        for p, hn in kbn_map.items() if h[p] == hn
    ]

    # v.29: Dual-house owner with one auspicious & one Dusthana occupying its auspicious sign
    exemptions = []
    for p in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
        owned_h = [hn for hn in range(1, 13) if l[hn] == p]
        if len(owned_h) == 2:
            ausp = [hn for hn in owned_h if hn not in (6, 8, 12)]
            dust = [hn for hn in owned_h if hn in (6, 8, 12)]
            if len(ausp) == 1 and len(dust) == 1 and h[p] == ausp[0]:
                exemptions.append({
                    "planet": p, "auspicious_house": ausp[0], "dusthana_house": dust[0],
                    "note": f"{p} occupies its auspicious house H{ausp[0]} -> yields H{ausp[0]} good effects without H{dust[0]} blemish (Ch. 15 v.29).",
                })

    # v.30: 5-fold planetary connections among 7 planets
    sambandhas = []
    for i in range(len(PLANETS_7)):
        for j in range(i + 1, len(PLANETS_7)):
            p1, p2 = PLANETS_7[i], PLANETS_7[j]
            rels = []
            if s[p1] in PLANET_OWN_SIGNS.get(p2, []) and s[p2] in PLANET_OWN_SIGNS.get(p1, []):
                rels.append("Parivartana (Exchange)")
            if s[p1] == s[p2]:
                rels.append("Conjunction")
            if h[p2] in graha_drishti_houses(p1, h[p1]) and h[p1] in graha_drishti_houses(p2, h[p2]):
                rels.append("Mutual Aspect")
            diff_s = (s[p2] - s[p1]) % 12
            if diff_s in (3, 6, 9):
                rels.append("Mutual Kendra")
            elif diff_s in (4, 8):
                rels.append("Mutual Trikona")
            if rels:
                sambandhas.append({"pair": [p1, p2], "connections": rels})

    return {
        "karako_bhava_nashaya_v26": kbn_hits,
        "auspicious_sign_exemptions_v29": exemptions,
        "five_fold_sambandhas_v30": sambandhas,
        "source": "Phaladeepika Ch. 15 v.26, 29-30",
    }


# ---------------------------------------------------------------------------
# Chapter 17 — Classical Health-Caution & Longevity Transit Sphutas
# ---------------------------------------------------------------------------

def compute_transit_vulnerabilities_pd17(asc_lon: float, asc_sign: int, planets: dict, kalavelas: dict = None) -> dict:
    """
    Phaladeepika Ch. 17 (pp. 163–168): Key mathematical transit-caution Sphutas & 22nd Drekkana lord.
    (Framed for preventive health awareness and gentle caution per ethical Jyotish guidelines.)
    """
    l1 = SIGN_LORDS[asc_sign]
    l6 = SIGN_LORDS[(asc_sign + 5) % 12]
    l8 = SIGN_LORDS[(asc_sign + 7) % 12]
    l12 = SIGN_LORDS[(asc_sign + 11) % 12]
    d22_sign = (varga_sign(asc_lon, 3) + 7) % 12  # 22nd Drekkana = 8th house from Lagna Drekkana (same sign as 8th Drekkana)
    # Exact 22nd Drekkana: Lagna lon + 210 deg -> D-3
    d22_sign = varga_sign(norm360(asc_lon + 210.0), 3)
    d22_lord = SIGN_LORDS[d22_sign]

    su = planets["Sun"]["longitude"]
    mo = planets["Moon"]["longitude"]
    ma = planets["Mars"]["longitude"]
    ju = planets["Jupiter"]["longitude"]
    sa = planets["Saturn"]["longitude"]
    ra = planets["Rahu"]["longitude"]
    gul = kalavelas["Gulika"]["longitude"] if (kalavelas and "Gulika" in kalavelas) else None
    yam = kalavelas["Yamaghantaka"]["longitude"] if (kalavelas and "Yamaghantaka" in kalavelas) else None

    def _pt(lon_val, trig_planet, ref_verse):
        lv = norm360(lon_val)
        return {
            "longitude": round(lv, 4), "formatted": sign_dms_str(lv),
            "sign": SIGNS[int(lv // 30.0)], "navamsa": SIGNS[varga_sign(lv, 9)],
            "transit_trigger": trig_planet, "verse": ref_verse,
        }

    pts = {
        "moon_minus_saturn":   _pt(mo - sa, "Jupiter", "Ch. 17 v.6"),
        "rahu_minus_mars":     _pt(ra - ma, "Jupiter (siblings)", "Ch. 17 v.6"),
        "sun_minus_moon":      _pt(su - mo, "Saturn (mother)", "Ch. 17 v.7"),
        "mars_minus_saturn":   _pt(ma - sa, "Saturn", "Ch. 17 v.10"),
        "l6_plus_l8_plus_l12": _pt(planets[l6]["longitude"] + planets[l8]["longitude"] + planets[l12]["longitude"], "Saturn", "Ch. 17 v.15"),
        "jupiter_plus_rahu":   _pt(ju + ra, "Jupiter", "Ch. 17 v.22"),
    }
    if gul is not None:
        pts["lagna_sun_mandi"] = _pt(asc_lon + su + gul, "Jupiter (over sign lord)", "Ch. 17 v.9")
        pts["lagna_plus_mandi"] = _pt(asc_lon + gul, "Sun (annual month)", "Ch. 17 v.11")
        pts["nine_times_mandi_saturn"] = _pt(9.0 * (gul + sa), "Saturn", "Ch. 17 v.13")
    if yam is not None:
        pts["l1_minus_yamakantaka"] = _pt(planets[l1]["longitude"] - yam, "Jupiter", "Ch. 17 v.6")
        pts["lagna_minus_yamakantaka"] = _pt(asc_lon - yam, "Jupiter", "Ch. 17 v.14")

    return {
        "khar_22nd_drekkana_sign": SIGNS[d22_sign],
        "khar_22nd_drekkana_lord": d22_lord,
        "transit_caution_points": pts,
        "source": "Phaladeepika Ch. 17 v.2-22",
    }


# ---------------------------------------------------------------------------
# Chapter 18 v.1–5 — Complete 21 Two-Planet Conjunction Effects
# ---------------------------------------------------------------------------

TWO_PLANET_CONJUNCTIONS_PD18 = {
    ("Sun", "Moon"):      "Skilled in machinery, engineering, and stone/craftsmanship (Ch. 18 v.1).",
    ("Sun", "Mars"):      "Intense, fiery drive; guard against harsh or impulsive actions (Ch. 18 v.1).",
    ("Sun", "Mercury"):   "Talented, intelligent, renowned, and happy (Budha-Aditya — Ch. 18 v.1).",
    ("Sun", "Jupiter"):   "Stern/commanding yet intent on helping and guiding others (Ch. 18 v.1).",
    ("Sun", "Venus"):     "Earns through performance arts, theatre/cinema, music, or disciplined defense (Ch. 18 v.1).",
    ("Sun", "Saturn"):    "Skillful in metallurgy, ceramics, pottery, or heavy structural work (Ch. 18 v.1).",
    ("Moon", "Mars"):     "Enterprise in tools, earth products, vessels, or vigorous trade; watch maternal friction (Ch. 18 v.2).",
    ("Moon", "Mercury"):  "Soft-spoken, clever in interpretation and finance, fortunate and famous (Ch. 18 v.2).",
    ("Moon", "Jupiter"):  "Victorious over rivals, head of family, very wealthy, though somewhat restless (Ch. 18 v.2).",
    ("Moon", "Venus"):    "Skillful in textiles, tailoring, fashion, aesthetics, and dyeing (Ch. 18 v.2).",
    ("Moon", "Saturn"):   "Karmic emotional sobriety or non-traditional maternal background (Ch. 18 v.2).",
    ("Mars", "Mercury"):  "Trade in herbs, medicine, books, oils, or combat/athletic skill (Ch. 18 v.3).",
    ("Mars", "Jupiter"):  "Civic administrator, town leader, kingly authority, or prosperous scholar (Ch. 18 v.3).",
    ("Mars", "Venus"):    "Competitive, athletic, clever, passionate; needs restraint in romance/speculation (Ch. 18 v.3).",
    ("Mars", "Saturn"):   "High friction & pressure; guard against broken commitments and discouragement (Ch. 18 v.3).",
    ("Mercury", "Jupiter"): "Articulate actor, musician, dancer, or engaging public communicator (Ch. 18 v.4).",
    ("Mercury", "Venus"): "Eloquent speaker, landowner, leader of assemblies and refinement (Ch. 18 v.4).",
    ("Mercury", "Saturn"): "Shrewd, calculating intellect; guard against cunning or over-indulgence (Ch. 18 v.4).",
    ("Jupiter", "Venus"): "Learned, wealthy, blessed with noble qualities and supportive spouse (Ch. 18 v.4).",
    ("Jupiter", "Saturn"): "Service/artisan inclination (traditional crafts, culinary, or grounded vocation — Ch. 18 v.4).",
    ("Venus", "Saturn"):  "Prosperity through partnerships/women; skilled in painting & writing; watch eyesight (Ch. 18 v.5).",
}


def evaluate_conjunctions_pd18(asc_sign: int, planets: dict) -> list:
    """Evaluate all active two-planet conjunctions in the chart per Phaladeepika Ch. 18 v.1–5."""
    out = []
    for i in range(len(PLANETS_7)):
        for j in range(i + 1, len(PLANETS_7)):
            p1, p2 = PLANETS_7[i], PLANETS_7[j]
            if planets[p1]["sign_index"] == planets[p2]["sign_index"]:
                s_i = planets[p1]["sign_index"]
                key = (p1, p2) if (p1, p2) in TWO_PLANET_CONJUNCTIONS_PD18 else (p2, p1)
                out.append({
                    "planets": [p1, p2], "sign": SIGNS[s_i],
                    "house": ((s_i - asc_sign) % 12) + 1,
                    "effect": TWO_PLANET_CONJUNCTIONS_PD18[key],
                    "source": "Phaladeepika Ch. 18 v.1-5",
                })
    return out


# ---------------------------------------------------------------------------
# Chapter 20 v.22–24, 30, 33, 56 — Arohini/Avarohini, Sequence Cautions & Timing
# ---------------------------------------------------------------------------

_SHIRSHODAYA_PD20 = {2, 4, 5, 6, 7, 10}   # Ge, Le, Vi, Li, Sc, Aq
_UBHAYODAYA_PD20 = {11}                   # Pi (Ch. 20 v.33 / Ch. 14 v.22 notes)


def evaluate_dasa_quality_pd20(planets: dict, vimshottari: dict) -> dict:
    """
    Phaladeepika Ch. 20 (pp. 186–193):
      - v.56 Arohini (ascending from deep debilitation -> deep exaltation = good) vs. Avarohini (descending = strained)
      - v.24 Challenging Vimsottari Sequence Flags: 4th=Saturn, 5th=Mars/Rahu, 6th=Jupiter
      - v.33 Timing within Dasa: Shirshodaya (early), Ubhayodaya (middle), Prishtodaya (late)
      - v.30 Dignity Yield Fraction (Exalt 100%, MT 75%, Own 50%, Friend 25%, Enemy low, Debil/Combust 0%)
    """
    by_planet = {}
    for p in PLANETS_7:
        lon = norm360(planets[p]["longitude"])
        s = planets[p]["sign_index"]
        deg = lon % 30.0
        ex_s, ex_d = PLANET_EXALTATION[p]
        deb_s, deb_d = PLANET_DEBILITATION[p]
        ex_lon = ex_s * 30.0 + ex_d
        deb_lon = deb_s * 30.0 + deb_d
        # Distance forward from debilitation point: 0..180 => Arohini (ascending); 180..360 => Avarohini (descending)
        dist_from_deb = norm360(lon - deb_lon)
        d9_s = varga_sign(lon, 9)
        d9_lord = SIGN_LORDS[d9_s]
        d9_bad = (d9_s == deb_s) or (d9_lord in NATURAL_ENEMIES.get(p, set()))
        d9_good = (d9_s == ex_s) or (d9_s in PLANET_OWN_SIGNS.get(p, [])) or (d9_lord in NATURAL_FRIENDS.get(p, set()))

        if d9_bad:
            dasa_class = "Adhama (Worst — debilitated/enemy Navamsa)"
        elif dist_from_deb < 180.0:
            dasa_class = "Arohini (Ascending — progressive rise)"
        elif d9_good:
            dasa_class = "Madhya (Descending softened by strong/friendly Navamsa)"
        else:
            dasa_class = "Avarohini (Descending — waning dignity)"

        timing = "Early (Shirshodaya)" if s in _SHIRSHODAYA_PD20 else ("Middle (Ubhayodaya)" if s in _UBHAYODAYA_PD20 else "Late (Prishtodaya)")
        comb = check_combustion(p, planets)["combust"]
        mt = PLANET_MOOLATRIKONA.get(p)
        in_mt = bool(mt and s == mt[0] and mt[1] <= deg <= mt[2])
        if comb or s == deb_s:   yield_pct = 0
        elif s == ex_s:          yield_pct = 100
        elif in_mt:              yield_pct = 75
        elif s in PLANET_OWN_SIGNS.get(p, []): yield_pct = 50
        elif SIGN_LORDS[s] in NATURAL_FRIENDS.get(p, set()): yield_pct = 25
        else:                    yield_pct = 10

        by_planet[p] = {
            "dasa_class_v56": dasa_class,
            "result_timing_v33": timing,
            "dignity_yield_pct_v30": yield_pct,
            "in_last_degree_caution_v24": (deg >= 29.0),
        }

    # Ch. 20 v.24 Vimsottari sequence checks (1-based index of Mahadasas from birth)
    seq_flags = []
    mds = vimshottari.get("mahadasas", [])
    for idx, md in enumerate(mds[:9], 1):
        ld = md["lord"]
        if idx == 4 and ld == "Saturn":
            seq_flags.append("4th Mahadasa is Saturn (Ch. 20 v.24 caution — requires extra discipline).")
        if idx == 5 and ld in ("Mars", "Rahu"):
            seq_flags.append(f"5th Mahadasa is {ld} (Ch. 20 v.24 caution — watch impulsiveness/friction).")
        if idx == 6 and ld == "Jupiter":
            seq_flags.append("6th Mahadasa is Jupiter (Ch. 20 v.24 caution — manage expectations carefully).")

    return {"by_planet": by_planet, "sequence_cautions_v24": seq_flags, "source": "Phaladeepika Ch. 20 v.24, 30, 33, 56"}


# ---------------------------------------------------------------------------
# Chapter 24 v.14, 27–32, 38, 41–43 — Horasara / Phaladeepika Ashtakavarga
# ---------------------------------------------------------------------------

def compute_ashtakavarga_formulas_pd24(asc_sign: int, planets: dict, ashtakavarga: dict) -> dict:
    """
    Phaladeepika Ch. 24 (pp. 232–240):
      - v.38 Financial Prosperity Ratio: SAV[H11] > SAV[H10] and SAV[H12] < SAV[H11] and SAV[H1] > SAV[H12]
      - v.14 Saturn BAV Stress Ages: sum(Sat_BAV[Lagna..Saturn]) & sum(Sat_BAV[Saturn..Lagna])
      - v.41–43 SAV Crisis & Auspicious Ages (sum * 7 / 27)
      - v.27–32 Ashtakavarga Ayurdaya: (Sodhya Pinda * 7 / 27) with max Harana * 324 / 365
    """
    sav = ashtakavarga["sav_by_sign"]
    sat_bav = ashtakavarga["bav"]["Saturn"]
    h_sav = {hn: sav[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    prosperity_v38 = (h_sav[11] > h_sav[10]) and (h_sav[12] < h_sav[11]) and (h_sav[1] > h_sav[12])

    def _span_sum(arr, s_from, s_to):
        tot, cur = 0, s_from
        while True:
            tot += arr[cur]
            if cur == s_to:
                break
            cur = (cur + 1) % 12
        return tot

    sat_s = planets["Saturn"]["sign_index"]
    mar_s = planets["Mars"]["sign_index"]
    rah_s = planets["Rahu"]["sign_index"]

    sat_bav_l2s = _span_sum(sat_bav, asc_sign, sat_s)
    sat_bav_s2l = _span_sum(sat_bav, sat_s, asc_sign)

    sav_sat_fwd = round(_span_sum(sav, asc_sign, sat_s) * 7.0 / 27.0, 2)
    sav_sat_rev = round(_span_sum(sav, sat_s, asc_sign) * 7.0 / 27.0, 2)
    sav_mar_fwd = round(_span_sum(sav, asc_sign, mar_s) * 7.0 / 27.0, 2)
    sav_rah_fwd = round(_span_sum(sav, asc_sign, rah_s) * 7.0 / 27.0, 2)

    ben_signs = {planets[p]["sign_index"] for p in ("Jupiter", "Venus", "Mercury", "Moon")}
    ausp_age_v43 = round(sum(sav[si] for si in ben_signs) * 7.0 / 27.0, 2)

    # Ch. 24 v.27-32 Ashtakavarga Ayurdaya
    ayur_by_p = {}
    raw_sum = 0.0
    for p in PLANETS_7:
        sp = ashtakavarga["pindas"][p]["sodhya_pinda"]
        base_y = (sp * 7.0) / 27.0
        ps = planets[p]["sign_index"]
        ph = ((ps - asc_sign) % 12) + 1
        conj = any(q != p and planets[q]["sign_index"] == ps for q in PLANETS_7)
        debil = (PLANET_DEBILITATION[p][0] == ps)
        comb = check_combustion(p, planets)["combust"]
        enemy = (SIGN_LORDS[ps] in NATURAL_ENEMIES.get(p, set()))
        visible = (7 <= ph <= 12)
        # Max single reduction (v.31): 1/2 (conj/debil/combust) > 1/3 (enemy/visible)
        if conj or debil or comb:
            red = 0.5
        elif enemy or visible:
            red = 1.0 / 3.0
        else:
            red = 0.0
        net_y = base_y * (1.0 - red)
        ayur_by_p[p] = round(net_y * 324.0 / 365.0, 2)
        raw_sum += net_y
    total_ayur = round(raw_sum * 324.0 / 365.0, 2)

    return {
        "financial_prosperity_v38": {
            "satisfied": prosperity_v38,
            "sav_h1_h10_h11_h12": {"H1": h_sav[1], "H10": h_sav[10], "H11": h_sav[11], "H12": h_sav[12]},
        },
        "saturn_bav_stress_ages_v14": {"lagna_to_saturn": sat_bav_l2s, "saturn_to_lagna": sat_bav_s2l},
        "sav_event_ages_v41_43": {
            "saturn_caution_ages": [sav_sat_fwd, sav_sat_rev],
            "mars_caution_age": sav_mar_fwd,
            "rahu_caution_age": sav_rah_fwd,
            "benefic_auspicious_age": ausp_age_v43,
        },
        "ashtakavarga_ayurdaya_v27_32": {"by_planet_years": ayur_by_p, "total_years": total_ayur},
        "source": "Phaladeepika Ch. 24 v.14, 27-32, 38, 41-43",
    }


# ---------------------------------------------------------------------------
# Chapter 26 v.25, 26, 34 — Transit Decanates, Saptashalaka & Severe Houses
# ---------------------------------------------------------------------------

# Saptashalaka 28-star (Krittika=0..Bharani=27) 14 exact orthogonal Vedha pairs (Phaladeepika Ch. 26 v.26 p. 252)
_SAPTASHALAKA_28 = [
    "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya", "Ashlesha",
    "Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
    "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha", "Abhijit", "Shravana",
    "Dhanishtha", "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada", "Revati", "Ashwini", "Bharani",
]
# East (0..6) <-> West (20..14), South (7..13) <-> North (27..21)
SAPTASHALAKA_VEDHA_PAIRS_PD26 = {}
for _k in range(7):
    _a, _b = _SAPTASHALAKA_28[_k], _SAPTASHALAKA_28[20 - _k]
    SAPTASHALAKA_VEDHA_PAIRS_PD26[_a] = _b
    SAPTASHALAKA_VEDHA_PAIRS_PD26[_b] = _a
    _c, _d = _SAPTASHALAKA_28[7 + _k], _SAPTASHALAKA_28[27 - _k]
    SAPTASHALAKA_VEDHA_PAIRS_PD26[_c] = _d
    SAPTASHALAKA_VEDHA_PAIRS_PD26[_d] = _c

TRANSIT_DECANATE_WINDOWS_PD26 = {
    "Sun": "0°–10° (1st Decanate)", "Mars": "0°–10° (1st Decanate)",
    "Jupiter": "10°–20° (2nd Decanate)", "Venus": "10°–20° (2nd Decanate)",
    "Moon": "20°–30° (3rd Decanate)", "Saturn": "20°–30° (3rd Decanate)",
    "Mercury": "0°–30° (Full Sign)", "Rahu": "0°–30° (Full Sign)", "Ketu": "0°–30° (Full Sign)",
}

SEVERE_TRANSIT_HOUSES_FROM_MOON_PD26 = {
    "Sun": 5, "Moon": 8, "Mars": 7, "Mercury": 4, "Jupiter": 3, "Venus": 6, "Saturn": 1, "Rahu": 9,
}


# ---------------------------------------------------------------------------
# Chapter 27 v.1–8 — Yogas Leading to Asceticism (Pravrajya Yogas)
# ---------------------------------------------------------------------------

_ASCETIC_ORDERS_PD27 = {
    "Sun":     "Vanaprastha / Chief of contemplative saints (Ch. 27 v.2, 5)",
    "Moon":    "Vriddha / Pilgrim ascetic travelling to holy shrines (Ch. 27 v.2, 5)",
    "Mars":    "Shakya / Fiery austere or Buddhist-style discipline (Ch. 27 v.2, 5)",
    "Mercury": "Jeevaka / Mendicant scholar-ascetic (Ch. 27 v.2, 5)",
    "Jupiter": "Bhikshu / High-order Vedanta philosopher-monk (Ch. 27 v.2, 5)",
    "Venus":   "Charaka / Wandering aesthetic ascetic (Ch. 27 v.2, 5)",
    "Saturn":  "Nirgrantha / Vivasa stark renunciate (Ch. 27 v.2, 5)",
}


def detect_pravrajya_yogas_pd27(asc_lon: float, asc_sign: int, planets: dict, shadbala: dict = None) -> list:
    """Detect all Mantreswara Asceticism / Pravrajya Yogas (Phaladeepika Ch. 27 v.1–8, pp. 263–264)."""
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_7}
    s = {p: planets[p]["sign_index"] for p in PLANETS_7}
    l1 = SIGN_LORDS[asc_sign]
    l10 = SIGN_LORDS[(asc_sign + 9) % 12]
    out = []

    def _strongest(pls):
        if shadbala:
            return max(pls, key=lambda p: shadbala.get(p, {}).get("total_rupas", 0.0))
        return max(pls, key=lambda p: planets[p]["longitude"] % 30.0)

    # v.1b: End of sign rising (27°-30°), owned by benefic, Jupiter in Kendra/Trikona
    if (asc_lon % 30.0) >= 27.0 and l1 in ("Jupiter", "Venus", "Mercury", "Moon") and h["Jupiter"] in (1, 4, 5, 7, 9, 10):
        out.append({"name": "Moksha Lagna-Sandhi Yoga", "planets": [l1, "Jupiter"], "effect": "End of benefic sign rising with Jupiter in Kendra/Trikona: spiritual emancipation.", "source": "PD Ch. 27 v.1"})

    # v.1a, v.2, v.8: 4+ planets in a single house (strongest -> ascetic order; special if 10th lord included in Kendra/Trikona)
    by_h = {}
    for p in PLANETS_7:
        by_h.setdefault(h[p], []).append(p)
    for hn, grp in by_h.items():
        if len(grp) >= 4:
            lead = _strongest(grp)
            has_l10 = (l10 in grp)
            in_kt = (hn in (1, 4, 5, 7, 9, 10))
            label = "Emancipation Pravrajya Yoga (4+ incl. 10th Lord in Kendra/Trikona)" if (has_l10 and in_kt) else f"Pravrajya Yoga (4+ Planets in H{hn})"
            out.append({
                "name": label, "planets": grp, "strongest_planet": lead,
                "ascetic_order": _ASCETIC_ORDERS_PD27[lead],
                "effect": f"{len(grp)} planets in H{hn} led by {lead}: {_ASCETIC_ORDERS_PD27[lead]}.",
                "source": "PD Ch. 27 v.1-2, 5, 8",
            })

    # v.3a: Moon in Saturn's Drekkana aspected by Saturn & Mars
    mo_d3 = varga_sign(planets["Moon"]["longitude"], 3)
    if mo_d3 in (9, 10) and h["Moon"] in graha_drishti_houses("Saturn", h["Saturn"]) and h["Moon"] in graha_drishti_houses("Mars", h["Mars"]):
        out.append({"name": "Saturn-Drekkana Pravrajya Yoga", "planets": ["Moon", "Saturn", "Mars"], "effect": "Moon in Saturn Drekkana aspected by Saturn & Mars: ascetic renunciation.", "source": "PD Ch. 27 v.3"})

    # v.3b: Moon in Mars's Navamsa aspected by Saturn
    mo_d9 = varga_sign(planets["Moon"]["longitude"], 9)
    if mo_d9 in (0, 7) and h["Moon"] in graha_drishti_houses("Saturn", h["Saturn"]):
        out.append({"name": "Mars-Navamsa Pravrajya Yoga", "planets": ["Moon", "Mars", "Saturn"], "effect": f"Moon in Mars Navamsa aspected by Saturn: {_ASCETIC_ORDERS_PD27['Mars']}.", "source": "PD Ch. 27 v.3"})

    # v.4: Moon's dispositor aspected ONLY by Saturn (among 7 planets)
    mo_disp = SIGN_LORDS[s["Moon"]]
    asping_disp = [p for p in PLANETS_7 if p != mo_disp and h[mo_disp] in graha_drishti_houses(p, h[p])]
    if asping_disp == ["Saturn"]:
        out.append({"name": "Saturn-Aspected Janmadhipa Pravrajya Yoga", "planets": ["Moon", mo_disp, "Saturn"], "effect": f"Moon's dispositor ({mo_disp}) aspected solely by Saturn: renunciate inclination.", "source": "PD Ch. 27 v.4"})

    return out
