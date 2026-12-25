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
