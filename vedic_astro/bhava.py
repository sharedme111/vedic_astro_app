"""
Bhava Chalit (Equal & Sripati Porphyry House Cusps) and Bhava Bala (BPHS Vol. 1 Ch. 27 v.26-31).
"""

from .constants import SIGNS, SIGN_LORDS, PLANETS_7, PLANETS_9
from .ephemeris import norm360, sign_dms_str
from .strengths import _parasari_drishti_virupas


def _sign_digbala_peak_house(sign_idx: int, deg_in_sign: float) -> int:
    if sign_idx in (2, 5, 6, 10) or (sign_idx == 8 and deg_in_sign < 15.0):
        return 1   # Nara (Human)
    if sign_idx in (3, 11) or (sign_idx == 9 and deg_in_sign >= 15.0):
        return 4   # Jalachara (Watery)
    if sign_idx == 7:
        return 7   # Keeta (Insect)
    return 10      # Chatushpada (Quadruped)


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


def compute_bhava_bala(bhava_chalit: dict, planets: dict, shadbala: dict, drig_school: str = "bphs") -> list:
    moon_sun_diff = norm360(planets["Moon"]["longitude"] - planets["Sun"]["longitude"])
    moon_is_ben = moon_sun_diff < 180.0
    merc_s = planets["Mercury"]["sign_index"]
    merc_comp = [q for q in PLANETS_9 if q != "Mercury" and planets[q]["sign_index"] == merc_s]
    nat_mals = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    merc_is_ben = not (merc_comp and all(q in nat_mals for q in merc_comp))
    benefics = {"Jupiter", "Venus"} | ({"Moon"} if moon_is_ben else set()) | ({"Mercury"} if merc_is_ben else set())
    use_std = (drig_school or "bphs").strip().lower() in ("standard", "astrosage", "raman")

    rows = []
    for c in bhava_chalit["cusps"]:
        h, m_lon, s_idx = c["house"], c["madhya_lon"], c["madhya_sign_index"]
        lord = SIGN_LORDS[s_idx]
        adhipati_bala = shadbala[lord]["total_virupas"]
        peak_h = _sign_digbala_peak_house(s_idx, m_lon % 30.0)
        zero_h = ((peak_h + 5) % 12) + 1
        dist_h = min((h - zero_h) % 12, (zero_h - h) % 12)
        dig_bala = dist_h * 10.0

        drishti_bala = 0.0
        for p in PLANETS_7:
            asp = _parasari_drishti_virupas(p, norm360(m_lon - planets[p]["longitude"]))
            if p in benefics:
                drishti_bala += (0.25 if use_std else (1.0 if p in ("Jupiter", "Mercury") else 0.25)) * asp
            else:
                drishti_bala -= 0.25 * asp

        total_v = adhipati_bala + dig_bala + drishti_bala
        rows.append({
            "house": h, "sign": SIGNS[s_idx], "lord": lord,
            "bhavadhipati_bala": round(adhipati_bala, 2),
            "bhava_digbala": round(dig_bala, 2),
            "bhava_drishti_bala": round(drishti_bala, 2),
            "total_virupas": round(total_v, 2),
            "total_rupas": round(total_v / 60.0, 2),
            "rank": 0,
        })
    for rk, idx in enumerate(sorted(range(12), key=lambda i: rows[i]["total_virupas"], reverse=True), 1):
        rows[idx]["rank"] = rk
    return rows
