"""
Classical Vedic Yoga & Dosha Detection Engine.
Implements 35+ Yogas from BPHS (Ch. 35-42), Phaladeepika (Ch. 6-7),
Brihat Jataka (Ch. 12-13), P.V.R. Narasimha Rao (Ch. 11), and B.V. Raman (Vol. 2 Kuja Dosha).
"""

from .constants import (
    SIGNS, SIGN_LORDS, PLANETS_7, PLANETS_9,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_OWN_SIGNS,
)
from .strengths import graha_drishti_houses, planet_dignity, check_combustion


def _houses_map(asc_sign: int, planets: dict) -> dict:
    return {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}


def _are_associated(p1: str, p2: str, asc_sign: int, planets: dict) -> str:
    """Return association type ('Conjunction', 'Mutual Aspect', 'Exchange', or '') between p1 and p2."""
    if p1 == p2:
        return ""
    s1, s2 = planets[p1]["sign_index"], planets[p2]["sign_index"]
    if s1 == s2:
        return "Conjunction"
    if s1 in PLANET_OWN_SIGNS.get(p2, []) and s2 in PLANET_OWN_SIGNS.get(p1, []):
        return "Exchange (Parivartana)"
    h1 = ((s1 - asc_sign) % 12) + 1
    h2 = ((s2 - asc_sign) % 12) + 1
    if h2 in graha_drishti_houses(p1, h1) and h1 in graha_drishti_houses(p2, h2):
        return "Mutual Aspect"
    return ""


def detect_all_yogas(asc_sign: int, planets: dict, vargas: dict = None, gender: str = 'M', is_day_birth: bool = None) -> list:
    """Detect classical Yogas present in the Rasi chart."""
    yogas = []
    h = _houses_map(asc_sign, planets)
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    house_lords = {i: SIGN_LORDS[(asc_sign + i - 1) % 12] for i in range(1, 13)}
    moon_s = s["Moon"]
    sun_s = s["Sun"]

    def add(name, category, planets_involved, desc, nature="Benefic"):
        yogas.append({
            "name": name,
            "category": category,
            "planets": planets_involved,
            "nature": nature,
            "description": desc,
        })

    # 1. PANCHA MAHAPURUSHA YOGAS (Phaladeepika Ch. 6 / BPHS Ch. 75)
    mahapurusha = [
        ("Ruchaka Yoga",  "Mars",    "Courageous, commanding leader, victorious, strong physique"),
        ("Bhadra Yoga",   "Mercury", "Sharp intellect, eloquent speaker, learned, prosperous in commerce"),
        ("Hamsa Yoga",    "Jupiter", "Righteous, wise, respected by leaders, spiritual and fortunate"),
        ("Malavya Yoga",  "Venus",   "Artistic, charismatic, wealthy, comforts, vehicles, happy relationships"),
        ("Sasa Yoga",     "Saturn",  "Authoritative, disciplined, rises to command over people and institutions"),
    ]
    for yname, p, desc in mahapurusha:
        if h[p] in (1, 4, 7, 10) and (s[p] in PLANET_OWN_SIGNS[p] or PLANET_EXALTATION[p][0] == s[p]):
            comb_info = check_combustion(p, planets)
            if comb_info.get("combust"):
                add(
                    yname, "Pancha Mahapurusha", [p],
                    f"{p} in Kendra (House {h[p]}) in own/exalted sign ({SIGNS[s[p]]}). {desc} "
                    f"[Combustion Caveat (Phaladeepika Ch. 6 & B.V. Raman): {p} is combust within {comb_info.get('distance_from_sun', 0.0):.1f}° of the Sun — full outer Mahapurusha delivery is weakened/internalized.]",
                    nature="Neutral",
                )
            else:
                add(yname, "Pancha Mahapurusha", [p], f"{p} in Kendra (House {h[p]}) in own/exalted sign ({SIGNS[s[p]]}). {desc}.")

    # 2. GAJAKESARI YOGA (Phaladeepika Ch. 6 v.4)
    jup_from_moon = ((s["Jupiter"] - moon_s) % 12) + 1
    if jup_from_moon in (1, 4, 7, 10):
        add("Gajakesari Yoga", "Lunar Yoga", ["Jupiter", "Moon"],
            f"Jupiter is in Kendra (House {jup_from_moon}) from Moon. Bestows lasting fame, intelligence, virtue, and wealth.")

    # 3. LUNAR YOGAS: Sunapha, Anapha, Durudhara, Kemadruma (BPHS Ch. 37 / Brihat Jataka Ch. 13)
    non_lum_5 = ["Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    in_2nd_moon = [p for p in non_lum_5 if ((s[p] - moon_s) % 12) == 1]
    in_12th_moon = [p for p in non_lum_5 if ((s[p] - moon_s) % 12) == 11]
    if in_2nd_moon and in_12th_moon:
        add("Durudhara Yoga", "Lunar Yoga", ["Moon"] + in_2nd_moon + in_12th_moon,
            f"Planets flanking Moon on both sides (2nd: {', '.join(in_2nd_moon)}; 12th: {', '.join(in_12th_moon)}). Wealth, comforts, charitable nature.")
    elif in_2nd_moon:
        add("Sunapha Yoga", "Lunar Yoga", ["Moon"] + in_2nd_moon,
            f"{', '.join(in_2nd_moon)} in 2nd from Moon. Self-earned wealth, intelligence, good reputation.")
    elif in_12th_moon:
        add("Anapha Yoga", "Lunar Yoga", ["Moon"] + in_12th_moon,
            f"{', '.join(in_12th_moon)} in 12th from Moon. Well-formed body, dignified character, fame, and serenity.")
    else:
        # Check Kemadruma cancellation (BPHS Ch. 37 / Phaladeepika Ch. 6):
        # Cancelled if any non-luminary planet (Ma, Me, Ju, Ve, Sa) is conjoined with Moon,
        # in Kendra (1, 4, 7, 10) from Lagna OR from Moon, or Jupiter aspects Moon.
        in_kendra_lagna = [p for p in non_lum_5 if h[p] in (1, 4, 7, 10)]
        in_kendra_moon = [p for p in non_lum_5 if ((s[p] - moon_s) % 12) + 1 in (1, 4, 7, 10)]
        jup_aspects_moon = h["Moon"] in graha_drishti_houses("Jupiter", h["Jupiter"])
        if not in_kendra_lagna and not in_kendra_moon and not jup_aspects_moon:
            add("Kemadruma Yoga", "Lunar Yoga", ["Moon"],
                "No planets (other than Sun/Nodes) in 2nd/12th from Moon, conjoined with Moon, or in Kendras from Lagna/Moon. Indicates periods of solitude or self-reliant struggle.", nature="Challenging")

    # 4. ADHI YOGA (Natural benefics in 6, 7, 8 from Moon or Lagna - Phaladeepika Ch. 6 v.27)
    nat_bens = ["Mercury", "Jupiter", "Venus"]
    adhi_moon = [p for p in nat_bens if ((s[p] - moon_s) % 12) + 1 in (6, 7, 8)]
    if len(adhi_moon) == 3:
        add("Chandra Adhi Yoga", "Lunar Yoga", adhi_moon,
            "All three natural benefics (Mercury, Jupiter, Venus) occupy 6th, 7th, 8th from Moon. Leadership, luxury, victory over rivals.")
    adhi_lagna = [p for p in nat_bens if h[p] in (6, 7, 8)]
    if len(adhi_lagna) == 3:
        add("Lagna Adhi Yoga", "Raja Yoga", adhi_lagna,
            "All three natural benefics (Mercury, Jupiter, Venus) occupy 6th, 7th, 8th from Lagna (Phaladeepika Ch. 6 v.27). Command, prosperity, and longevity.")

    # 5. CHANDRA-MANGALA YOGA
    if s["Moon"] == s["Mars"] or ((s["Mars"] - moon_s) % 12) == 6:
        add("Chandra-Mangala Yoga", "Wealth Yoga", ["Moon", "Mars"],
            "Moon and Mars conjoined or in mutual opposition. Enterprise, financial drive, earnings through bold effort.")

    # 6. SOLAR YOGAS: Vesi, Vosi, Ubhayachara & Budha-Aditya (BPHS Ch. 38)
    in_2nd_sun = [p for p in non_lum_5 if ((s[p] - sun_s) % 12) == 1]
    in_12th_sun = [p for p in non_lum_5 if ((s[p] - sun_s) % 12) == 11]
    if in_2nd_sun and in_12th_sun:
        add("Ubhayachara Yoga", "Solar Yoga", ["Sun"] + in_2nd_sun + in_12th_sun,
            "Planets on both sides of the Sun. Balanced personality, prominence, royal favour, and eloquence.")
    elif in_2nd_sun:
        add("Vesi Yoga", "Solar Yoga", ["Sun"] + in_2nd_sun,
            f"{', '.join(in_2nd_sun)} in 2nd from Sun. Truthful, steady, well-spoken, and fortunate.")
    elif in_12th_sun:
        add("Vosi Yoga", "Solar Yoga", ["Sun"] + in_12th_sun,
            f"{', '.join(in_12th_sun)} in 12th from Sun. Skilful, charitable, sharp memory, and scholarly.")

    if s["Sun"] == s["Mercury"]:
        add("Budha-Aditya Yoga", "Solar Yoga", ["Sun", "Mercury"],
            f"Sun and Mercury conjoined in House {h['Sun']} ({SIGNS[sun_s]}). Intelligence, analytical skill, and good reputation.")

    # 7. RAJA YOGAS (Kendra-Trikona Lord Associations - BPHS Ch. 41)
    kendra_lords = {house_lords[k] for k in (1, 4, 7, 10)}
    trikona_lords = {house_lords[t] for t in (1, 5, 9)}

    # Yogakaraka planet (owns both Kendra & Trikona, other than Lagna alone)
    for p in PLANETS_7:
        owns_k = any(house_lords[k] == p for k in (4, 7, 10))
        owns_t = any(house_lords[t] == p for t in (5, 9))
        if owns_k and owns_t:
            add("Yogakaraka Planet", "Raja Yoga", [p],
                f"{p} owns both a Kendra and a Trikona house (placed in House {h[p]}, {SIGNS[s[p]]}). Prime giver of rise and success.")

    # Dharma-Karmadhipati Yoga (9th & 10th lords associated)
    l9, l10 = house_lords[9], house_lords[10]
    assoc_9_10 = _are_associated(l9, l10, asc_sign, planets)
    if assoc_9_10:
        add("Dharma-Karmadhipati Raja Yoga", "Raja Yoga", [l9, l10],
            f"9th lord ({l9}) and 10th lord ({l10}) connected by {assoc_9_10}. High status, career eminence, and righteous success.")

    # General Kendra-Trikona Raja Yogas
    seen_ry = {(l9, l10), (l10, l9)}
    for kl in sorted(kendra_lords):
        for tl in sorted(trikona_lords):
            if kl == tl or (kl, tl) in seen_ry:
                continue
            assoc = _are_associated(kl, tl, asc_sign, planets)
            if assoc:
                seen_ry.add((kl, tl))
                seen_ry.add((tl, kl))
                add("Kendra-Trikona Raja Yoga", "Raja Yoga", [kl, tl],
                    f"Kendra lord {kl} and Trikona lord {tl} form a Raja Yoga via {assoc}.")

    # 8. DHANA YOGAS (Association among Lords of 1, 2, 5, 9, 11)
    wealth_lords = [(1, house_lords[1]), (2, house_lords[2]), (5, house_lords[5]), (9, house_lords[9]), (11, house_lords[11])]
    seen_dy = set()
    for i in range(len(wealth_lords)):
        for j in range(i + 1, len(wealth_lords)):
            h1_n, p1 = wealth_lords[i]
            h2_n, p2 = wealth_lords[j]
            if p1 == p2 or (p1, p2) in seen_dy:
                continue
            if {h1_n, h2_n}.intersection({2, 11}):  # Involve 2nd or 11th house of wealth
                assoc = _are_associated(p1, p2, asc_sign, planets)
                if assoc:
                    seen_dy.add((p1, p2))
                    seen_dy.add((p2, p1))
                    add(f"Dhana Yoga (H{h1_n}-H{h2_n})", "Wealth Yoga", [p1, p2],
                        f"House {h1_n} lord ({p1}) and House {h2_n} lord ({p2}) linked by {assoc}. Strong financial accumulation potential.")

    # 9. VIPAREETA RAJA YOGAS (Harsha, Sarala, Vimala - Phaladeepika Ch. 6, B.V. Raman & PVR Ch. 11)
    l6, l8, l12 = house_lords[6], house_lords[8], house_lords[12]
    l1_p = house_lords[1]
    l1_weak = (h[l1_p] in (6, 8, 12)) or (PLANET_DEBILITATION[l1_p][0] == s[l1_p])
    kt_lords_set = {house_lords[hn] for hn in (1, 4, 5, 7, 9, 10)}

    def _vry_caveat(dusth_lord: str) -> str:
        conj_kt = sorted(
            p for p in kt_lords_set
            if p != dusth_lord and s[p] == s[dusth_lord]
        )
        notes = []
        if conj_kt:
            notes.append(f"conjoined Kendra/Trikona lord(s) {', '.join(conj_kt)}")
        if l1_weak:
            notes.append(f"Lagna lord {l1_p} is weak/in Dusthana (H{h[l1_p]})")
        if notes:
            return f" [Vipareeta Caveat (B.V. Raman & PVR Ch. 11): {'; '.join(notes)} — rise comes through turbulence/mixed effort rather than effortless Vipareeta.]"
        return " [Clean Vipareeta: free of Kendra/Trikona conjunction with supportive Lagna lord.]"

    if h[l6] in (6, 8, 12):
        add("Harsha Vipareeta Raja Yoga", "Vipareeta Raja Yoga", [l6],
            f"6th lord {l6} placed in Dusthana (House {h[l6]}). Triumph over enemies, resilience, and gains through adversity." + _vry_caveat(l6))
    if h[l8] in (6, 8, 12):
        add("Sarala Vipareeta Raja Yoga", "Vipareeta Raja Yoga", [l8],
            f"8th lord {l8} placed in Dusthana (House {h[l8]}). Fearlessness, longevity, learning, and unexpected breakthroughs." + _vry_caveat(l8))
    if h[l12] in (6, 8, 12):
        add("Vimala Vipareeta Raja Yoga", "Vipareeta Raja Yoga", [l12],
            f"12th lord {l12} placed in Dusthana (House {h[l12]}). Independence, frugal wisdom, and noble character." + _vry_caveat(l12))

    # 10. NEECHABHANGA RAJA YOGA (Cancellation of Debilitation - Phaladeepika Ch. 7 v.26-29)
    for p in PLANETS_7:
        deb_s, _ = PLANET_DEBILITATION[p]
        if s[p] == deb_s:
            dispositor = SIGN_LORDS[deb_s]
            exalt_lord = SIGN_LORDS[PLANET_EXALTATION[p][0]]
            # Planet that gets exalted in p's debilitation sign
            exalted_in_deb = [q for q in PLANETS_7 if PLANET_EXALTATION[q][0] == deb_s]
            reasons = []
            if h[dispositor] in (1, 4, 7, 10) or ((s[dispositor] - moon_s) % 12) + 1 in (1, 4, 7, 10):
                reasons.append(f"debilitated sign lord {dispositor} is in a Kendra from Lagna/Moon")
            for q in exalted_in_deb:
                if h[q] in (1, 4, 7, 10) or ((s[q] - moon_s) % 12) + 1 in (1, 4, 7, 10):
                    reasons.append(f"{q} (exalted in {SIGNS[deb_s]}) is in a Kendra from Lagna/Moon")
            if exalt_lord != dispositor and (h[exalt_lord] in (1, 4, 7, 10) or ((s[exalt_lord] - moon_s) % 12) + 1 in (1, 4, 7, 10)):
                reasons.append(f"exaltation sign lord {exalt_lord} is in a Kendra from Lagna/Moon")
            if s[p] == s[dispositor]:
                reasons.append(f"debilitated {p} is conjoined with its sign lord {dispositor}")
            elif h[p] in graha_drishti_houses(dispositor, h[dispositor]):
                reasons.append(f"debilitated {p} is aspected by its sign lord {dispositor}")
            if exalt_lord != dispositor and (((s[exalt_lord] - s[dispositor]) % 12) + 1 in (1, 4, 7, 10)):
                reasons.append(f"depression lord {dispositor} and exaltation lord {exalt_lord} are in mutual Kendras (Phaladeepika Ch. 7 v.27)")
            if vargas and PLANET_EXALTATION[p][0] == vargas["D-9"]["planets"][p]:
                reasons.append(f"{p} is exalted in Navamsa (D-9)")
            if reasons:
                disp_dig = planet_dignity(dispositor, planets)
                disp_strong = any(k in disp_dig for k in ("Exalted", "Own", "Moolatrikona", "Great Friend"))
                is_full_nbry = (len(reasons) >= 2) or (disp_strong and h[dispositor] in (1, 4, 5, 7, 9, 10, 11))
                nb_title = "Neechabhanga Raja Yoga" if is_full_nbry else "Partial Neechabhanga (Cancellation)"
                nb_cat = "Raja Yoga" if is_full_nbry else "Mixed Yoga"
                nb_nat = "Benefic" if is_full_nbry else "Neutral"
                nb_tail = (
                    "Multiple cancellation pillars / strong dispositor convert struggle into durable rise."
                    if is_full_nbry else
                    "Single cancellation pillar softens debilitation, though real effort is still required before major gains."
                )
                add(nb_title, nb_cat, [p, dispositor],
                    f"Debilitation of {p} in {SIGNS[deb_s]} is cancelled because {'; '.join(reasons)}. {nb_tail}",
                    nature=nb_nat)

    # 11. PARIVARTANA YOGAS (Mutual Sign Exchange - Phaladeepika Ch. 6)
    for i in range(len(PLANETS_7)):
        for j in range(i + 1, len(PLANETS_7)):
            p1, p2 = PLANETS_7[i], PLANETS_7[j]
            if s[p1] in PLANET_OWN_SIGNS[p2] and s[p2] in PLANET_OWN_SIGNS[p1]:
                h1, h2 = h[p1], h[p2]
                if h1 in (6, 8, 12) or h2 in (6, 8, 12):
                    ptype, pnat = "Dainya Parivartana Yoga", "Mixed"
                elif h1 == 3 or h2 == 3:
                    ptype, pnat = "Kahala Parivartana Yoga", "Benefic"
                else:
                    ptype, pnat = "Maha Parivartana Yoga", "Benefic"
                dusth_note = ""
                if ptype == "Maha Parivartana Yoga":
                    co_dusth = [
                        f"{pl} also rules H{dh}"
                        for pl in (p1, p2)
                        for dh in (6, 8, 12)
                        if house_lords[dh] == pl and dh not in (h1, h2)
                    ]
                    if co_dusth:
                        dusth_note = f" (Caveat: {'; '.join(co_dusth)}, mixing expenditure/effort into the exchange.)"
                add(ptype, "Parivartana Yoga", [p1, p2],
                    f"{p1} (House {h1}) and {p2} (House {h2}) exchange signs. Deeply links and strengthens both houses.{dusth_note}", nature=pnat)

    # 12. AMALA YOGA (Natural benefic exclusively in 10th from Lagna OR Moon - Phaladeepika Ch. 6 v.12 & 19)
    in_10_lag = [p for p in PLANETS_9 if h[p] == 10]
    in_10_moon = [p for p in PLANETS_9 if ((s[p] - moon_s) % 12) + 1 == 10]
    if in_10_lag and all(p in nat_bens for p in in_10_lag):
        add("Amala Yoga (from Lagna)", "Fame & Virtue", in_10_lag,
            f"Only natural benefic(s) ({', '.join(in_10_lag)}) in 10th from Lagna (Phaladeepika Ch. 6 v.12). Spotless character, lasting career reputation.")
    elif in_10_moon and all(p in nat_bens for p in in_10_moon):
        add("Amala Yoga (from Moon)", "Fame & Virtue", in_10_moon,
            f"Only natural benefic(s) ({', '.join(in_10_moon)}) in 10th from Moon (Phaladeepika Ch. 6 v.19). Virtuous nature, lasting fame and honor.")

    # 13. SARASWATI YOGA (Jupiter, Venus, Mercury in Kendras/Trikonas/2nd & Jupiter strong)
    if all(h[p] in (1, 2, 4, 5, 7, 9, 10) for p in ("Jupiter", "Venus", "Mercury")):
        if s["Jupiter"] in PLANET_OWN_SIGNS["Jupiter"] or PLANET_EXALTATION["Jupiter"][0] == s["Jupiter"] or "Friend" in planet_dignity("Jupiter", planets):
            add("Saraswati Yoga", "Learning Yoga", ["Jupiter", "Venus", "Mercury"],
                "Jupiter, Venus, and Mercury occupy Kendras/Trikonas/2nd with strong Jupiter. Exceptional learning, arts, and eloquence.")

    # 14. VASUMATI YOGA (All natural benefics in Upachayas 3, 6, 10, 11 from Lagna OR Moon - Phaladeepika Ch. 6 v.19)
    if all(h[p] in (3, 6, 10, 11) for p in nat_bens):
        add("Vasumati Yoga (from Lagna)", "Wealth Yoga", nat_bens,
            "All natural benefics occupy Upachaya houses (3, 6, 10, 11) from Lagna (Phaladeepika Ch. 6 v.19). Steady self-made prosperity.")
    elif all(((s[p] - moon_s) % 12) + 1 in (3, 6, 10, 11) for p in nat_bens):
        add("Vasumati Yoga (from Moon)", "Wealth Yoga", nat_bens,
            "All natural benefics occupy Upachaya houses (3, 6, 10, 11) from Moon (Phaladeepika Ch. 6 v.19). Abundant independent wealth.")

    # 14b. MAHABHAGYA YOGA (Phaladeepika Ch. 6 v.14)
    if is_day_birth is not None:
        g = (gender or "M").strip().upper()
        asc_odd = (asc_sign % 2 == 0)
        sun_odd = (sun_s % 2 == 0)
        moon_odd = (moon_s % 2 == 0)
        if g == "M" and is_day_birth and asc_odd and sun_odd and moon_odd:
            add("Mahabhagya Yoga", "Raja Yoga", ["Sun", "Moon"],
                "Male born during daytime with Ascendant, Sun, and Moon all in odd signs (Phaladeepika Ch. 6 v.14). Exceptional fortune, prominence, and generosity.")
        elif g == "F" and (not is_day_birth) and (not asc_odd) and (not sun_odd) and (not moon_odd):
            add("Mahabhagya Yoga", "Raja Yoga", ["Sun", "Moon"],
                "Female born during nighttime with Ascendant, Sun, and Moon all in even signs (Phaladeepika Ch. 6 v.14). Exceptional fortune, grace, and enduring prosperity.")

    # 14c. SAKATA YOGA with Kendra cancellation (Phaladeepika Ch. 6 v.15)
    moon_from_jup = ((moon_s - s["Jupiter"]) % 12) + 1
    if moon_from_jup in (6, 8, 12) and h["Moon"] not in (1, 4, 7, 10):
        add("Sakata Yoga", "Lunar Yoga", ["Moon", "Jupiter"],
            f"Moon is in House {moon_from_jup} (6/8/12) from Jupiter and not in a Kendra from Lagna (Phaladeepika Ch. 6 v.15). Cyclical ups and downs requiring resilience.",
            nature="Challenging")

    # 14d. PARVATA YOGA (Phaladeepika Ch. 6 v.35: dispositor of Lagna lord in own/exalt sign in Kendra/Trikona)
    l1 = house_lords[1]
    l1_disp = SIGN_LORDS[s[l1]]
    if h[l1_disp] in (1, 4, 5, 7, 9, 10) and (s[l1_disp] in PLANET_OWN_SIGNS[l1_disp] or PLANET_EXALTATION[l1_disp][0] == s[l1_disp]):
        add("Parvata Yoga", "Raja Yoga", sorted(set([l1, l1_disp])),
            f"Dispositor of Lagna lord ({l1_disp}) occupies own/exalted sign ({SIGNS[s[l1_disp]]}) in House {h[l1_disp]} (Phaladeepika Ch. 6 v.35). Leadership, renown, and charitable nature.")

    # 14e. LAKSHMI YOGA (Phaladeepika Ch. 6 v.21: strong Lagna lord + 9th lord in own/exalt in Kendra/Trikona)
    l9_p = house_lords[9]
    l1_strong = (s[l1] in PLANET_OWN_SIGNS[l1] or PLANET_EXALTATION[l1][0] == s[l1] or "Friend" in planet_dignity(l1, planets))
    if l1_strong and h[l9_p] in (1, 4, 5, 7, 9, 10) and (s[l9_p] in PLANET_OWN_SIGNS[l9_p] or PLANET_EXALTATION[l9_p][0] == s[l9_p]):
        add("Lakshmi Yoga", "Wealth Yoga", sorted(set([l1, l9_p])),
            f"Strong Lagna lord ({l1}) and 9th lord ({l9_p}) in own/exalted sign in Kendra/Trikona (Phaladeepika Ch. 6 v.21). Prosperity, grace, and noble reputation.")

    # 14f. GOURI YOGA (Phaladeepika Ch. 6 v.21: Moon in own/exalt in Kendra/Trikona & aspected by Jupiter)
    if h["Moon"] in (1, 4, 5, 7, 9, 10) and (s["Moon"] in PLANET_OWN_SIGNS["Moon"] or PLANET_EXALTATION["Moon"][0] == s["Moon"]):
        if h["Moon"] in graha_drishti_houses("Jupiter", h["Jupiter"]):
            add("Gouri Yoga", "Fame & Virtue", ["Moon", "Jupiter"],
                "Moon in own/exalted sign in a Kendra/Trikona aspected by Jupiter (Phaladeepika Ch. 6 v.21). Attractive, respected, and blessed with family harmony.")

    # 15. NABHASA SANKHYA YOGA (Brihat Jataka Ch. 12 / BPHS Ch. 35: count of unique signs held by 7 planets)
    unique_signs_7 = len({s[p] for p in PLANETS_7})
    sankhya_map = {
        7: ("Veena Yoga", "7 planets in 7 signs: fond of music, arts, learning, and refined pleasures."),
        6: ("Dama Yoga", "7 planets in 6 signs: generous, helpful to others, wealthy, and learned."),
        5: ("Pasa Yoga", "7 planets in 5 signs: resourceful, skilful in earning, surrounded by family/associates."),
        4: ("Kedara Yoga", "7 planets in 4 signs: productive, grounded, helpful, earns through land/enterprise."),
        3: ("Soola Yoga", "7 planets in 3 signs: sharp, courageous, determined, overcomes obstacles through grit."),
        2: ("Yuga Yoga", "7 planets in 2 signs: unconventional, intense focus, non-traditional path."),
        1: ("Gola Yoga", "7 planets in 1 sign: extreme concentration of karma in a single house of life."),
    }
    # Unanimous 4-classic rule (BPHS Ch. 35 v.16-17, Brihat Jataka Ch. 12 v.10, Saravali, Jataka Parijata):
    # Sankhya Yogas do not operate independently when an earlier Asraya/Dala Nabhasa Yoga applies (except Gola).
    mods_7 = {s[p] % 3 for p in PLANETS_7}
    earlier_nabhasa = []
    if len(mods_7) == 1:
        m_only = next(iter(mods_7))
        earlier_nabhasa.append({0: "Rajju (Movable Asraya)", 1: "Musala (Fixed Asraya)", 2: "Nala (Dual Asraya)"}[m_only])
    kendra_occ_7 = [p for p in PLANETS_7 if h[p] in (1, 4, 7, 10)]
    if len(kendra_occ_7) >= 3 and len({h[p] for p in kendra_occ_7}) >= 3:
        if all(p in ("Jupiter", "Venus", "Mercury") for p in kendra_occ_7):
            earlier_nabhasa.append("Mala (Benefic Dala)")
        elif all(p in ("Sun", "Mars", "Saturn") for p in kendra_occ_7):
            earlier_nabhasa.append("Sarpa (Malefic Dala)")

    if unique_signs_7 in sankhya_map:
        sname, sdesc = sankhya_map[unique_signs_7]
        if earlier_nabhasa and unique_signs_7 != 1:
            sdesc += f" [Classical Nabhasa Note (BPHS Ch. 35 v.16 / Brihat Jataka Ch. 12): superseded by earlier Nabhasa Yoga: {', '.join(earlier_nabhasa)}.]"
        add(sname, "Nabhasa (Sankhya) Yoga", PLANETS_7, sdesc, nature="Neutral")

    # 16. SUBHAKARTARI / PAPAKARTARI ON LAGNA (includes all 9 grahas + lunar Paksha beneficence)
    in_2 = [p for p in PLANETS_9 if h[p] == 2]
    in_12 = [p for p in PLANETS_9 if h[p] == 12]
    moon_sun_arc = (planets["Moon"]["longitude"] - planets["Sun"]["longitude"]) % 360.0
    moon_is_bright = 72.0 <= moon_sun_arc <= 288.0
    dyn_bens = set(nat_bens) | ({"Moon"} if moon_is_bright else set())
    dyn_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"} | (set() if moon_is_bright else {"Moon"})
    if in_2 and in_12:
        if all(p in dyn_bens for p in in_2 + in_12):
            add("Subhakartari Yoga (on Lagna)", "Surrounding Yoga", in_2 + in_12,
                "Lagna hemmed between natural benefics in 2nd and 12th. Protected, prosperous, and harmonious vitality.")
        elif all(p in dyn_mals for p in in_2 + in_12):
            add("Papakartari Yoga (on Lagna)", "Surrounding Yoga", in_2 + in_12,
                "Lagna hemmed between natural malefics in 2nd and 12th. Requires perseverance against early pressures.", nature="Challenging")


    # 17. KALSARPA YOGA CHECK (All 7 physical planets hemmed strictly on one side of Rahu-Ketu axis)
    ra_lon = planets["Rahu"]["longitude"]
    ke_lon = planets["Ketu"]["longitude"]
    def _between_arc(start_l, end_l, pt_l):
        return ((pt_l - start_l) % 360.0) < ((end_l - start_l) % 360.0)
    all_ra_to_ke = all(_between_arc(ra_lon, ke_lon, planets[p]["longitude"]) for p in PLANETS_7)
    all_ke_to_ra = all(_between_arc(ke_lon, ra_lon, planets[p]["longitude"]) for p in PLANETS_7)
    if all_ra_to_ke or all_ke_to_ra:
        ks_names = {1:"Ananta",2:"Kulika",3:"Vasuki",4:"Shankhapala",5:"Padma",6:"Mahapadma",7:"Takshaka",8:"Karkotaka",9:"Shankhachuda",10:"Ghataka",11:"Vishadhara",12:"Sheshanaga"}
        add(f"{ks_names.get(h['Rahu'], '')} Kalsarpa Yoga".strip(), "Nodal Yoga", ["Rahu", "Ketu"],
            f"All 7 planets lie between Rahu (H{h['Rahu']}) and Ketu (H{h['Ketu']}). Intense karmic drive and dramatic life turns.", nature="Challenging")

    # 18. ADDITIONAL NABHASA YOGAS (BPHS Ch. 35 — Asraya, Dala & Key Akriti Yogas)
    mods_7 = {s[p] % 3 for p in PLANETS_7}
    if mods_7 == {0}:
        add("Rajju Yoga", "Nabhasa (Asraya) Yoga", list(PLANETS_7), "All 7 planets in Movable signs (BPHS Ch. 35). Fond of travel, enterprising, ambitious.")
    elif mods_7 == {1}:
        add("Musala Yoga", "Nabhasa (Asraya) Yoga", list(PLANETS_7), "All 7 planets in Fixed signs (BPHS Ch. 35). Resolute, proud, wealthy, and steady.")
    elif mods_7 == {2}:
        add("Nala Yoga", "Nabhasa (Asraya) Yoga", list(PLANETS_7), "All 7 planets in Dual signs (BPHS Ch. 35). Resourceful, clever, adaptable.")

    # Dala Yogas: Mala (all 3 benefics in Kendras, no malefics in Kendras) / Sarpa (malefics in 3 Kendras)
    ben_k = [p for p in nat_bens if h[p] in (1, 4, 7, 10)]
    mal_k = [p for p in ("Sun", "Mars", "Saturn") if h[p] in (1, 4, 7, 10)]
    if len(ben_k) == 3 and not mal_k:
        add("Mala Yoga", "Nabhasa (Dala) Yoga", ben_k, "Benefics exclusively occupy Kendras (BPHS Ch. 35). Comforts, vehicles, and pleasant life.")
    elif len(mal_k) == 3 and not ben_k:
        add("Sarpa Yoga", "Nabhasa (Dala) Yoga", mal_k, "Malefics exclusively occupy Kendras (BPHS Ch. 35). Life of persistence through tough tests.", nature="Challenging")

    # Akriti Yogas (Gada, Kamal, Vapi, Yupa/Sara/Shakti/Danda, Chakra/Samudra)
    hset_7 = {h[p] for p in PLANETS_7}
    if hset_7.issubset({1, 4, 7, 10}) and len(hset_7) == 4:
        add("Kamala Yoga", "Nabhasa (Akriti) Yoga", list(PLANETS_7), "All 7 planets occupy the 4 Kendras (BPHS Ch. 35). Renowned, virtuous, long-lived leader.")
    elif hset_7.issubset({2, 5, 8, 11}) or hset_7.issubset({3, 6, 9, 12}):
        add("Vapi Yoga", "Nabhasa (Akriti) Yoga", list(PLANETS_7), "All 7 planets occupy Panapara or Apoklima houses (BPHS Ch. 35). Steady wealth accumulation.")
    elif hset_7.issubset({1, 4}) or hset_7.issubset({4, 7}) or hset_7.issubset({7, 10}) or hset_7.issubset({10, 1}):
        add("Gada Yoga", "Nabhasa (Akriti) Yoga", list(PLANETS_7), "All 7 planets in two adjacent Kendras (BPHS Ch. 35). Wealthy, learned in arts & scriptures.")
    elif hset_7.issubset({1, 2, 3, 4}):
        add("Yupa Yoga", "Nabhasa (Akriti) Yoga", list(PLANETS_7), "All 7 planets occupy Houses 1–4 (BPHS Ch. 35). Spiritual, charitable, self-controlled.")
    elif hset_7.issubset({4, 5, 6, 7}):
        add("Sara Yoga", "Nabhasa (Akriti) Yoga", list(PLANETS_7), "All 7 planets occupy Houses 4–7 (BPHS Ch. 35). Skilful, bold, enterprising.")
    elif hset_7.issubset({7, 8, 9, 10}):
        add("Shakti Yoga", "Nabhasa (Akriti) Yoga", list(PLANETS_7), "All 7 planets occupy Houses 7–10 (BPHS Ch. 35). Resilient, determined, independent.")
    elif hset_7.issubset({10, 11, 12, 1}):
        add("Danda Yoga", "Nabhasa (Akriti) Yoga", list(PLANETS_7), "All 7 planets occupy Houses 10–1 (BPHS Ch. 35). Independent path requiring perseverance.")
    elif hset_7 == {1, 3, 5, 7, 9, 11}:
        add("Chakra Yoga", "Nabhasa (Akriti) Yoga", list(PLANETS_7), "All 7 planets in the 6 odd houses (BPHS Ch. 35). Sovereign leadership and authority.")
    elif hset_7 == {2, 4, 6, 8, 10, 12}:
        add("Samudra Yoga", "Nabhasa (Akriti) Yoga", list(PLANETS_7), "All 7 planets in the 6 even houses (BPHS Ch. 35). Abundant prosperity and graciousness.")

    # 19. CLASSICAL BPHS CH. 36 & PHALADEEPIKA CH. 6 YOGAS (Chamara, Sankha, Kahala, Pravrajya, Daridra)
    l1_p = house_lords[1]
    l4_p, l5_p, l6_p, l9_p, l11_p = house_lords[4], house_lords[5], house_lords[6], house_lords[9], house_lords[11]
    if h[l1_p] in (1, 4, 7, 10) and PLANET_EXALTATION[l1_p][0] == s[l1_p] and h[l1_p] in graha_drishti_houses("Jupiter", h["Jupiter"]):
        add("Chamara Yoga", "Raja Yoga", [l1_p, "Jupiter"], "Exalted Lagna lord in Kendra aspected by Jupiter (BPHS Ch. 36). Eloquence, wisdom, and royal honor.")
    if (((h[l6_p] - h[l5_p]) % 12) + 1) in (1, 4, 7, 10) and (s[l1_p] in PLANET_OWN_SIGNS[l1_p] or PLANET_EXALTATION[l1_p][0] == s[l1_p]):
        add("Sankha Yoga", "Raja Yoga", sorted(set([l1_p, l5_p, l6_p])), "5th and 6th lords in mutual Kendras with strong Lagna lord (BPHS Ch. 36). Humanitarian, learned, prosperous.")
    if (((h[l9_p] - h[l4_p]) % 12) + 1) in (1, 4, 7, 10) and (s[l1_p] in PLANET_OWN_SIGNS[l1_p] or PLANET_EXALTATION[l1_p][0] == s[l1_p]):
        add("Kahala Yoga", "Raja Yoga", sorted(set([l1_p, l4_p, l9_p])), "4th and 9th lords in mutual Kendras with strong Lagna lord (BPHS Ch. 36). Bold, energetic commander.")
    # Pravrajya (Renunciation / Sannyasa) Yoga: 4+ planets (from Sun..Saturn) in one sign with at least one strong
    for sign_i in range(12):
        cluster = [p for p in PLANETS_7 if s[p] == sign_i]
        if len(cluster) >= 4:
            add("Pravrajya (Sannyasa) Yoga", "Spiritual Yoga", cluster,
                f"{len(cluster)} planets ({', '.join(cluster)}) conjoined in {SIGNS[sign_i]} (Phaladeepika Ch. 27 / Brihat Jataka Ch. 15). Strong philosophical, ascetic, or deeply focused drive.")
            break
    if h[l11_p] in (6, 8, 12) and h[l1_p] in (6, 8, 12) and l11_p != l1_p:
        add("Daridra Yoga", "Challenging Yoga", [l1_p, l11_p],
            "11th lord and Lagna lord both in Dusthana houses (BPHS Ch. 42). Financial discipline and careful planning are vital.", nature="Challenging")

    return yogas


def check_kuja_dosha(asc_sign: int, planets: dict) -> dict:
    """
    Check Kuja Dosha (Manglik Dosha) from Lagna, Moon, and Venus with B.V. Raman's classical
    cancellation rules (How to Judge a Horoscope Vol. 2).
    """
    dosha_houses = {1, 2, 4, 7, 8, 12}
    h_lag = ((planets["Mars"]["sign_index"] - asc_sign) % 12) + 1
    h_moon = ((planets["Mars"]["sign_index"] - planets["Moon"]["sign_index"]) % 12) + 1
    h_ven = ((planets["Mars"]["sign_index"] - planets["Venus"]["sign_index"]) % 12) + 1

    from_lagna = h_lag in dosha_houses
    from_moon = h_moon in dosha_houses
    from_venus = h_ven in dosha_houses

    present = from_lagna or from_moon or from_venus
    exceptions = []
    ms = planets["Mars"]["sign_index"]
    if ms in (0, 7, 9):
        exceptions.append(f"Mars is in own/exalted sign ({SIGNS[ms]})")
    if asc_sign in (3, 4):
        exceptions.append(f"Mars is Yogakaraka for {SIGNS[asc_sign]} Ascendant")
    if ms in (4, 10):
        exceptions.append(f"Mars in {SIGNS[ms]} produces no Kuja Dosha (B.V. Raman Vol. 2, p. 64)")
    if planets["Mars"]["sign_index"] == planets["Moon"]["sign_index"]:
        exceptions.append("Mars conjoined with Moon neutralizes Kuja Dosha (B.V. Raman Vol. 2, p. 64)")
    if planets["Mars"]["sign_index"] == planets["Jupiter"]["sign_index"] or h_lag in graha_drishti_houses("Jupiter", ((planets["Jupiter"]["sign_index"] - asc_sign) % 12) + 1):
        exceptions.append("Mars is conjoined with or aspected by benefic Jupiter")
    if h_lag == 2 and ms in (2, 5):
        exceptions.append("Mars in 2nd in Gemini/Virgo")
    if h_lag == 12 and ms in (1, 6):
        exceptions.append("Mars in 12th in Taurus/Libra")
    if h_lag == 4 and ms in (0, 7):
        exceptions.append("Mars in 4th in Aries/Scorpio")
    if h_lag == 7 and ms in (3, 9):
        exceptions.append("Mars in 7th in Cancer/Capricorn")
    if h_lag == 8 and ms in (8, 11):
        exceptions.append("Mars in 8th in Sagittarius/Pisces")

    if not present:
        verdict = "No Kuja Dosha"
    elif exceptions:
        verdict = "Present but Cancelled / Mild"
    elif from_venus and not (from_lagna or from_moon):
        verdict = "Mild (Venus-Reference Kuja Dosha)"
    else:
        verdict = "Present"

    return {
        "verdict": verdict,
        "mars_house_from_lagna": h_lag,
        "mars_house_from_moon": h_moon,
        "mars_house_from_venus": h_ven,
        "from_lagna": from_lagna,
        "from_moon": from_moon,
        "from_venus": from_venus,
        "cancellations": exceptions,
    }
