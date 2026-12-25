"""
Brihat Parasara Hora Sastra (BPHS) Vol. 1 (R. Santhanam) — Chapters 9 to 23 Rule Engine.

Strictly implements verbatim, unambiguous rules from:
  - Ch. 9  (Evils at Birth: Balarishta, Matri-Arishta, Pitri-Arishta, pp. 109-118)
  - Ch. 10 (Antidotes for Evils: Arishta Bhanga, pp. 118-120)
  - Ch. 11 (Judgement of Houses: Prosperity vs. Annihilation v.14-16, pp. 120-126)
  - Ch. 12 (Effects of 1st House + Decanate Bodily Limbs v.12-15, pp. 126-132)
  - Ch. 13 (Effects of 2nd House: Wealth, Poverty, Eyes, Speech, pp. 132-137)
  - Ch. 14 (Effects of 3rd House: Co-born, Sex, Loss, Adverse Planets, pp. 137-141)
  - Ch. 15 (Effects of 4th House: Housing, Mother, Conveyances, pp. 142-144)
  - Ch. 16 (Effects of 5th House: Progeny, Adoption, Daughters, Timing, pp. 145-151)
  - Ch. 17 (Effects of 6th House: Ulcers/Limbs, Diseases, Timing, pp. 152-160)
  - Ch. 18 (Effects of 7th House: Spouse, Marital Felicity, Timing, Plurality, pp. 160-169)
  - Ch. 19 (Effects of 8th House: Long-Life & Short-Life Combinations, pp. 169-172)
  - Ch. 20 (Effects of 9th House: Fortunes, Father, Timing, pp. 173-178)
  - Ch. 21 (Effects of 10th House: Career, Authority, Fame, Obstructions, pp. 178-183)
  - Ch. 22 (Effects of 11th House: Gains, Nishkas, Obstructions, pp. 183-185)
  - Ch. 23 (Effects of 12th House: Expenses, Visible/Invisible Halves, Moksha, pp. 186-188)

Every returned item carries its exact `source` citation ("BPHS Vol. 1 Ch. X v.Y").
"""

import datetime
from .constants import (
    SIGNS, SIGN_LORDS, PLANETS_7, PLANETS_9,
    PLANET_EXALTATION, PLANET_DEBILITATION, PLANET_OWN_SIGNS,
    NATURAL_ENEMIES, APOKLIMA_HOUSES,
)
from .ephemeris import norm360
from .strengths import graha_drishti_houses, planet_dignity, check_combustion


# ---------------------------------------------------------------------------
# Helpers: Benefic/Malefic Classification (BPHS Ch. 3 v.11) & Hemispheres
# ---------------------------------------------------------------------------

def _classify_nat_natures(planets: dict) -> tuple:
    """Return (nat_benefics, nat_malefics) per BPHS Ch. 3 v.11 (waxing Moon & unafflicted Mercury)."""
    moon_sun_diff = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    waxing_moon = moon_sun_diff < 180.0
    base_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    if not waxing_moon:
        base_mals.add("Moon")
    merc_s = planets["Mercury"]["sign_index"]
    merc_with_mal = any(planets[m]["sign_index"] == merc_s for m in ("Sun", "Mars", "Saturn", "Rahu", "Ketu"))
    nat_bens = {"Jupiter", "Venus"}
    if waxing_moon:
        nat_bens.add("Moon")
    if merc_with_mal:
        base_mals.add("Mercury")
    else:
        nat_bens.add("Mercury")
    return nat_bens, base_mals, waxing_moon


def _is_in_visible_half(planet_lon: float, asc_lon: float) -> bool:
    """
    Visible half (Drisya Chakrartha, BPHS Ch. 12 p. 130 & Ch. 23 v.8 p. 187):
    180 degrees counted BACKWARDS from Ascendant cusp (Houses 12..7).
    """
    # Distance backward from asc_lon: (asc_lon - planet_lon) % 360 in (0, 180]
    back_dist = norm360(asc_lon - planet_lon)
    return 0.0 < back_dist <= 180.0


def _is_hemmed(target_house: int, h_map: dict, group_set: set) -> bool:
    """Return True if planets from group_set occupy BOTH the 12th and 2nd houses from target_house."""
    prev_h = ((target_house - 2) % 12) + 1
    next_h = (target_house % 12) + 1
    has_prev = any(h_map[p] == prev_h for p in group_set if p in h_map)
    has_next = any(h_map[p] == next_h for p in group_set if p in h_map)
    return has_prev and has_next


def _aspected_by(target_house: int, h_map: dict, group_set: set) -> list:
    """Return planets in group_set casting full Graha Drishti on target_house."""
    return [p for p in group_set if p in h_map and target_house in graha_drishti_houses(p, h_map[p])]


# ---------------------------------------------------------------------------
# Chapters 9 & 10 — Balarishta, Parental Arishta & Arishta Bhanga Antidotes
# ---------------------------------------------------------------------------

def evaluate_balarishta_bphs9_10(
    asc_sign: int,
    planets: dict,
    panchanga: dict,
    asc_lon: float = None,
    vargas: dict = None,
    shadbala: dict = None,
    birth_dt: datetime.datetime = None,
    sunrise_dt: datetime.datetime = None,
    sunset_dt: datetime.datetime = None,
) -> dict:
    """
    Verbatim evaluation of BPHS Vol. 1 Ch. 9 (v.3-45: Balarishta, Matri-Arishta, Pitri-Arishta)
    and Ch. 10 (v.2-9: Arishta Bhanga Antidotes).
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    nat_bens, nat_mals, waxing_moon = _classify_nat_natures(planets)
    l1 = SIGN_LORDS[asc_sign]

    balarishta_risks = []
    mother_risks = []
    father_risks = []
    antidotes = []

    # --- CH. 9: SHORT-LIFE / BALARISHTA (v.3-23) ---
    # v.3: Moon in 6/8/12 aspected by a malefic -> early death (up to 8y if also aspected by benefic)
    if h["Moon"] in (6, 8, 12):
        mal_asp_mo = _aspected_by(h["Moon"], h, nat_mals - {"Moon"})
        ben_asp_mo = _aspected_by(h["Moon"], h, nat_bens - {"Moon"})
        if mal_asp_mo:
            if ben_asp_mo:
                balarishta_risks.append(
                    f"Moon in House {h['Moon']} aspected by malefic(s) {', '.join(mal_asp_mo)} and benefic(s) {', '.join(ben_asp_mo)} (BPHS Ch. 9 v.3): classical early-childhood health vulnerability (up to age 8)."
                )
            else:
                balarishta_risks.append(
                    f"Moon in House {h['Moon']} aspected by malefic(s) {', '.join(mal_asp_mo)} without benefic aspect (BPHS Ch. 9 v.3): strong Balarishta indicator."
                )

    # v.4: Retrograde benefic in 6/8/12 aspected by malefic with no benefic in Lagna
    ben_in_lagna = any(h[bp] == 1 for bp in nat_bens)
    if not ben_in_lagna:
        for bp in ("Jupiter", "Venus", "Mercury"):
            if bp in nat_bens and planets[bp].get("retrograde") and h[bp] in (6, 8, 12):
                mal_asp = _aspected_by(h[bp], h, nat_mals)
                if mal_asp:
                    balarishta_risks.append(
                        f"Retrograde benefic {bp} in Dusthana House {h[bp]} aspected by {', '.join(mal_asp)} without a benefic in Lagna (BPHS Ch. 9 v.4): classical Balarishta vulnerability."
                    )

    # v.6: Mars in H1 or H8 conjoined Saturn/Sun or aspected by malefic, without benefic aspect
    if h["Mars"] in (1, 8):
        ma_ben_asp = _aspected_by(h["Mars"], h, nat_bens)
        ma_with_sa_su = (s["Mars"] in (s["Saturn"], s["Sun"]))
        ma_mal_asp = _aspected_by(h["Mars"], h, nat_mals - {"Mars"})
        if (ma_with_sa_su or ma_mal_asp) and not ma_ben_asp:
            balarishta_risks.append(
                f"Mars in House {h['Mars']} afflicted by Saturn/Sun or malefic aspect without benefic aspect (BPHS Ch. 9 v.6): classical accident/vitality Balarishta."
            )

    # v.7: Sun & Moon joined with Rahu while Saturn & Mars aspect Lagna
    if s["Sun"] == s["Rahu"] and s["Moon"] == s["Rahu"]:
        if 1 in graha_drishti_houses("Saturn", h["Saturn"]) and 1 in graha_drishti_houses("Mars", h["Mars"]):
            balarishta_risks.append("Sun & Moon conjoined Rahu with Saturn & Mars aspecting Lagna (BPHS Ch. 9 v.7): severe infant Balarishta.")

    # v.8: Saturn in 10th, Moon in 6th, Mars in 7th (child + mother)
    if h["Saturn"] == 10 and h["Moon"] == 6 and h["Mars"] == 7:
        balarishta_risks.append("Saturn in H10, Moon in H6, Mars in H7 (BPHS Ch. 9 v.8): severe Balarishta for child and mother.")

    # v.9: Saturn in 1st, Moon in 8th, Jupiter in 3rd
    if h["Saturn"] == 1 and h["Moon"] == 8 and h["Jupiter"] == 3:
        balarishta_risks.append("Saturn in H1, Moon in H8, Jupiter in H3 (BPHS Ch. 9 v.9): classical Balarishta.")

    # v.11: Sun, Moon, Venus, or Rahu in H12 without aspect from any of these four on H12
    h12_v11 = [p for p in ("Sun", "Moon", "Venus", "Rahu") if h[p] == 12]
    if h12_v11:
        asp_12_v11 = [p for p in ("Sun", "Moon", "Venus", "Rahu") if 12 in graha_drishti_houses(p, h[p])]
        if not asp_12_v11:
            # Exception Ch. 10 v.6: Sun in H12 for Libra Lagna gives 100y longevity!
            if not (asc_sign == 6 and h12_v11 == ["Sun"]):
                balarishta_risks.append(
                    f"{', '.join(h12_v11)} in House 12 unaspected by Sun/Moon/Venus/Rahu (BPHS Ch. 9 v.11): classical short-life factor."
                )

    # v.12: Moon with a malefic in H8, H7, or H1 unrelated to a benefic
    if h["Moon"] in (1, 7, 8):
        mo_with_mal = any(s[m] == s["Moon"] for m in (nat_mals - {"Moon"}))
        mo_ben_rel = any(s[b] == s["Moon"] for b in (nat_bens - {"Moon"})) or bool(_aspected_by(h["Moon"], h, nat_bens - {"Moon"}))
        if mo_with_mal and not mo_ben_rel:
            balarishta_risks.append(f"Moon conjoined a malefic in House {h['Moon']} without benefic relief (BPHS Ch. 9 v.12): Balarishta warning.")

    # v.13-14: Birth in Sandhya (72 min before sunrise or after sunset), Moon Hora, or Gandanta WHILE Moon & malefics in Kendras
    in_sandhya = False
    if birth_dt and sunrise_dt and sunset_dt:
        sr_diff = (sunrise_dt - birth_dt).total_seconds() / 60.0
        ss_diff = (birth_dt - sunset_dt).total_seconds() / 60.0
        in_sandhya = (0.0 <= sr_diff <= 72.0) or (0.0 <= ss_diff <= 72.0)
    in_moon_hora = bool(vargas and vargas.get("D-2", {}).get("asc_sign") == 3)
    in_gandanta = False
    if asc_lon is not None:
        a_deg = asc_lon % 30.0
        in_gandanta = (asc_sign in (3, 7, 11) and a_deg >= (30.0 - 30.0 / 9.0))
    if (in_sandhya or in_moon_hora or in_gandanta) and h["Moon"] in (1, 4, 7, 10) and any(h[m] in (1, 4, 7, 10) for m in (nat_mals - {"Moon"})):
        triggers_13 = [lbl for lbl, cond in (("Sandhya twilight (v.14)", in_sandhya), ("Moon Hora", in_moon_hora), ("Gandanta Lagna", in_gandanta)) if cond]
        balarishta_risks.append(
            f"Birth in {' / '.join(triggers_13)} with Moon and malefics in Kendras (BPHS Ch. 9 v.13-14): Balarishta warning."
        )

    # v.15: Scorpio Lagna with all malefics in oriental/eastern half (H10..H3) and all benefics in occidental/western half (H4..H9)
    if asc_sign == 7:
        oriental = {10, 11, 12, 1, 2, 3}
        occidental = {4, 5, 6, 7, 8, 9}
        phys_mals = [p for p in PLANETS_7 if p in nat_mals]
        phys_bens = [p for p in PLANETS_7 if p in nat_bens]
        if phys_mals and phys_bens and all(h[p] in oriental for p in phys_mals) and all(h[p] in occidental for p in phys_bens):
            balarishta_risks.append("Scorpio Lagna with all malefics in oriental half and benefics in occidental half (BPHS Ch. 9 v.15 — Vajra Mushti): severe Balarishta.")

    # v.16: Malefics in H12 & H6 (or H8 & H2) while Lagna is hemmed between malefics
    if _is_hemmed(1, h, nat_mals):
        m_12_6 = any(h[m] == 12 for m in nat_mals) and any(h[m] == 6 for m in nat_mals)
        m_8_2 = any(h[m] == 8 for m in nat_mals) and any(h[m] == 2 for m in nat_mals)
        if m_12_6 or m_8_2:
            balarishta_risks.append("Lagna hemmed by malefics with malefics on 6/12 or 2/8 axis (BPHS Ch. 9 v.16): Balarishta indicator.")

    # v.17: Malefics in H1 & H7 while Moon is conjoined a malefic without benefic relief
    if any(h[m] == 1 for m in nat_mals) and any(h[m] == 7 for m in nat_mals):
        mo_with_mal = any(s[m] == s["Moon"] for m in (nat_mals - {"Moon"}))
        mo_ben_rel = any(s[b] == s["Moon"] for b in (nat_bens - {"Moon"})) or bool(_aspected_by(h["Moon"], h, nat_bens - {"Moon"}))
        if mo_with_mal and not mo_ben_rel:
            balarishta_risks.append("Malefics across 1/7 axis with Moon conjoined a malefic and no benefic relief (BPHS Ch. 9 v.17): Balarishta indicator.")

    # v.18: Waning Moon in H1 while malefics occupy H8 and a Kendra
    if (not waxing_moon) and h["Moon"] == 1:
        if any(h[m] == 8 for m in nat_mals) and any(h[m] in (1, 4, 7, 10) for m in (nat_mals - {"Moon"})):
            balarishta_risks.append("Waning Moon in H1 with malefics in H8 and a Kendra (BPHS Ch. 9 v.18): Balarishta indicator.")

    # v.19-20: Moon in H1, H8, H12, or H7 hemmed between malefics (+ v.20 H7/H8 malefic -> child + mother)
    if h["Moon"] in (1, 7, 8, 12) and _is_hemmed(h["Moon"], h, nat_mals - {"Moon"}):
        extra_20 = " (and malefic in H7/H8 affects mother too — v.20)" if (h["Moon"] == 1 and any(h[m] in (7, 8) for m in nat_mals)) else ""
        balarishta_risks.append(f"Moon in House {h['Moon']} hemmed between malefics (BPHS Ch. 9 v.19{extra_20}): Balarishta indicator.")

    # v.21: Saturn in H12, Sun in H9, Mars in H8 without benefic aspect
    if h["Saturn"] == 12 and h["Sun"] == 9 and h["Mars"] == 8:
        if not (_aspected_by(12, h, nat_bens) or _aspected_by(9, h, nat_bens) or _aspected_by(8, h, nat_bens)):
            balarishta_risks.append("Saturn in H12, Sun in H9, Mars in H8 without benefic aspect (BPHS Ch. 9 v.21): severe Balarishta.")

    # v.22: Waning Moon in H1 with malefic in H7
    if (not waxing_moon) and h["Moon"] == 1 and any(h[m] == 7 for m in (nat_mals - {"Moon"})):
        balarishta_risks.append("Waning Moon in H1 with malefic in H7 (BPHS Ch. 9 v.22): Balarishta indicator.")

    # v.23: All 7 planets in Apoklima houses (3, 6, 9, 12) devoid of strength
    if all(h[p] in APOKLIMA_HOUSES for p in PLANETS_7):
        weak_all = True if not shadbala else all(shadbala[p]["strength_ratio"] < 1.0 for p in PLANETS_7)
        if weak_all:
            balarishta_risks.append("All 7 planets weak in Apoklima houses H3/6/9/12 (BPHS Ch. 9 v.23): severe Balarishta.")

    # --- CH. 9: EVILS TO MOTHER (v.24-33, 43-45) ---
    mal_asp_mo_all = _aspected_by(h["Moon"], h, nat_mals - {"Moon"})
    if len(mal_asp_mo_all) >= 3:
        mother_risks.append(f"Moon aspected by 3+ malefics ({', '.join(mal_asp_mo_all)}) (BPHS Ch. 9 v.24): Matri-Arishta.")
    if all(h[p] == 2 for p in ("Rahu", "Mercury", "Venus", "Sun", "Saturn")):
        mother_risks.append("Rahu, Mercury, Venus, Sun & Saturn in H2 (BPHS Ch. 9 v.25): severe parental Arishta.")
    if h["Sun"] == 7 and (s["Sun"] == PLANET_EXALTATION["Sun"][0] or s["Sun"] == PLANET_DEBILITATION["Sun"][0]):
        mother_risks.append("Sun exalted/debilitated in H7 (BPHS Ch. 9 v.27): early maternal feeding/nursing difficulty.")
    if any(h[m] == 6 for m in nat_mals) and any(h[m] == 12 for m in nat_mals):
        mother_risks.append("Malefics occupying both H6 and H12 (BPHS Ch. 9 v.29): strain/evils to mother.")
    if h["Jupiter"] == 1 and h["Saturn"] == 2 and h["Rahu"] == 3:
        mother_risks.append("Jupiter in H1, Saturn in H2, Rahu in H3 (BPHS Ch. 9 v.31): classical Matri-Arishta.")
    mo_4_s = (s["Moon"] + 3) % 12
    mo_4_mals = [m for m in (nat_mals - {"Moon"}) if s[m] == mo_4_s and SIGN_LORDS[mo_4_s] in NATURAL_ENEMIES.get(m, set())]
    if mo_4_mals and not any(h[b] in (1, 4, 7, 10) for b in nat_bens):
        mother_risks.append(f"Malefic {', '.join(mo_4_mals)} in enemy sign 4th from Moon with no benefic in Kendra (BPHS Ch. 9 v.28): Matri-Arishta.")
    if any(((s[m] - s["Moon"]) % 12) + 1 in (4, 6, 8) for m in (nat_mals - {"Moon"})) and not any(((s[b] - s["Moon"]) % 12) + 1 in (4, 6, 8) for b in (nat_bens - {"Moon"})):
        mother_risks.append("Malefics in 4th/6th/8th from Moon without benefics (BPHS Ch. 9 v.44-45): maternal health/stress sensitivity.")

    # --- CH. 9: EVILS TO FATHER (v.29, 34-45) ---
    if any(h[m] == 4 for m in nat_mals) and any(h[m] == 10 for m in nat_mals):
        father_risks.append("Malefics occupying both H4 and H10 (BPHS Ch. 9 v.29): strain/evils to father.")
    if h["Saturn"] == 1 and h["Mars"] == 7 and h["Moon"] == 6:
        father_risks.append("Saturn in H1, Mars in H7, Moon in H6 (BPHS Ch. 9 v.34 & v.39): classical Pitri-Arishta.")
    if h["Jupiter"] == 1 and all(h[p] == 2 for p in ("Saturn", "Sun", "Mars", "Mercury")):
        father_risks.append("Jupiter in H1 with Saturn, Sun, Mars, Mercury in H2 (BPHS Ch. 9 v.35): Pitri-Arishta around marriage.")
    sun_with_or_hem = any(s[m] == s["Sun"] for m in (nat_mals - {"Sun"})) or _is_hemmed(h["Sun"], h, nat_mals - {"Sun"})
    if sun_with_or_hem and any(((s[m] - s["Sun"]) % 12) + 1 == 7 for m in (nat_mals - {"Sun"})):
        father_risks.append("Sun conjoined/hemmed by malefics with a malefic in 7th from Sun (BPHS Ch. 9 v.36): Pitri-Arishta.")
    if h["Sun"] == 7 and h["Mars"] == 10 and h["Rahu"] == 12:
        father_risks.append("Sun in H7, Mars in H10, Rahu in H12 (BPHS Ch. 9 v.37): classical Pitri-Arishta.")
    if h["Mars"] == 10 and SIGN_LORDS[s["Mars"]] in NATURAL_ENEMIES["Mars"]:
        father_risks.append("Mars in H10 in enemy sign (Gemini/Virgo) (BPHS Ch. 9 v.38): classical Pitri-Arishta.")
    if vargas and vargas.get("D-9", {}).get("planets", {}).get("Sun") in (0, 7) and h["Sun"] in graha_drishti_houses("Saturn", h["Saturn"]):
        father_risks.append("Sun in Mars Navamsa (Aries/Scorpio) aspected by Saturn (BPHS Ch. 9 v.40): Pitri-Arishta.")
    if any(((s[m] - s["Sun"]) % 12) + 1 in (4, 6, 8) for m in (nat_mals - {"Sun"})) and not any(((s[b] - s["Sun"]) % 12) + 1 in (4, 6, 8) for b in nat_bens):
        father_risks.append("Malefics in 4th/6th/8th from Sun without benefics (BPHS Ch. 9 v.44): paternal health/stress sensitivity.")

    # --- CH. 10: ANTIDOTES FOR EVILS / ARISHTA BHANGA (v.2-9) ---
    # v.2: Mercury, Jupiter, or Venus in Kendra (1, 4, 7, 10) from Lagna
    bens_kendra = [p for p in ("Mercury", "Jupiter", "Venus") if h[p] in (1, 4, 7, 10)]
    if bens_kendra:
        antidotes.append(f"{', '.join(bens_kendra)} in Kendra from Lagna (BPHS Ch. 10 v.2): major shield destroying general Arishta.")

    # v.3: Strong Jupiter in Ascendant (H1) (note p. 119: Capricorn debilitation caveat)
    if h["Jupiter"] == 1:
        cap_note = " (caution: debilitated in Capricorn — requires extra strength per p. 119)" if asc_sign == 9 else ""
        antidotes.append(f"Jupiter in Ascendant (BPHS Ch. 10 v.3{cap_note}): supreme protective Arishta Bhanga shield.")

    # v.4: Strong Ascendant lord in Kendra (H1, 4, 7, 10)
    l1_dig = planet_dignity(l1, planets)
    l1_strong = any(k in l1_dig for k in ("Exalted", "Own", "Moolatrikona", "Great Friend")) or (shadbala and shadbala[l1]["strength_ratio"] >= 1.0)
    if h[l1] in (1, 4, 7, 10) and l1_strong:
        antidotes.append(f"Strong Lagna Lord {l1} ({l1_dig}) in Kendra House {h[l1]} (BPHS Ch. 10 v.4): singly counteracts all Arishta.")

    # v.5: Night birth in Shukla Paksha with benefic aspect on Lagna; OR Day birth in Krishna Paksha with malefic aspect on Lagna
    is_day = bool(panchanga.get("is_day_birth", True))
    is_shukla = "Shukla" in str(panchanga.get("tithi", {}).get("paksha", ""))
    if (not is_day) and is_shukla and _aspected_by(1, h, nat_bens):
        antidotes.append("Night birth in Shukla Paksha with benefic aspect on Lagna (BPHS Ch. 10 v.5): destroys all evils.")
    elif is_day and (not is_shukla) and _aspected_by(1, h, nat_mals):
        antidotes.append("Day birth in Krishna Paksha with malefic aspect on Lagna (BPHS Ch. 10 v.5): destroys all evils.")

    # v.6: Sun in H12 for Libra Ascendant -> 100-year life span
    if asc_sign == 6 and h["Sun"] == 12:
        antidotes.append("Sun in House 12 for Libra Ascendant (BPHS Ch. 10 v.6): confers long life (100-year Arishta Bhanga).")

    # v.7: Mars conjoined or aspected by Jupiter -> destroys Arishta & auspicious for mother
    if s["Mars"] == s["Jupiter"] or h["Mars"] in graha_drishti_houses("Jupiter", h["Jupiter"]):
        antidotes.append("Mars conjoined or aspected by Jupiter (BPHS Ch. 10 v.7): cancels Arishta and protects mother.")

    # v.8-9: Malefics hemmed by benefics while Kendras/Trikonas hold benefics
    bens_kt = [b for b in nat_bens if h[b] in (1, 4, 5, 7, 9, 10)]
    if bens_kt and any(_is_hemmed(h[m], h, nat_bens) for m in nat_mals):
        antidotes.append("Malefics hemmed by benefics with benefics in Kendras/Trikonas (BPHS Ch. 10 v.8-9): cancels Arishta and protects bhavas.")

    return {
        "balarishta_risks": balarishta_risks,
        "mother_risks": mother_risks,
        "father_risks": father_risks,
        "antidotes": antidotes,
    }


# ---------------------------------------------------------------------------
# Chapter 11 (v.14-16) — Prosperity vs. Annihilation of Every Bhava
# ---------------------------------------------------------------------------

def evaluate_bhava_prosperity_bphs11(
    asc_sign: int,
    planets: dict,
    avasthas: dict,
    planetary_wars: list = None,
) -> list:
    """
    Exact BPHS Vol. 1 Ch. 11 v.14-16 (pp. 123-126) assessment for all 12 Houses:
      - Prosperity factors (v.14):
          (1) House occupied or aspected by a natural benefic
          (2) House occupied or aspected by its own lord
          (3) House lord in Kumara or Yuva Baladi Avastha
          (4) House lord in Jagrat (Prabuddha — own/exalted) Avastha
          (5) House lord placed in House 10
      - Annihilation / Affliction factors (v.15-16):
          (1) House lord conjoined a natural malefic
          (2) House lord conjoined a Trika lord (H6, H8, or H12)
          (3) House lord defeated in Graha Yuddha (planetary war)
          (4) House lord in Vriddha, Mrita, or Sushupti (Supta) Avastha
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    nat_bens, nat_mals, _ = _classify_nat_natures(planets)
    house_lords = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    trika_lords = {house_lords[6], house_lords[8], house_lords[12]}
    war_losers = {w["loser"] for w in (planetary_wars or []) if "loser" in w}

    out = []
    for hn in range(1, 13):
        lord = house_lords[hn]
        av = avasthas.get(lord, {})
        bal = av.get("baladi", "")
        jag = av.get("jagradadi", "")
        pros = []
        cons = []

        # Prosperity (v.14)
        occ_bens = [b for b in nat_bens if h[b] == hn]
        asp_bens = _aspected_by(hn, h, nat_bens)
        if occ_bens or asp_bens:
            pros.append(f"Benefic support ({', '.join(sorted(set(occ_bens + asp_bens)))}) — BPHS Ch. 11 v.14")
        if h[lord] == hn or hn in graha_drishti_houses(lord, h[lord]):
            pros.append(f"Occupied/aspected by own lord {lord} — BPHS Ch. 11 v.14")
        if bal.startswith("Yuva") or bal.startswith("Kumara"):
            pros.append(f"Lord {lord} in {bal} — BPHS Ch. 11 v.14")
        if jag.startswith("Jagrat"):
            pros.append(f"Lord {lord} in Prabuddha/Jagrat (Own/Exalted) — BPHS Ch. 11 v.14")
        if h[lord] == 10:
            pros.append(f"Lord {lord} placed in House 10 — BPHS Ch. 11 v.14")

        # Affliction / Annihilation (v.15-16)
        mals_with_l = [m for m in (nat_mals - {lord}) if s[m] == s[lord]]
        if mals_with_l:
            cons.append(f"Lord {lord} conjoined malefic(s) {', '.join(mals_with_l)} — BPHS Ch. 11 v.15")
        trika_with_l = [tl for tl in (trika_lords - {lord}) if s[tl] == s[lord]]
        if trika_with_l:
            cons.append(f"Lord {lord} conjoined Trika lord(s) {', '.join(trika_with_l)} — BPHS Ch. 11 v.15")
        if lord in war_losers:
            cons.append(f"Lord {lord} defeated in Planetary War — BPHS Ch. 11 v.16")
        if bal.startswith("Vriddha") or bal.startswith("Mrita"):
            cons.append(f"Lord {lord} in {bal} — BPHS Ch. 11 v.16")
        if jag.startswith("Sushupti"):
            cons.append(f"Lord {lord} in Supta/Sushupti (Debilitated/Enemy) — BPHS Ch. 11 v.16")

        if len(pros) > len(cons):
            verdict = "Prosperous"
        elif len(cons) > len(pros):
            verdict = "Afflicted / Strained"
        else:
            verdict = "Mixed"

        out.append({
            "house": hn,
            "lord": lord,
            "verdict": verdict,
            "prosperity_factors": pros,
            "affliction_factors": cons,
        })
    return out


# ---------------------------------------------------------------------------
# Chapter 12 (v.12-15, pp. 129-132) — Decanates & 36-Part Bodily Limbs / Marks
# ---------------------------------------------------------------------------

_DECANATE_LIMB_TABLES = {
    1: {  # 1st Drekkana rising (0-10°): Head, Eyes, Ears, Nose, Temple, Chin, Face
        1: "Head", 2: "Right Eye", 12: "Left Eye", 3: "Right Ear", 11: "Left Ear",
        4: "Right Nostril", 10: "Left Nostril", 5: "Right Temple/Cheek", 9: "Left Temple/Cheek",
        6: "Right Chin", 8: "Left Chin", 7: "Face",
    },
    2: {  # 2nd Drekkana rising (10-20°): Neck, Shoulder, Arm, Side, Heart, Stomach, Navel
        1: "Neck", 2: "Right Shoulder", 12: "Left Shoulder", 3: "Right Arm", 11: "Left Arm",
        4: "Right Side of Trunk", 10: "Left Side of Trunk", 5: "Right Side of Heart", 9: "Left Side of Heart",
        6: "Right Side of Stomach", 8: "Left Side of Stomach", 7: "Navel",
    },
    3: {  # 3rd Drekkana rising (20-30°): Pelvis, Anus/Genitals, Testicles/Ovaries, Thigh, Knee, Calf, Foot
        1: "Pelvis", 2: "Right Anus/Genitals", 12: "Left Anus/Genitals",
        3: "Right Testicle/Ovary", 11: "Left Testicle/Ovary", 4: "Right Thigh", 10: "Left Thigh",
        5: "Right Knee", 9: "Left Knee", 6: "Right Calf", 8: "Left Calf", 7: "Foot",
    },
}


def compute_drekkana_body_marks_bphs12(asc_lon: float, planets: dict) -> dict:
    """
    Exact BPHS Vol. 1 Ch. 12 v.12-15 (pp. 129-132):
      - Rising Drekkana (1st: 0-10°, 2nd: 10-20°, 3rd: 20-30°) maps all 12 houses to exact bodily limbs.
      - Visible half (already risen, H12..H7) = Left side; Invisible half (yet to rise, H1..H6) = Right side.
      - Malefic occupation -> ulcer/scar; Benefic occupation -> mole/mark (v.15).
    """
    asc_lon = norm360(asc_lon)
    asc_s = int(asc_lon // 30.0)
    drek_num = min(3, int((asc_lon % 30.0) // 10.0) + 1)
    limb_map = _DECANATE_LIMB_TABLES[drek_num]
    nat_bens, nat_mals, _ = _classify_nat_natures(planets)

    marks = []
    for p in PLANETS_9:
        h_num = ((planets[p]["sign_index"] - asc_s) % 12) + 1
        vis = _is_in_visible_half(planets[p]["longitude"], asc_lon)
        limb = limb_map[h_num]
        if h_num in (1, 7):
            limb = f"{'Left' if vis else 'Right'} side of {limb}"
        mark_type = "Mole / auspicious mark (Benefic)" if p in nat_bens else "Scar / ulcer / mark (Malefic)"
        marks.append({
            "planet": p,
            "house": h_num,
            "hemisphere": "Visible (Left)" if vis else "Invisible (Right)",
            "limb": limb,
            "indication": mark_type,
            "source": "BPHS Vol. 1 Ch. 12 v.12-15",
        })
    return {"rising_drekkana": drek_num, "marks": marks}


# ---------------------------------------------------------------------------
# Chapters 12–23 — Systematic House-by-House Classical Combination Scanner
# ---------------------------------------------------------------------------

def evaluate_houses_1_to_12_bphs(
    asc_sign: int,
    asc_lon: float,
    planets: dict,
    vargas: dict = None,
    shadbala: dict = None,
    vaiseshikamsa: dict = None,
) -> dict:
    """
    Evaluate all concrete, unambiguous classical combinations from BPHS Vol. 1 Chapters 12–23
    for the given horoscope, grouped by house (1..12) plus Ch. 23 v.8 hemisphere manifestness.
    """
    h = {p: ((planets[p]["sign_index"] - asc_sign) % 12) + 1 for p in PLANETS_9}
    s = {p: planets[p]["sign_index"] for p in PLANETS_9}
    l = {hn: SIGN_LORDS[(asc_sign + hn - 1) % 12] for hn in range(1, 13)}
    nat_bens, nat_mals, waxing_moon = _classify_nat_natures(planets)

    def _is_exalt(p): return PLANET_EXALTATION.get(p, (-1, 0))[0] == s[p]
    def _is_debil(p): return PLANET_DEBILITATION.get(p, (-1, 0))[0] == s[p]
    def _is_own(p):   return s[p] in PLANET_OWN_SIGNS.get(p, [])
    def _is_comb(p):  return check_combustion(p, planets)["combust"]
    def _is_strong(p):
        if shadbala and p in shadbala:
            return shadbala[p]["strength_ratio"] >= 1.0
        return _is_exalt(p) or _is_own(p)
    def _d9_s(p): return vargas["D-9"]["planets"][p] if vargas and "D-9" in vargas else None
    def _d9_asc(): return vargas["D-9"]["asc_sign"] if vargas and "D-9" in vargas else None

    by_house = {hn: [] for hn in range(1, 13)}

    def add(hn, nature, title, text, source):
        by_house[hn].append({"nature": nature, "title": title, "effect": text, "source": source})

    # --- CH. 12: 1st HOUSE (Tanu Bhava) ---
    l1 = l[1]
    if h[l1] in (1, 4, 5, 7, 9, 10):
        add(1, "Benefic", "Physical Felicity", f"Lagna lord {l1} in Kendra/Trikona (H{h[l1]}): consistent physical comforts and resilience.", "BPHS Vol. 1 Ch. 12 v.1")
    if h[l1] in (6, 8, 12) or any(s[m] == s[l1] for m in (nat_mals - {l1})):
        add(1, "Challenging", "Diminished Physical Comfort", f"Lagna lord {l1} in Dusthana or conjoined malefic: physical felicity needs deliberate care.", "BPHS Vol. 1 Ch. 12 v.1")
    if _is_debil(l1) or _is_comb(l1) or SIGN_LORDS[s[l1]] in NATURAL_ENEMIES.get(l1, set()):
        add(1, "Challenging", "Health Vulnerability", f"Lagna lord {l1} debilitated/combust/enemy sign: susceptibility to ailments.", "BPHS Vol. 1 Ch. 12 v.2")
    if any(h[b] in (1, 4, 5, 7, 9, 10) for b in nat_bens):
        add(1, "Benefic", "Disease-Removing Shield", "Natural benefic(s) in Kendra/Trikona: all diseases tend to subside.", "BPHS Vol. 1 Ch. 12 v.2")
    if any(h[p] in (1, 4, 5, 7, 9, 10) for p in ("Mercury", "Jupiter", "Venus")):
        add(1, "Benefic", "Longevity & Royal Favor", "Mercury, Jupiter, or Venus in Kendra/Trikona: longevity, wealth, intelligence, honor.", "BPHS Vol. 1 Ch. 12 v.5")
    if (s[l1] % 3 == 0) and _aspected_by(h[l1], h, nat_bens - {l1}):
        add(1, "Benefic", "Movable-Sign Lagna Lord", f"Lagna lord {l1} in movable sign aspected by benefic: fame, wealth, pleasures.", "BPHS Vol. 1 Ch. 12 v.6")
    if any((h[p] == 1 and h["Moon"] == 1) or h[p] in (1, 4, 7, 10) for p in ("Mercury", "Jupiter", "Venus")):
        add(1, "Benefic", "Rajalakshana (Marks of Fortune)", "Mercury/Jupiter/Venus with Moon in Lagna or in Kendra: marks of royal fortune.", "BPHS Vol. 1 Ch. 12 v.7")
    if asc_sign in (0, 1, 4) and (h["Saturn"] == 1 or h["Mars"] == 1):
        add(1, "Neutral", "Nalaveshtita (Coiled Birth)", "Aries/Taurus/Leo Lagna with Saturn or Mars in Lagna: classical coiled-birth indicator.", "BPHS Vol. 1 Ch. 12 v.8")
    if s["Sun"] == s["Moon"] and _d9_s("Sun") is not None and _d9_s("Sun") == _d9_s("Moon"):
        add(1, "Challenging", "Nurtured by Three Mothers", "Sun and Moon in the same house and same Navamsa.", "BPHS Vol. 1 Ch. 12 v.10 & Ch. 16 v.10")

    # --- CH. 13: 2nd HOUSE (Dhana Bhava) ---
    l2, l11 = l[2], l[11]
    if h[l2] in (1, 2, 4, 5, 7, 9, 10):
        add(2, "Benefic", "Wealth Promotion", f"2nd lord {l2} in H{h[l2]} (H2/Kendra/Trikona): promotes wealth accumulation.", "BPHS Vol. 1 Ch. 13 v.1-2")
    if h[l2] in (6, 8, 12):
        add(2, "Challenging", "Wealth Decline & Eye Sensitivity", f"2nd lord {l2} in Dusthana H{h[l2]}: financial drain and eye/vision sensitivity.", "BPHS Vol. 1 Ch. 13 v.2 & v.12")
    if (h["Jupiter"] == 2 and l2 == "Jupiter") or s["Jupiter"] == s["Mars"]:
        add(2, "Benefic", "Jupiter-Mars / Own-2nd Wealth", "Jupiter as 2nd lord in H2, or Jupiter conjoined Mars: wealth accumulation.", "BPHS Vol. 1 Ch. 13 v.3")
    if (h[l2] == 11 and h[l11] == 2) or (s[l2] == s[l11] and h[l2] in (1, 4, 5, 7, 9, 10)):
        add(2, "Benefic", "2nd-11th Wealth Link", f"2nd lord ({l2}) and 11th lord ({l11}) exchange or conjoin in Kendra/Trikona: strong wealth.", "BPHS Vol. 1 Ch. 13 v.4")
    if h[l2] in (1, 4, 7, 10) and (((s[l11] - s[l2]) % 12) + 1 in (5, 9)):
        add(2, "Benefic", "Kendra-Trikona 2nd-11th Gain", f"2nd lord {l2} in Kendra with 11th lord {l11} in trine from it: financial gains.", "BPHS Vol. 1 Ch. 13 v.5")
    if h[l2] in (6, 8, 12) and h[l11] in (6, 8, 12) and any(h[m] == 2 for m in nat_mals):
        add(2, "Challenging", "Poverty Yoga", "2nd and 11th lords both in Dusthanas with malefic in H2: severe financial strain.", "BPHS Vol. 1 Ch. 13 v.6")
        if h["Mars"] == 11 and h["Rahu"] == 2:
            add(2, "Challenging", "Loss Through State Penalties", "2nd & 11th lords in Dusthanas with Mars in H11 & Rahu in H2: loss via fines/penalties.", "BPHS Vol. 1 Ch. 13 v.8")
    if _is_comb(l2) and _is_comb(l11):
        add(2, "Challenging", "Combust Wealth Lords", "Both 2nd and 11th lords combust: severe struggle for resources.", "BPHS Vol. 1 Ch. 13 v.7")
    if h["Jupiter"] == 11 and h["Venus"] == 2 and any(h[b] == 12 for b in nat_bens):
        add(2, "Benefic", "Charitable Expenses", "Jupiter in H11, Venus in H2, benefic in H12: expenditure on charitable/religious grounds.", "BPHS Vol. 1 Ch. 13 v.9")
    if _is_own(l2) or _is_exalt(l2):
        add(2, "Benefic", "Family Supporter & Fame", f"2nd lord {l2} in Own/Exalted sign: supports family, helps others, gains fame.", "BPHS Vol. 1 Ch. 13 v.10")
    if vaiseshikamsa and vaiseshikamsa.get(l2, {}).get("dasavarga", {}).get("count", 0) >= 6 and any(s[b] == s[l2] for b in (nat_bens - {l2})):
        add(2, "Benefic", "Effortless Wealth (Paravatamsa+)", f"2nd lord {l2} in Paravatamsa+ (6+ Dasavargas) with a benefic: effortless family prosperity.", "BPHS Vol. 1 Ch. 13 v.11")
    if any(h[m] == 2 for m in nat_mals) and any(s[m] == s[l2] for m in (nat_mals - {l2})):
        add(2, "Challenging", "Speech & Vata Affliction", "2nd house and 2nd lord both conjoined malefics: harsh/untruthful speech & windy ailments.", "BPHS Vol. 1 Ch. 13 v.13")

    # --- CH. 14: 3rd HOUSE (Sahaja Bhava) ---
    l3 = l[3]
    if any(h[b] == 3 for b in nat_bens) or _aspected_by(3, h, nat_bens):
        add(3, "Benefic", "Courage & Co-born Support", "3rd house conjoined or aspected by natural benefic(s): courage and supportive co-born.", "BPHS Vol. 1 Ch. 14 v.1")
    if (h[l3] == 3 and h["Mars"] == 3) or (3 in graha_drishti_houses(l3, h[l3]) and 3 in graha_drishti_houses("Mars", h["Mars"])):
        add(3, "Benefic", "3rd Lord + Mars Synergy", "3rd lord and Mars both occupy or aspect H3: strong co-born & valor.", "BPHS Vol. 1 Ch. 14 v.2")
    if h[l3] == 8 and h["Mars"] == 8:
        add(3, "Challenging", "Co-born Loss Indicator", "3rd lord and Mars together in H8: strain or loss concerning co-born.", "BPHS Vol. 1 Ch. 14 v.5")
    if h[l3] in (1, 4, 5, 7, 9, 10) or h["Mars"] in (1, 4, 5, 7, 9, 10):
        add(3, "Benefic", "Co-born Happiness", "3rd lord or Mars in Kendra/Trikona: happiness through co-born.", "BPHS Vol. 1 Ch. 14 v.6")
    for pl3, msg3 in (
        ("Sun", "Sun in H3: classical adversity/strain regarding elder co-born."),
        ("Saturn", "Saturn in H3: classical adversity/strain regarding younger co-born."),
        ("Mars", "Mars in H3: intense courage but classical strain for both elder and younger co-born."),
    ):
        if h[pl3] == 3:
            add(3, "Challenging", f"{pl3} in 3rd House", msg3, "BPHS Vol. 1 Ch. 14 v.14")

    # --- CH. 15: 4th HOUSE (Bandhu Bhava) ---
    l4, l10 = l[4], l[10]
    if (h[l4] == 4 or h[l1] == 4) and _aspected_by(4, h, nat_bens):
        add(4, "Benefic", "Full Housing Comforts", "4th occupied by 4th lord or Lagna lord and aspected by benefic: full home comforts.", "BPHS Vol. 1 Ch. 15 v.2")
    if _is_own(l4) or _is_exalt(l4) or (_d9_s(l4) in PLANET_OWN_SIGNS.get(l4, [])):
        add(4, "Benefic", "Lands, Vehicles & Music", f"4th lord {l4} in Own sign, Own Navamsa, or Exaltation: lands, conveyances, houses, music.", "BPHS Vol. 1 Ch. 15 v.3")
    if s[l4] == s[l10] and h[l4] in (1, 4, 5, 7, 9, 10):
        add(4, "Benefic", "Fine Mansions", f"4th lord ({l4}) conjoined 10th lord ({l10}) in Kendra/Trikona: fine residences.", "BPHS Vol. 1 Ch. 15 v.4")
    if h["Mercury"] == 1 and l4 in nat_bens and _aspected_by(h[l4], h, nat_bens - {l4}):
        add(4, "Benefic", "Honored by Relatives", "Mercury in H1 with benefic 4th lord aspected by benefic: respected by relatives.", "BPHS Vol. 1 Ch. 15 v.5")
    if any(h[b] == 4 for b in nat_bens) and _is_exalt(l4) and _is_strong("Moon"):
        add(4, "Benefic", "Long-Living Mother", "Benefic in H4, 4th lord exalted, strong Moon: maternal longevity.", "BPHS Vol. 1 Ch. 15 v.6")
    if h[l4] in (1, 4, 7, 10) and h["Venus"] in (1, 4, 7, 10) and _is_exalt("Mercury"):
        add(4, "Benefic", "Maternal Happiness", "4th lord and Venus in Kendras with exalted Mercury: mother's happiness.", "BPHS Vol. 1 Ch. 15 v.7")
    if ((asc_sign + 3) % 12) % 3 == 0 and s[l4] == s["Mars"] and h[l4] in (6, 12):
        add(4, "Challenging", "Speech Impediment Indicator", "Movable 4th sign with 4th lord and Mars together in H6 or H12 (Sanskrit v.9).", "BPHS Vol. 1 Ch. 15 v.9")
    if h[l11] == 4 and h[l4] == 11:
        add(4, "Benefic", "Conveyance Acquisition (Age ~12)", "4th and 11th lords in mutual exchange: early acquisition of vehicles/comforts.", "BPHS Vol. 1 Ch. 15 v.13")

    # --- CH. 16: 5th HOUSE (Putra Bhava) ---
    l5, l9 = l[5], l[9]
    if h[l1] in (1, 4, 5, 7, 9, 10) and h[l5] in (1, 4, 5, 7, 9, 10) and (_is_own(l1) or _is_own(l5) or s[l1] == s[l5]):
        add(5, "Benefic", "Progenic Happiness", "Lagna and 5th lords well-placed in Kendras/Trikonas: happiness through children.", "BPHS Vol. 1 Ch. 16 v.1-2")
    if h[l5] in (6, 8, 12) or _is_comb(l5):
        add(5, "Challenging", "Progeny Delay / Difficulty", f"5th lord {l5} in Dusthana H{h[l5]} or combust: delays or difficulty regarding progeny.", "BPHS Vol. 1 Ch. 16 v.2-3 & v.8")
    if h[l5] == 6 and s[l1] == s["Mars"]:
        add(5, "Challenging", "First-Child Vulnerability", "5th lord in H6 with Lagna lord conjoined Mars.", "BPHS Vol. 1 Ch. 16 v.4")
    if _is_debil(l5) and h["Mercury"] == 5 and (h["Ketu"] == 5 or h["Saturn"] == 5):
        add(5, "Challenging", "Single-Child / Difficult Progeny", "Debilitated 5th lord with Mercury and Ketu/Saturn in H5.", "BPHS Vol. 1 Ch. 16 v.5-7")
    if l5 in ("Mercury", "Saturn") and (h["Saturn"] == 5 or 5 in graha_drishti_houses("Saturn", h["Saturn"])):
        add(5, "Neutral", "Adoption Indicator (check Mandi)", "5th sign owned by Mercury/Saturn influenced by Saturn (verify Mandi/Gulika aspect).", "BPHS Vol. 1 Ch. 16 v.9")
    if _is_strong(l5) and all(5 in graha_drishti_houses(p, h[p]) or h[p] == 5 for p in ("Mercury", "Jupiter", "Venus")):
        add(5, "Benefic", "Many Children", "Strong 5th lord with Mercury, Jupiter, and Venus aspecting/occupying H5.", "BPHS Vol. 1 Ch. 16 v.12")
    if s[l5] == s["Moon"] or (vargas and SIGN_LORDS[vargas["D-3"]["planets"][l5]] == "Moon"):
        add(5, "Neutral", "Daughter Indication", f"5th lord {l5} conjoined Moon or in Moon's Drekkana: inclination toward daughters.", "BPHS Vol. 1 Ch. 16 v.13")
    if _is_exalt(l5) or h[l5] in (2, 5, 9) or s[l5] == s["Jupiter"] or h[l5] in graha_drishti_houses("Jupiter", h["Jupiter"]):
        add(5, "Benefic", "Assured Progeny", f"5th lord {l5} exalted, in H2/5/9, or linked with Jupiter: ensures progeny.", "BPHS Vol. 1 Ch. 16 v.16")
    if h["Jupiter"] == 5 and s[l5] == s["Venus"]:
        add(5, "Benefic", "Child Timing (~32/33)", "Jupiter in H5 with 5th lord conjoined Venus: progeny around 32nd/33rd year.", "BPHS Vol. 1 Ch. 16 v.18")
    if h[l5] in (1, 4, 7, 10) and s[l5] == s["Jupiter"]:
        add(5, "Benefic", "Child Timing (~30/36)", "5th lord in Kendra with Jupiter: progeny around 30th/36th year.", "BPHS Vol. 1 Ch. 16 v.19")
    if h["Rahu"] == 5 and _is_debil("Jupiter") and any(s[m] == s[l5] for m in (nat_mals - {l5})):
        add(5, "Challenging", "Progeny Strain (~32)", "Rahu in H5, 5th lord with malefic, Jupiter debilitated.", "BPHS Vol. 1 Ch. 16 v.21")

    # --- CH. 17: 6th HOUSE (Ari Bhava) ---
    l6, l8, l12 = l[6], l[8], l[12]
    if h[l6] in (1, 6, 8):
        add(6, "Challenging", "Ulcers / Body Bruises", f"6th lord {l6} in H{h[l6]} (H1/H6/H8): tendency to bruises/ulcers on limb of 6th sign ({SIGNS[(asc_sign+5)%12]}).", "BPHS Vol. 1 Ch. 17 v.2")
    if s[l1] in (0, 2, 5, 7) and h[l1] in graha_drishti_houses("Mercury", h["Mercury"]):
        add(6, "Challenging", "Facial Ailment Sensitivity", f"Lagna lord {l1} in Mars/Mercury sign aspected by Mercury: facial ailment sensitivity.", "BPHS Vol. 1 Ch. 17 v.6")
    if h[l6] == 1 and h[l8] == 1:
        add(6, "Challenging", "6th & 8th Lords in Lagna", "6th and 8th lords occupying H1: susceptibility to specific planetary ailments (unless Jupiter joins).", "BPHS Vol. 1 Ch. 17 v.9-12")
    if s["Saturn"] == s["Rahu"] and any(h[m] == 6 for m in nat_mals) and any(s[m] == s[l6] for m in (nat_mals - {l6})):
        add(6, "Challenging", "Chronic Health Vigilance", "Saturn-Rahu conjunction with malefic affliction to H6 and 6th lord.", "BPHS Vol. 1 Ch. 17 v.13")
    if h[l6] == 12 and h[l12] == 6:
        add(6, "Challenging", "6th-12th Exchange Health Check", "6th and 12th lords in exchange: abdominal/spleenary vigilance around age 29-30.", "BPHS Vol. 1 Ch. 17 v.17")
    if h[l11] == 6 and h[l6] == 11:
        add(6, "Challenging", "Loss Through Enemies (~31)", "11th and 6th lords in exchange: financial drain via rivals around 31st year.", "BPHS Vol. 1 Ch. 17 v.26")

    # --- CH. 18: 7th HOUSE (Yuvati Bhava) ---
    l7 = l[7]
    if _is_own(l7) or _is_exalt(l7):
        add(7, "Benefic", "Full Marital Happiness", f"7th lord {l7} in Own or Exalted sign: full marital felicity.", "BPHS Vol. 1 Ch. 18 v.1")
    if h[l7] in (6, 8, 12) and not (_is_own(l7) or _is_exalt(l7)):
        add(7, "Challenging", "Spouse Health Strain", f"7th lord {l7} in Dusthana H{h[l7]} (not own/exalt): spouse health sensitivity.", "BPHS Vol. 1 Ch. 18 v.2 & v.17")
    if h["Venus"] == 7:
        add(7, "Neutral", "Venus in 7th (Strong Passion)", "Venus in H7: strong romantic/sensual drive.", "BPHS Vol. 1 Ch. 18 v.3")
    if _is_strong(l7) and (any(s[b] == s[l7] for b in (nat_bens - {l7})) or _aspected_by(h[l7], h, nat_bens - {l7})):
        add(7, "Benefic", "Wealthy, Honorable & Fortunate via Marriage", f"Strong 7th lord {l7} conjoined/aspected by benefic.", "BPHS Vol. 1 Ch. 18 v.4")
    if _is_debil(l7) or _is_comb(l7) or SIGN_LORDS[s[l7]] in NATURAL_ENEMIES.get(l7, set()):
        add(7, "Challenging", "Afflicted 7th Lord", f"7th lord {l7} debilitated/combust/enemy sign: delays, spouse health sensitivity, or marital strain.", "BPHS Vol. 1 Ch. 18 v.5")
    if _is_exalt(l7) and h[l1] == 7 and _is_strong(l1) and any(h[b] == 7 for b in nat_bens):
        add(7, "Benefic", "Virtuous Spouse & Expanding Lineage", "Exalted 7th lord with strong Lagna lord & benefic in H7.", "BPHS Vol. 1 Ch. 18 v.14-15")
    if h["Moon"] == 7 and h[l7] == 12 and not _is_strong("Venus"):
        add(7, "Challenging", "Lack of Conjugal Felicity", "Moon in H7, 7th lord in H12, weak Venus.", "BPHS Vol. 1 Ch. 18 v.18")
    if h["Mars"] == 6 and h["Rahu"] == 7 and h["Saturn"] == 8:
        add(7, "Challenging", "Severe Marital Longevity Warning", "Mars in H6, Rahu in H7, Saturn in H8.", "BPHS Vol. 1 Ch. 18 v.42")

    # --- CH. 19: 8th HOUSE (Randhra Bhava) ---
    if h[l8] in (1, 4, 7, 10):
        if _is_strong(l1):
            add(8, "Benefic", "Long Life (8th Lord in Kendra)", f"8th lord {l8} in Kendra H{h[l8]} with strong Lagna lord {l1}: supports long life.", "BPHS Vol. 1 Ch. 19 v.1")
        else:
            add(8, "Challenging", "Weak Lagna Lord Counter-Check", f"8th lord {l8} in Kendra while Lagna lord {l1} is weak (v.8 caution).", "BPHS Vol. 1 Ch. 19 v.8")
    if h[l8] == 8 and (h[l1] == 8 or any(h[m] == 8 for m in (nat_mals - {l8}))):
        add(8, "Challenging", "Afflicted 8th House Longevity Check", "8th lord in H8 conjoined Lagna lord or malefic.", "BPHS Vol. 1 Ch. 19 v.2")
    if h[l6] == 12 or (h[l6] == 6 and h[l12] == 12) or (h[l6] == 1 and h[l12] == 8):
        add(8, "Benefic", "Long-Life Dusthana Configuration", "6th lord in H12, or 6th/12th in own houses, or 6th in H1 & 12th in H8: supports longevity.", "BPHS Vol. 1 Ch. 19 v.4")
    if all(h[p] in (1, 4, 5, 7, 9, 10, 11) for p in (l1, l8, l10, "Saturn")):
        add(8, "Benefic", "Four-Pillar Longevity Yoga", "Lords of H1, H8, H10 and Saturn all placed in Kendras/Trikonas/H11: long life.", "BPHS Vol. 1 Ch. 19 v.6")
    if _is_exalt(l1) and h["Moon"] == 11 and h["Jupiter"] == 8:
        add(8, "Benefic", "Assured Long Life", "Exalted Lagna lord, Moon in H11, Jupiter in H8: long life.", "BPHS Vol. 1 Ch. 19 v.14")

    # --- CH. 20: 9th HOUSE (Dharma Bhava) ---
    if h[l9] == 9 and _is_strong(l9):
        add(9, "Benefic", "Strong 9th Lord in 9th", f"Strong 9th lord {l9} in H9: fortunate and prosperous.", "BPHS Vol. 1 Ch. 20 v.1")
    if h["Jupiter"] == 9 and h[l9] in (1, 4, 7, 10) and _is_strong(l1):
        add(9, "Benefic", "Abundant Fortune", "Jupiter in H9, 9th lord in Kendra, strong Lagna lord: great fortune.", "BPHS Vol. 1 Ch. 20 v.2 & v.27")
    if _is_strong(l9) and h["Venus"] == 9 and h["Jupiter"] in (1, 4, 7, 10):
        add(9, "Benefic", "Fortunate Father", "Strong 9th lord, Venus in H9, Jupiter in Kendra: prosperous father.", "BPHS Vol. 1 Ch. 20 v.3")
    if _is_debil(l9) and h["Mars"] in (10, 12):
        add(9, "Challenging", "Paternal Financial Strain", "9th lord debilitated with Mars in H10 or H12 (2nd/4th from 9th).", "BPHS Vol. 1 Ch. 20 v.4")
    if h[l9] in (1, 4, 7, 10) and h[l9] in graha_drishti_houses("Jupiter", h["Jupiter"]):
        add(9, "Benefic", "High Status of Father", f"9th lord {l9} in Kendra aspected by Jupiter: father of royal/high status.", "BPHS Vol. 1 Ch. 20 v.6")
    if h[l9] == 10 and h[l10] == 9:
        add(9, "Benefic", "Dharma-Karma Exchange (Wealthy Father)", "9th and 10th lords in mutual exchange: wealthy, famous father & rise.", "BPHS Vol. 1 Ch. 20 v.7")
    if h[l9] == 2 and h[l2] == 9:
        add(9, "Benefic", "Fortunes After Age 32", "9th and 2nd lords in exchange: fortunes, conveyances, fame after 32nd year.", "BPHS Vol. 1 Ch. 20 v.10")
    if h[l1] == 9 and s[l1] == s[l6]:
        add(9, "Challenging", "Friction With Father", "Lagna lord in H9 conjoined 6th lord: mutual tension with father.", "BPHS Vol. 1 Ch. 20 v.11")
    if h[l1] == 9 and h[l9] == 1 and h["Jupiter"] == 7:
        add(9, "Benefic", "Wealth & Conveyances", "1st and 9th lords in exchange with Jupiter in H7.", "BPHS Vol. 1 Ch. 20 v.29")

    # --- CH. 21: 10th HOUSE (Karma Bhava) ---
    if _is_strong(l10) and (_is_exalt(l10) or _is_own(l10) or _d9_s(l10) in PLANET_OWN_SIGNS.get(l10, [])):
        add(10, "Benefic", "Fame, Good Deeds & Paternal Happiness", f"Strong 10th lord {l10} in Exaltation/Own Rasi/Own Navamsa.", "BPHS Vol. 1 Ch. 21 v.2")
    if not _is_strong(l10):
        add(10, "Challenging", "Career Obstructions", f"10th lord {l10} below strength threshold: periodic obstructions in work.", "BPHS Vol. 1 Ch. 21 v.3")
    if h["Rahu"] in (1, 4, 5, 7, 9, 10):
        add(10, "Benefic", "Meritorious Rituals / Endeavors", f"Rahu in Kendra/Trikona (H{h['Rahu']}): performs great meritorious deeds/sacrifices.", "BPHS Vol. 1 Ch. 21 v.3")
    if h[l10] == 8 and s[l10] == s["Rahu"]:
        add(10, "Challenging", "Career & Reputation Strain", "10th lord in H8 conjoined Rahu: reputational/professional friction.", "BPHS Vol. 1 Ch. 21 v.6")
    if (h[l11] == 10 and h[l10] == 1) or (s[l10] == s[l11] and h[l10] in (1, 4, 7, 10)):
        add(10, "Benefic", "Happy & Prosperous Career", "10th and 11th lords linked in Lagna/H10 or conjoined in Kendra.", "BPHS Vol. 1 Ch. 21 v.9")
    if s["Jupiter"] == 11 and s["Venus"] == 11 and _is_strong(l1) and _is_exalt("Moon"):
        add(10, "Benefic", "Supreme Knowledge & Wealth", "Jupiter & Venus in Pisces with strong Lagna lord and exalted Moon.", "BPHS Vol. 1 Ch. 21 v.12")
    if _is_exalt(l10) and h[l10] in (1, 4, 5, 7, 9, 10) and (s[l10] == s["Jupiter"] or h[l10] in graha_drishti_houses("Jupiter", h["Jupiter"])):
        add(10, "Benefic", "Worthy Deeds & High Career", "Exalted 10th lord in Kendra/Trikona linked with Jupiter.", "BPHS Vol. 1 Ch. 21 v.14")
    if h[l10] == 1 and s[l10] == s[l1] and h["Moon"] in (1, 4, 5, 7, 9, 10):
        add(10, "Benefic", "Virtuous Deeds", "10th lord with Lagna lord in H1 and Moon in Kendra/Trikona.", "BPHS Vol. 1 Ch. 21 v.15")
    if _is_debil(l10) and any(h[m] == 10 for m in nat_mals) and any(h[m] == 7 for m in nat_mals):
        add(10, "Challenging", "Career Obstructions", "10th lord debilitated with malefics in H10 and H7 (10th from 10th).", "BPHS Vol. 1 Ch. 21 v.18")
    if (h["Moon"] == 10 and h[l10] in (2, 6, 10) and h[l1] in (1, 4, 7, 10)) or (h[l11] == 10 and _is_strong(l10) and h[l10] in graha_drishti_houses("Jupiter", h["Jupiter"])) or (h[l10] == 9 and h[l1] == 10 and h["Moon"] == 5):
        add(10, "Benefic", "Combination for Fame", "Classical BPHS Ch. 21 fame yoga triggered via H10/H11/Moon/Jupiter.", "BPHS Vol. 1 Ch. 21 v.19-21")

    # --- CH. 22: 11th HOUSE (Labha Bhava) ---
    if h[l11] in (1, 4, 5, 7, 9, 10, 11) or _is_exalt(l11):
        add(11, "Benefic", "Abundant Gains", f"11th lord {l11} in H11/Kendra/Trikona or exalted (even if combust — v.2): many gains.", "BPHS Vol. 1 Ch. 22 v.2")
    if h[l11] == 2 and h[l2] in (1, 4, 7, 10) and s[l2] == s["Jupiter"]:
        add(11, "Benefic", "Great Financial Gains", "11th lord in H2 with 2nd lord conjoined Jupiter in Kendra.", "BPHS Vol. 1 Ch. 22 v.3")
    if h[l11] == 3 and any(h[b] == 11 for b in nat_bens):
        add(11, "Benefic", "Major Gains (Age ~36)", "11th lord in H3 with benefic in H11 (2000 Nishkas in 36th year).", "BPHS Vol. 1 Ch. 22 v.4")
    if h["Jupiter"] == 11 and h["Moon"] == 2 and h["Venus"] == 9:
        add(11, "Benefic", "High Opulence (6000 Nishkas)", "Jupiter in H11, Moon in H2, Venus in H9.", "BPHS Vol. 1 Ch. 22 v.6")
    if h["Jupiter"] == 9 and h["Mercury"] == 9 and h["Moon"] == 9:
        add(11, "Benefic", "Wealth, Jewels & Fortune", "Jupiter, Mercury, and Moon in H9 (11th from 11th).", "BPHS Vol. 1 Ch. 22 v.7")
    if h[l11] == 1 and h[l1] == 11:
        add(11, "Benefic", "Major Gains (Age ~33)", "1st and 11th lords in exchange (1000 Nishkas in 33rd year).", "BPHS Vol. 1 Ch. 22 v.8")
    if h[l11] == 3 and h[l3] == 11:
        add(11, "Benefic", "Wealth Through Co-born", "3rd and 11th lords in exchange.", "BPHS Vol. 1 Ch. 22 v.10")
    if (_is_debil(l11) or _is_comb(l11) or h[l11] in (6, 8, 12)) and any(s[m] == s[l11] for m in (nat_mals - {l11})):
        add(11, "Challenging", "Blocked Gains", f"11th lord {l11} debilitated/combust/Dusthana with malefic: heavy effort for modest gains.", "BPHS Vol. 1 Ch. 22 v.11")

    # --- CH. 23: 12th HOUSE (Vyaya Bhava) ---
    if any(h[b] == 12 for b in nat_bens) or _is_own(l12) or _is_exalt(l12) or any(s[b] == s[l12] for b in (nat_bens - {l12})):
        add(12, "Benefic", "Expenses on Good Accounts", "Benefic in H12 or 12th lord dignified/with benefic: charitable & productive spending.", "BPHS Vol. 1 Ch. 23 v.1")
    if l12 == "Moon" and (_is_exalt("Moon") or _is_own("Moon") or h["Moon"] in (5, 9, 11)):
        add(12, "Benefic", "Luxurious Home & Learning (Moon 12th Lord)", "Moon as 12th lord dignified or in H5/H9/H11: comforts, learning, elegance.", "BPHS Vol. 1 Ch. 23 v.2-4")
    if h[l12] in (6, 8):
        add(12, "Challenging", "Expense Strain", f"12th lord {l12} in H{h[l12]}: heavy expenses and reduced marital/general comfort.", "BPHS Vol. 1 Ch. 23 v.5")
    if any(h[b] == 12 for b in nat_bens) and (_is_exalt(l12) or any(s[b] == s[l12] for b in (nat_bens - {l12})) or _aspected_by(h[l12], h, nat_bens - {l12})):
        add(12, "Benefic", "Moksha (Spiritual Liberation)", "Benefic in H12 with dignified/benefic-supported 12th lord: spiritual liberation.", "BPHS Vol. 1 Ch. 23 v.10")
    if any(h[m] == 12 for m in nat_mals) and any(s[m] == s[l12] for m in (nat_mals - {l12})) and _aspected_by(12, h, nat_mals):
        add(12, "Challenging", "Foreign Wandering", "Malefic affliction on H12 and 12th lord: wandering away from homeland.", "BPHS Vol. 1 Ch. 23 v.11")
    if any(h[b] == 12 for b in nat_bens) and (l12 in nat_bens or any(s[b] == s[l12] for b in (nat_bens - {l12}))) and _aspected_by(12, h, nat_bens):
        add(12, "Benefic", "Settled in Homeland", "Benefic support on H12 and 12th lord: flourishes in own country.", "BPHS Vol. 1 Ch. 23 v.12")
    if (h["Saturn"] == 12 or h["Mars"] == 12) and not _aspected_by(12, h, nat_bens):
        add(12, "Challenging", "Questionable Earnings Caution", "Saturn or Mars in H12 without benefic aspect: guard ethics in earnings.", "BPHS Vol. 1 Ch. 23 v.13")
    if h[l1] == 12 and h[l12] == 1 and s[l12] == s["Venus"]:
        add(12, "Benefic", "Religious Expenditure", "1st and 12th lords in exchange with Venus in Lagna: religious spending.", "BPHS Vol. 1 Ch. 23 v.14")

    # Ch. 23 v.8: Visible half (Explicit) vs Invisible half (Secret/Unmanifest)
    visible_planets = [p for p in PLANETS_9 if _is_in_visible_half(planets[p]["longitude"], asc_lon)]
    invisible_planets = [p for p in PLANETS_9 if p not in visible_planets]

    return {
        "by_house": by_house,
        "hemisphere_manifestness": {
            "visible_explicit": visible_planets,
            "invisible_secret": invisible_planets,
            "source": "BPHS Vol. 1 Ch. 23 v.8 (p. 187)",
        },
    }
