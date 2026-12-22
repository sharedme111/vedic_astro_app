"""
Bhava Chalit (Equal & Sripati Porphyry House Cusps) and Exact Bhava Bala
per BPHS Vol. 1 Ch. 27 v.26-31 (p. 285):
  - Exact continuous Bhava Digbala with Cancer & Scorpio grouped together (deduct Ascendant -> peak H7)
  - Bhavadhipati Bala (lord's Shadbala)
  - Bhava Drishti Bala (benefic/malefic aspects on Bhava Madhya)
  - BPHS v.30 Occupancy Bonus (+60V Jupiter/Mercury, -60V Saturn/Mars/Sun) & v.31 Day/Night Rising Bonus (+15V)
"""

from .constants import SIGNS, SIGN_LORDS, SIGN_RISING, PLANETS_7, PLANETS_9
from .ephemeris import norm360, norm180, sign_dms_str
from .strengths import _parasari_drishti_virupas


def _zero_cusp_index_bphs27(sign_idx: int, deg_in_sign: float) -> int:
    """
    Return 0-based zero-strength cusp index (0=H1 Asc, 3=H4 IC, 6=H7 Dsc, 9=H10 MC)
    verbatim from BPHS Vol. 1 Ch. 27 v.26-29 (p. 285):
      - Gemini(2), Virgo(5), Libra(6), Aquarius(10), 1st half Sagittarius(8) -> deduct 7th (idx 6) -> peak H1
      - Aries(0), Taurus(1), Leo(4), 2nd half Sagittarius(8), 1st half Capricorn(9) -> deduct 4th (idx 3) -> peak H10
      - Cancer(3) and Scorpio(7) -> deduct 1st/Ascendant (idx 0) -> peak H7
      - 2nd half Capricorn(9) and Pisces(11) -> deduct 10th/MC (idx 9) -> peak H4
    """
    if sign_idx in (2, 5, 6, 10) or (sign_idx == 8 and deg_in_sign < 15.0):
        return 6   # Deduct 7th (Descendant)
    if sign_idx in (0, 1, 4) or (sign_idx == 8 and deg_in_sign >= 15.0) or (sign_idx == 9 and deg_in_sign < 15.0):
        return 3   # Deduct 4th (Nadir / IC)
    if sign_idx in (3, 7):
        return 0   # Deduct 1st (Ascendant)
    return 9       # Deduct 10th (Midheaven / MC): 2nd half Capricorn & Pisces


def compute_bhava_chalit(asc_lon: float, mc_lon: float, planets: dict, system: str = "sripati") -> dict:
    asc = norm360(asc_lon)
    mc = norm360(mc_lon)
    dsc = norm360(asc + 180.0)
    ic = norm360(mc + 180.0)

    sys_key = (system or "sripati").strip().lower()
    if sys_key == "equal":
        madhyas = [norm360(asc + i * 30.0) for i in range(12)]
    else:
        q1 = norm360(ic - asc) / 3.0
        q2 = norm360(dsc - ic) / 3.0
        q3 = norm360(mc - dsc) / 3.0
        q4 = norm360(asc - mc) / 3.0
        madhyas = [
            asc, norm360(asc + q1), norm360(asc + 2 * q1),
            ic, norm360(ic + q2), norm360(ic + 2 * q2),
            dsc, norm360(dsc + q3), norm360(dsc + 2 * q3),
            mc, norm360(mc + q4), norm360(mc + 2 * q4),
        ]

    sandhis = []
    for i in range(12):
        prev_m = madhyas[(i - 1) % 12]
        cur_m = madhyas[i]
        sandhis.append(norm360(prev_m + norm360(cur_m - prev_m) / 2.0))

    cusps = []
    for i in range(12):
        m_lon, s_lon = madhyas[i], sandhis[i]
        cusps.append({
            "house": i + 1,
            "sandhi_lon": round(s_lon, 4),
            "sandhi_sign": SIGNS[int(s_lon // 30)],
            "sandhi_formatted": sign_dms_str(s_lon),
            "madhya_lon": round(m_lon, 4),
            "madhya_sign": SIGNS[int(m_lon // 30)],
            "madhya_sign_index": int(m_lon // 30),
            "madhya_formatted": sign_dms_str(m_lon),
        })

    asc_sign = int(asc // 30)
    planet_bhava, shifted = {}, []
    for p in PLANETS_9:
        plon = norm360(planets[p]["longitude"])
        rasi_h = ((planets[p]["sign_index"] - asc_sign) % 12) + 1
        chalit_h = rasi_h
        for i in range(12):
            st, en = sandhis[i], sandhis[(i + 1) % 12]
            if (st < en and st <= plon < en) or (st > en and (plon >= st or plon < en)):
                chalit_h = i + 1
                break
        planet_bhava[p] = {"rasi_house": rasi_h, "chalit_house": chalit_h, "shifted": (chalit_h != rasi_h)}
        if chalit_h != rasi_h:
            shifted.append({"planet": p, "from_house": rasi_h, "to_house": chalit_h})

    return {
        "system": "Sripati (Porphyry)" if sys_key != "equal" else "Equal Mid-Cusp",
        "cusps": cusps,
        "planet_houses": planet_bhava,
        "shifted_planets": shifted,
    }


def compute_bhava_bala(
    bhava_chalit: dict,
    planets: dict,
    shadbala: dict,
    drig_school: str = "bphs",
    is_day_birth: bool = True,
) -> list:
    """
    Compute exact BPHS Vol. 1 Ch. 27 v.26-31 Bhava Bala for Houses 1..12:
      - Bhavadhipati Bala (lord's Shadbala)
      - Continuous Bhava Digbala = |bhava_madhya - zero_cusp_lon| / 3.0 (0..60V)
      - Bhava Drishti Bala (benefic/malefic aspects on Bhava Madhya)
      - Occupancy & Rising-Mode note (BPHS v.30-31: +60V Me/Ju, -60V Sa/Ma/Su, +15V rising match)
    """
    moon_sun_diff = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    moon_is_ben = moon_sun_diff < 180.0
    merc_s = planets["Mercury"]["sign_index"]
    merc_comp = [q for q in PLANETS_9 if q != "Mercury" and planets[q]["sign_index"] == merc_s]
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    merc_is_ben = not (merc_comp and all(q in nat_mals for q in merc_comp))
    benefics = {"Jupiter", "Venus"} | ({"Moon"} if moon_is_ben else set()) | ({"Mercury"} if merc_is_ben else set())
    use_std = (drig_school or "bphs").strip().lower() in ("standard", "astrosage", "raman")

    cusps = bhava_chalit["cusps"]
    ph_map = bhava_chalit["planet_houses"]
    rows = []

    for c in cusps:
        h, m_lon, s_idx = c["house"], c["madhya_lon"], c["madhya_sign_index"]
        lord = SIGN_LORDS[s_idx]
        adhipati_bala = shadbala[lord]["total_virupas"]

        # Exact continuous longitudinal Bhava Digbala (BPHS Ch. 27 v.26-29)
        zero_idx = _zero_cusp_index_bphs27(s_idx, m_lon % 30.0)
        zero_lon = cusps[zero_idx]["madhya_lon"]
        dig_bala = abs(norm180(m_lon - zero_lon)) / 3.0

        # Bhava Drishti Bala
        drishti_bala = 0.0
        for p in PLANETS_7:
            asp = _parasari_drishti_virupas(p, norm360(m_lon - planets[p]["longitude"]))
            if p in benefics:
                drishti_bala += (0.25 if use_std else (1.0 if p in ("Jupiter", "Mercury") else 0.25)) * asp
            else:
                drishti_bala -= 0.25 * asp

        # BPHS Ch. 27 v.30-31 Occupancy & Day/Night Rising bonus
        occupants = [p for p in PLANETS_7 if ph_map[p]["chalit_house"] == h]
        occ_bonus = 0.0
        for op in occupants:
            if op in ("Jupiter", "Mercury"):
                occ_bonus += 60.0
            elif op in ("Saturn", "Mars", "Sun"):
                occ_bonus -= 60.0
        rising_mode = SIGN_RISING[s_idx]
        rising_bonus = 15.0 if ((is_day_birth and rising_mode == "Seershodaya") or ((not is_day_birth) and rising_mode == "Prishtodaya")) else 0.0

        total_v = adhipati_bala + dig_bala + drishti_bala
        total_with_occ = total_v + occ_bonus + rising_bonus
        rows.append({
            "house": h, "sign": SIGNS[s_idx], "lord": lord,
            "bhavadhipati_bala": round(adhipati_bala, 2),
            "bhava_digbala": round(dig_bala, 2),
            "bhava_drishti_bala": round(drishti_bala, 2),
            "bphs_occ_rising_bonus": round(occ_bonus + rising_bonus, 2),
            "total_virupas": round(total_v, 2),
            "total_rupas": round(total_v / 60.0, 2),
            "total_bphs_full_rupas": round(total_with_occ / 60.0, 2),
            "rank": 0,
        })

    for rk, idx in enumerate(sorted(range(12), key=lambda i: rows[idx if False else i]["total_virupas"], reverse=True), 1):
        rows[idx]["rank"] = rk
    return rows
