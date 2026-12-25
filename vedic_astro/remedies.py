"""
144 Bhava-Lord-in-House Classical Effects (BPHS Vol. 1 Ch. 24), Classical Remedial Measures
(Upaya — PVR Ch. 34 / BPHS Vol. 2), Daily Muhurta (Rahu Kalam, Yamagandam, Gulika Kalam,
Abhijit Muhurta, Choghadiya — PVR Ch. 36), and Birth-Time Rectification Sensitivity (PVR Ch. 32).
"""

import datetime
from .constants import SIGNS, SIGN_LORDS, HOUSE_INFO, PLANETS_7, PLANETS_9, PLANET_INFO, WEEKDAY_NAMES
from .ephemeris import datetime_to_jd, compute_ascendant_and_mc, compute_all_planets, compute_sunrise_sunset, norm360, sign_dms_str
from .vargas import varga_sign
from .swisseph_bridge import resolve_ephemeris
from .bphs_vol2_misc import BPHS_CH84_GRAHA_SHANTI

# Classical deity, mantra, gemstone, metal, color, & charity per planet (PVR Ch. 34 / BPHS Vol. 2)
PLANET_UPAYA = {
    "Sun":     {"deity": "Lord Surya / Lord Rama",       "mantra": "Om Hram Hreem Hraum Sah Suryaya Namah",       "gem": "Ruby (Manik)",           "metal": "Gold / Copper", "color": "Saffron / Red",  "dana": "Wheat, jaggery, copper on Sundays"},
    "Moon":    {"deity": "Devi Parvati / Lord Shiva",    "mantra": "Om Shram Shreem Shraum Sah Chandraya Namah",  "gem": "Natural Pearl (Moti)",   "metal": "Silver",        "color": "White / Cream",  "dana": "Rice, milk, white cloth on Mondays"},
    "Mars":    {"deity": "Lord Hanuman / Kartikeya",     "mantra": "Om Kram Kreem Kraum Sah Bhaumaya Namah",      "gem": "Red Coral (Moonga)",     "metal": "Copper / Gold", "color": "Coral Red",      "dana": "Red lentils (masoor), jaggery on Tuesdays"},
    "Mercury": {"deity": "Lord Vishnu / Narayana",       "mantra": "Om Bram Breem Braum Sah Budhaya Namah",       "gem": "Emerald (Panna)",        "metal": "Gold / Bronze", "color": "Emerald Green",  "dana": "Green moong, books, stationery on Wednesdays"},
    "Jupiter": {"deity": "Lord Dakshinamurthy / Vishnu", "mantra": "Om Gram Greem Graum Sah Gurave Namah",        "gem": "Yellow Sapphire (Pukhraj)","metal": "Gold",        "color": "Yellow / Gold",  "dana": "Turmeric, chana dal, support teachers on Thursdays"},
    "Venus":   {"deity": "Goddess Lakshmi / Durga",      "mantra": "Om Dram Dreem Draum Sah Shukraya Namah",      "gem": "Diamond / White Sapphire","metal": "Silver / White Gold", "color": "White / Pastel", "dana": "White sweets, rice, curd on Fridays"},
    "Saturn":  {"deity": "Lord Shiva / Hanuman / Shani", "mantra": "Om Pram Preem Praum Sah Shanaischaraya Namah","gem": "Blue Sapphire (Neelam)*","metal": "Iron / Steel",  "color": "Navy / Black",   "dana": "Black sesame, mustard oil, feeding the needy on Saturdays"},
    "Rahu":    {"deity": "Goddess Durga / Bhairava",     "mantra": "Om Bhram Bhreem Bhraum Sah Rahave Namah",     "gem": "Hessonite (Gomed)*",     "metal": "Panchdhatu",    "color": "Smoky Blue",     "dana": "Blankets, black gram, feeding birds on Saturdays"},
    "Ketu":    {"deity": "Lord Ganesha",                 "mantra": "Om Stram Streem Straum Sah Ketave Namah",     "gem": "Cat's Eye (Lehsunia)*",  "metal": "Silver",        "color": "Saffron / Grey", "dana": "Sesame, warm blankets, feeding dogs on Tuesdays"},
}

for _p_k, _ch84_v in BPHS_CH84_GRAHA_SHANTI.items():
    if _p_k in PLANET_UPAYA:
        PLANET_UPAYA[_p_k]["bphs_ch84"] = _ch84_v

# Concise classical BPHS Ch. 24 themes for each House Lord (1..12) placed in target House (1..12)
_LORD_ARENA = {
    1: "self, vitality & life direction",
    2: "wealth, family & speech",
    3: "courage, skills & siblings",
    4: "home, mother & emotional peace",
    5: "intelligence, creativity & progeny",
    6: "service, competition & health routines",
    7: "marriage, partnerships & public dealings",
    8: "transformation, research & longevity",
    9: "fortune, dharma, father & higher learning",
    10: "career, authority & public reputation",
    11: "income gains, networks & aspirations",
    12: "foreign lands, spirituality & expenditure",
}

_TARGET_FLAVOR = {
    1: "direct personal expression, physical vitality, and visible identity",
    2: "financial accumulation, family traditions, and spoken authority",
    3: "self-effort, communication mastery, short travels, and bold initiative",
    4: "domestic stability, real estate, education, and inner contentment",
    5: "creative intelligence, speculative gains, children, and past-life merit",
    6: "disciplined service, overcoming rivals, and active problem-solving (requires health care)",
    7: "marriage, business alliances, client relationships, and trade",
    8: "deep research, sudden shifts, shared resources, and inner transformation",
    9: "luck, mentors, higher philosophy, long journeys, and dharmic rise",
    10: "career prominence, leadership responsibility, and professional recognition",
    11: "expanding income streams, influential networks, and fulfillment of ambitions",
    12: "foreign connections, charitable giving, retreat, and spiritual liberation",
}


def compute_bhava_lord_effects(asc_sign: int, planets: dict, shadbala: dict) -> list:
    """
    Generate structured BPHS Vol. 1 Ch. 24 Bhava-Lord-in-House readings covering all 12
    house lords (complete 144-combination matrix via house-pair synthesis + dignity/strength modifier).
    """
    out = []
    for h in range(1, 13):
        h_sign = (asc_sign + h - 1) % 12
        lord = SIGN_LORDS[h_sign]
        target_h = planets[lord]["house"]
        target_s = planets[lord]["sign"]
        dig = planets[lord]["dignity"]
        sb_r = shadbala[lord]["strength_ratio"] if lord in shadbala else 1.0

        # Evaluate classical house-pair relationship
        if target_h == h:
            quality = "Swakshetra (Reinforced)"
            note = f"Placed in its own House {h}, strongly stabilizing {_LORD_ARENA[h]}."
        elif target_h in (1, 4, 5, 7, 9, 10, 11):
            quality = "Supportive"
            note = f"Links {_LORD_ARENA[h]} directly with {_TARGET_FLAVOR[target_h]}."
        elif h in (6, 8, 12) and target_h in (6, 8, 12):
            quality = "Vipareeta (Turnaround)"
            note = f"Dusthana lord in Dusthana (H{h} -> H{target_h}) builds resilience and breakthroughs after obstacles."
        else:
            quality = "Challenging / Growth"
            note = f"Channels {_LORD_ARENA[h]} through {_TARGET_FLAVOR[target_h]}, calling for steady patience."

        if "Exalted" in dig or "Own" in dig or "Moolatrikona" in dig or sb_r >= 1.1:
            mod = f"Strong {lord} ({dig}, {sb_r:.2f}x Shadbala) amplifies positive delivery."
        elif "Debilitated" in dig or "Enemy" in dig or sb_r < 1.0:
            mod = f"Sensitive {lord} ({dig}, {sb_r:.2f}x Shadbala) rewards deliberate skill-building and remedies."
        else:
            mod = f"Balanced {lord} ({dig}, {sb_r:.2f}x Shadbala) yields steady results."

        # BPHS Vol. 1 Ch. 24 v.145-148: strength yield tier (Full/Half/Quarter) & dual-lordship resolution
        owned_houses = [hn for hn in range(1, 13) if SIGN_LORDS[(asc_sign + hn - 1) % 12] == lord]
        yield_tier = (
            "Full (100%)" if (sb_r >= 1.15 or "Exalted" in dig or "Own" in dig)
            else ("Half (50%)" if sb_r >= 0.85 else "Quarter (25%)")
        )
        dual_note = (
            f"Dual-lordship ({', '.join(f'H{x}' for x in owned_houses)}): synthesize both lordships; contrary results cancel and defer to Karaka/dispositor, while distinct spheres both manifest (BPHS Ch. 24 v.145-146)."
            if len(owned_houses) > 1 else
            "Single-sign luminary lordship: house-lord result applies directly subject to overall chart strength (BPHS Ch. 24 v.145)."
        )
        out.append({
            "source_house": h,
            "source_sign": SIGNS[h_sign],
            "lord": lord,
            "placed_house": target_h,
            "placed_sign": target_s,
            "dignity": dig,
            "quality": quality,
            "bphs_yield_tier": yield_tier,
            "dual_lordship_note": dual_note,
            "reading": f"House {h} lord ({lord}) in House {target_h} ({target_s}): {note} {mod}",
        })
    return out


def compute_remedies(asc_sign: int, planets: dict, shadbala: dict, functional_nature: dict, karakamsa: dict) -> dict:
    """
    Generate classical Upaya / Remedial recommendations (PVR Ch. 34):
      - Life / Fortune / Luck gemstones STRICTLY restricted to functional benefics / trikona lords (1, 5, 9)
        so functional malefics are never inadvertently strengthened by gemstones!
      - Charity (Dana) & Mantra recommended for weak or functionally challenging planets.
      - Ishta Devata from 12th from Karakamsa (BPHS Ch. 33 / PVR Ch. 34).
    """
    l1 = SIGN_LORDS[asc_sign]
    l5 = SIGN_LORDS[(asc_sign + 4) % 12]
    l9 = SIGN_LORDS[(asc_sign + 8) % 12]

    trikona_gems = []
    seen = set()
    for role, pl in [("Life Stone (1st Lord)", l1), ("Lucky / Intellect Stone (5th Lord)", l5), ("Fortune Stone (9th Lord)", l9)]:
        if pl not in seen:
            seen.add(pl)
            up = PLANET_UPAYA[pl]
            trikona_gems.append({
                "role": role, "planet": pl, "gem": up["gem"],
                "metal": up["metal"], "color": up["color"], "mantra": up["mantra"],
            })

    # Pacification (Shanti / Dana) for weakest Shadbala planet or debilitated/combust planets
    pacify = []
    for p in PLANETS_7:
        sb = shadbala[p]
        dig = planets[p]["dignity"]
        comb = planets[p]["combustion"]["combust"]
        if (not sb["is_strong"]) or ("Debilitated" in dig) or comb:
            reasons = []
            if not sb["is_strong"]: reasons.append(f"Shadbala below min ({sb['strength_ratio']:.2f}x)")
            if "Debilitated" in dig: reasons.append("Debilitated in Rasi")
            if comb: reasons.append("Combust near Sun")
            up = PLANET_UPAYA[p]
            pacify.append({
                "planet": p,
                "reasons": reasons,
                "deity": up["deity"],
                "mantra": up["mantra"],
                "dana": up["dana"],
                "note": "Prefer mantra & charity (Dana) rather than gemstones for functional malefics." if p in functional_nature["malefics"] else "Mantra, charity, or gentle strengthening supports this planet.",
            })

    return {
        "ishta_devata": karakamsa.get("ishta_devata", {}),
        "trikona_gemstones": trikona_gems,
        "pacification_remedies": pacify,
        "disclaimer": "Classical Jyotish remedies (*Upaya*) are traditional spiritual practices from BPHS & PVR Ch. 34 for educational reference. Always consult a qualified practitioner before wearing gemstones (especially Saturn/Rahu/Ketu).",
    }


# Weekday 1/8th segment numbers (1..8) for Rahu Kalam, Yamagandam, Gulika Kalam (Mon=0..Sun=6)
_RAHU_SEG = [2, 7, 5, 6, 4, 3, 8]
_YAMA_SEG = [4, 3, 2, 1, 7, 6, 5]
_GULI_SEG = [6, 5, 4, 3, 2, 1, 7]

# Choghadiya daytime sequence (8 segments from sunrise to sunset) by weekday (Mon=0..Sun=6)
_CHOGH_DAY = {
    6: ["Udveg", "Char", "Labh", "Amrit", "Kaal", "Shubh", "Rog", "Udveg"],  # Sun
    0: ["Amrit", "Kaal", "Shubh", "Rog", "Udveg", "Char", "Labh", "Amrit"],  # Mon
    1: ["Rog", "Udveg", "Char", "Labh", "Amrit", "Kaal", "Shubh", "Rog"],    # Tue
    2: ["Labh", "Amrit", "Kaal", "Shubh", "Rog", "Udveg", "Char", "Labh"],   # Wed
    3: ["Shubh", "Rog", "Udveg", "Char", "Labh", "Amrit", "Kaal", "Shubh"],  # Thu
    4: ["Char", "Labh", "Amrit", "Kaal", "Shubh", "Rog", "Udveg", "Char"],   # Fri
    5: ["Kaal", "Shubh", "Rog", "Udveg", "Char", "Labh", "Amrit", "Kaal"],   # Sat
}
_CHOGH_QUALITY = {
    "Amrit": "Best (Nectar)", "Shubh": "Auspicious", "Labh": "Gainful",
    "Char": "Good for Travel/Motion", "Udveg": "Avoid (Anxiety)", "Rog": "Avoid (Health/Stress)", "Kaal": "Avoid (Obstacles)",
}


def compute_muhurta_windows(
    target_date: datetime.date, latitude: float, longitude: float, tz_offset: float,
) -> dict:
    """Compute Daily Muhurta windows: Rahu Kalam, Yamagandam, Gulika Kalam, Abhijit Muhurta, & Daytime Choghadiya."""
    sr, ss = compute_sunrise_sunset(target_date.year, target_date.month, target_date.day, latitude, longitude, tz_offset)
    day_sec = max(60.0, (ss - sr).total_seconds())
    seg8 = day_sec / 8.0
    wd = target_date.weekday()  # 0=Mon..6=Sun

    def _seg_str(idx_1based: int) -> str:
        s = sr + datetime.timedelta(seconds=(idx_1based - 1) * seg8)
        e = sr + datetime.timedelta(seconds=idx_1based * seg8)
        return f"{s.strftime('%H:%M')} - {e.strftime('%H:%M')}"

    # Abhijit Muhurta = 8th of 15 equal Muhurtas of daytime (centered on local solar noon)
    muh15 = day_sec / 15.0
    abh_s = sr + datetime.timedelta(seconds=7 * muh15)
    abh_e = sr + datetime.timedelta(seconds=8 * muh15)

    choghadiya = []
    for i, name in enumerate(_CHOGH_DAY[wd]):
        s = sr + datetime.timedelta(seconds=i * seg8)
        e = sr + datetime.timedelta(seconds=(i + 1) * seg8)
        choghadiya.append({
            "name": name,
            "quality": _CHOGH_QUALITY[name],
            "favorable": name in ("Amrit", "Shubh", "Labh", "Char"),
            "window": f"{s.strftime('%H:%M')} - {e.strftime('%H:%M')}",
        })

    return {
        "date": target_date.strftime("%Y-%m-%d"),
        "weekday": WEEKDAY_NAMES[wd],
        "sunrise": sr.strftime("%H:%M:%S"),
        "sunset": ss.strftime("%H:%M:%S"),
        "rahu_kalam": _seg_str(_RAHU_SEG[wd]),
        "yamagandam": _seg_str(_YAMA_SEG[wd]),
        "gulika_kalam": _seg_str(_GULI_SEG[wd]),
        "abhijit_muhurta": f"{abh_s.strftime('%H:%M')} - {abh_e.strftime('%H:%M')}" + (" (traditionally avoided on Wednesdays)" if wd == 2 else ""),
        "choghadiya": choghadiya,
    }


def compute_birthtime_sensitivity(
    birth_dt: datetime.datetime, tz_offset: float, latitude: float, longitude: float,
    ayanamsa_mode: str = "lahiri", offsets_min: tuple = (-10, -5, -2, 0, 2, 5, 10),
    ephemeris_backend: str = "builtin",
) -> list:
    """
    Birth-Time Rectification Sensitivity Table (PVR Ch. 32):
    Shows how ±2, ±5, ±10 minute shifts alter Ascendant, D-9, D-10, D-24, and D-60 Lagnas.
    """
    rows = []
    base_d = None
    for off in offsets_min:
        dt_t = birth_dt + datetime.timedelta(minutes=off)
        jd = datetime_to_jd(dt_t, tz_offset)
        if ephemeris_backend == "swisseph_wasm":
            asc = resolve_ephemeris(jd, latitude, longitude, ayanamsa_mode=ayanamsa_mode, include_asc=True, backend="auto")["ascendant"]
        else:
            asc = compute_ascendant_and_mc(jd, latitude, longitude, ayanamsa_mode)
        lon = asc["longitude"]
        row = {
            "offset_min": off,
            "time": dt_t.strftime("%H:%M:%S"),
            "lagna": sign_dms_str(lon),
            "d1": SIGNS[int(lon // 30)],
            "d9": SIGNS[varga_sign(lon, 9)],
            "d10": SIGNS[varga_sign(lon, 10)],
            "d24": SIGNS[varga_sign(lon, 24)],
            "d60": SIGNS[varga_sign(lon, 60)],
        }
        if off == 0:
            base_d = row
        rows.append(row)
    for r in rows:
        changed = [k.upper() for k in ("d1", "d9", "d10", "d24", "d60") if base_d and r[k] != base_d[k]]
        r["changed_vargas"] = changed
    return rows
