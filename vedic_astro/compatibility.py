"""
Avakhada Chakra, Tara Chakra, and 36-Point Ashtakoota Marriage Compatibility (Kuta Matching).
Based on B.V. Raman's How to Judge a Horoscope Vol. 2 (Ch. XI), Muhurta Chintamani,
and classical Jyotish Panchanga tables.
"""

from .constants import SIGNS, SIGN_LORDS, NAKSHATRAS, NATURAL_FRIENDS, NATURAL_ENEMIES
from .ephemeris import norm360

# 27 Nakshatra attributes: (Yoni, Yoni_Gender, Gana, Nadi, Paya_Type, 4 Pada Syllables)
NAKSHATRA_AVAKHADA = [
    ("Horse",     "M", "Deva",      "Adi",    "Gold",   ("Chu", "Che", "Cho", "La")),
    ("Elephant",  "M", "Manushya",  "Madhya", "Gold",   ("Li", "Lu", "Le", "Lo")),
    ("Sheep",     "F", "Rakshasa",  "Antya",  "Silver", ("A", "I", "U", "E")),
    ("Serpent",   "M", "Manushya",  "Antya",  "Copper", ("O", "Va", "Vi", "Vu")),
    ("Serpent",   "F", "Deva",      "Madhya", "Copper", ("Ve", "Vo", "Ka", "Ki")),
    ("Dog",       "F", "Manushya",  "Adi",    "Silver", ("Ku", "Gha", "Ng", "Chha")),
    ("Cat",       "F", "Deva",      "Adi",    "Copper", ("Ke", "Ko", "Ha", "Hi")),
    ("Sheep",     "M", "Deva",      "Madhya", "Silver", ("Hu", "He", "Ho", "Da")),
    ("Cat",       "M", "Rakshasa",  "Antya",  "Iron",   ("Di", "Du", "De", "Do")),
    ("Rat",       "M", "Rakshasa",  "Antya",  "Iron",   ("Ma", "Mi", "Mu", "Me")),
    ("Rat",       "F", "Manushya",  "Madhya", "Copper", ("Mo", "Ta", "Ti", "Tu")),
    ("Cow",       "M", "Manushya",  "Adi",    "Copper", ("Te", "To", "Pa", "Pi")),
    ("Buffalo",   "F", "Deva",      "Adi",    "Silver", ("Pu", "Sha", "Na", "Tha")),
    ("Tiger",     "F", "Rakshasa",  "Madhya", "Copper", ("Pe", "Po", "Ra", "Ri")),
    ("Buffalo",   "M", "Deva",      "Antya",  "Silver", ("Ru", "Re", "Ro", "Ta")),
    ("Tiger",     "M", "Rakshasa",  "Antya",  "Copper", ("Ti", "Tu", "Te", "To")),
    ("Deer",      "F", "Deva",      "Madhya", "Silver", ("Na", "Ni", "Nu", "Ne")),
    ("Deer",      "M", "Rakshasa",  "Adi",    "Iron",   ("No", "Ya", "Yi", "Yu")),
    ("Dog",       "M", "Rakshasa",  "Adi",    "Iron",   ("Ye", "Yo", "Bha", "Bhi")),
    ("Monkey",    "M", "Manushya",  "Madhya", "Copper", ("Bhu", "Dha", "Pha", "Dha")),
    ("Mongoose",  "M", "Manushya",  "Antya",  "Copper", ("Bhe", "Bho", "Ja", "Ji")),
    ("Monkey",    "F", "Deva",      "Antya",  "Silver", ("Ju", "Je", "Jo", "Gha")),
    ("Lion",      "F", "Rakshasa",  "Madhya", "Copper", ("Ga", "Gi", "Gu", "Ge")),
    ("Horse",     "F", "Rakshasa",  "Adi",    "Copper", ("Go", "Sa", "Si", "Su")),
    ("Lion",      "M", "Manushya",  "Adi",    "Copper", ("Se", "So", "Da", "Di")),
    ("Cow",       "F", "Manushya",  "Madhya", "Copper", ("Du", "Tha", "Jha", "Da")),
    ("Elephant",  "F", "Deva",      "Antya",  "Gold",   ("De", "Do", "Cha", "Chi")),
]

# Rasi Varna & Vashya (0=Aries..11=Pisces)
RASI_VARNA = [
    "Kshatriya", "Vaishya", "Shudra", "Brahmin",
    "Kshatriya", "Vaishya", "Shudra", "Brahmin",
    "Kshatriya", "Vaishya", "Shudra", "Brahmin",
]
VARNA_RANK = {"Brahmin": 4, "Kshatriya": 3, "Vaishya": 2, "Shudra": 1}

RASI_VASHYA = [
    "Chatushpada", "Chatushpada", "Manava", "Jalachara",
    "Vanachara", "Manava", "Manava", "Keeta",
    "Manava", "Jalachara", "Manava", "Jalachara",
]

# Hostile Yoni pairs (score 0); same animal = 4; friendly = 3; neutral = 2; unfriendly = 1
YONI_ENEMIES = {
    ("Horse", "Buffalo"), ("Buffalo", "Horse"),
    ("Elephant", "Lion"), ("Lion", "Elephant"),
    ("Sheep", "Monkey"), ("Monkey", "Sheep"),
    ("Serpent", "Mongoose"), ("Mongoose", "Serpent"),
    ("Dog", "Deer"), ("Deer", "Dog"),
    ("Cat", "Rat"), ("Rat", "Cat"),
    ("Cow", "Tiger"), ("Tiger", "Cow"),
}
YONI_FRIENDS = {
    ("Horse", "Deer"), ("Deer", "Horse"),
    ("Elephant", "Sheep"), ("Sheep", "Elephant"),
    ("Cow", "Buffalo"), ("Buffalo", "Cow"),
    ("Lion", "Tiger"), ("Tiger", "Lion"),
    ("Monkey", "Dog"), ("Dog", "Monkey"),
}


def compute_avakhada_and_tara(moon_lon: float, asc_sign: int) -> dict:
    """Compute classical Avakhada Chakra & 9-column Tara Chakra for a birth chart."""
    lon = norm360(moon_lon)
    moon_sign = int(lon // 30.0)
    nak_span = 360.0 / 27.0
    nak_idx = min(26, max(0, int(lon // nak_span)))
    pada = min(4, max(1, int(((lon - nak_idx * nak_span) / nak_span) * 4.0) + 1))

    yoni, y_gen, gana, nadi, paya, syllables = NAKSHATRA_AVAKHADA[nak_idx]
    varna = RASI_VARNA[moon_sign]
    vashya = RASI_VASHYA[moon_sign]
    # Special Sagittarius/Capricorn split for Vashya (2nd half Sg = Chatushpada, 1st half Cp = Chatushpada)
    deg = lon % 30.0
    if moon_sign == 8 and deg >= 15.0:
        vashya = "Chatushpada"
    elif moon_sign == 9 and deg < 15.0:
        vashya = "Chatushpada"

    tara_labels = ["Janma", "Sampat", "Vipat", "Kshema", "Pratyari", "Sadhaka", "Vadha", "Mitra", "Atimitra"]
    tara_chakra = {lbl: [] for lbl in tara_labels}
    for off in range(27):
        lbl = tara_labels[off % 9]
        tara_chakra[lbl].append(NAKSHATRAS[(nak_idx + off) % 27][0])

    return {
        "avakhada": {
            "varna": varna,
            "vashya": vashya,
            "yoni": yoni,
            "yoni_gender": "Male" if y_gen == "M" else "Female",
            "gana": gana,
            "nadi": nadi,
            "paya": paya,
            "name_syllable": syllables[pada - 1],
            "rasi": SIGNS[moon_sign],
            "rasi_lord": SIGN_LORDS[moon_sign],
            "nakshatra": NAKSHATRAS[nak_idx][0],
            "pada": pada,
            "nakshatra_lord": NAKSHATRAS[nak_idx][1],
            "lagna": SIGNS[asc_sign],
            "lagna_lord": SIGN_LORDS[asc_sign],
        },
        "tara_chakra": tara_chakra,
    }


def compute_ashtakoota_match(chart_a, chart_b) -> dict:
    """
    Compute full 36-point Ashtakoota Marriage Compatibility (How to Judge a Horoscope Vol. 2 Ch. XI)
    plus Nadi/Bhakoot cancellation checks, mutual Kuja Dosha balancing, and D-9 synastry.
    `chart_a` = Partner 1 (traditionally groom/native), `chart_b` = Partner 2 (partner).
    """
    lon_a = norm360(chart_a.planets["Moon"]["longitude"])
    lon_b = norm360(chart_b.planets["Moon"]["longitude"])
    sa, sb = int(lon_a // 30.0), int(lon_b // 30.0)
    nak_span = 360.0 / 27.0
    na = min(26, max(0, int(lon_a // nak_span)))
    nb = min(26, max(0, int(lon_b // nak_span)))
    pa = min(4, max(1, int(((lon_a - na * nak_span) / nak_span) * 4.0) + 1))
    pb = min(4, max(1, int(((lon_b - nb * nak_span) / nak_span) * 4.0) + 1))

    ya, _, ga, nada, _, _ = NAKSHATRA_AVAKHADA[na]
    yb, _, gb, nadb, _, _ = NAKSHATRA_AVAKHADA[nb]
    va_r, vb_r = RASI_VARNA[sa], RASI_VARNA[sb]
    vas_a, vas_b = RASI_VASHYA[sa], RASI_VASHYA[sb]
    la, lb = SIGN_LORDS[sa], SIGN_LORDS[sb]

    # 1. Varna (max 1)
    varna_pts = 1.0 if VARNA_RANK[va_r] >= VARNA_RANK[vb_r] else 0.0

    # 2. Vashya (max 2)
    if vas_a == vas_b:
        vashya_pts = 2.0
    elif {vas_a, vas_b} in ({"Manava", "Jalachara"}, {"Chatushpada", "Manava"}, {"Jalachara", "Keeta"}):
        vashya_pts = 1.0
    elif "Vanachara" in (vas_a, vas_b) and "Chatushpada" in (vas_a, vas_b):
        vashya_pts = 0.0
    else:
        vashya_pts = 0.5

    # 3. Tara (max 3) — average of A->B and B->A Tara favorability
    ta_b = ((nb - na) % 27) % 9 + 1
    tb_a = ((na - nb) % 27) % 9 + 1
    good_taras = {1, 2, 4, 6, 8, 9}
    tara_pts = (1.5 if ta_b in good_taras else 0.0) + (1.5 if tb_a in good_taras else 0.0)

    # 4. Yoni (max 4)
    if ya == yb:
        yoni_pts = 4.0
    elif (ya, yb) in YONI_ENEMIES:
        yoni_pts = 0.0
    elif (ya, yb) in YONI_FRIENDS:
        yoni_pts = 3.0
    else:
        yoni_pts = 2.0

    # 5. Graha Maitri (max 5)
    def _nat_rel(p1, p2):
        if p1 == p2: return 2
        if p2 in NATURAL_FRIENDS.get(p1, set()): return 1
        if p2 in NATURAL_ENEMIES.get(p1, set()): return -1
        return 0
    r_ab, r_ba = _nat_rel(la, lb), _nat_rel(lb, la)
    if la == lb or (r_ab == 1 and r_ba == 1):
        maitri_pts = 5.0
    elif (r_ab == 1 and r_ba == 0) or (r_ab == 0 and r_ba == 1):
        maitri_pts = 4.0
    elif r_ab == 0 and r_ba == 0:
        maitri_pts = 3.0
    elif (r_ab == 1 and r_ba == -1) or (r_ab == -1 and r_ba == 1):
        maitri_pts = 1.0
    elif (r_ab == 0 and r_ba == -1) or (r_ab == -1 and r_ba == 0):
        maitri_pts = 0.5
    else:
        maitri_pts = 0.0

    # 6. Gana (max 6 — exact classical directional table: Groom=A, Bride=B)
    _GANA_MATRIX = {
        ("Deva", "Deva"): 6.0,     ("Deva", "Manushya"): 6.0,     ("Deva", "Rakshasa"): 0.0,
        ("Manushya", "Deva"): 5.0, ("Manushya", "Manushya"): 6.0, ("Manushya", "Rakshasa"): 0.0,
        ("Rakshasa", "Deva"): 1.0, ("Rakshasa", "Manushya"): 0.0, ("Rakshasa", "Rakshasa"): 6.0,
    }
    gana_pts = _GANA_MATRIX.get((ga, gb), 0.0)

    # 7. Bhakoot (max 7) — 2/12, 5/9, 6/8 score 0 unless cancelled
    dist_ab = ((sb - sa) % 12) + 1
    bhakoot_dosha_pair = dist_ab in (2, 12, 5, 9, 6, 8)
    bhakoot_pts = 0.0 if bhakoot_dosha_pair else 7.0
    bhakoot_canc = []
    if bhakoot_dosha_pair:
        if la == lb:
            bhakoot_canc.append("Same Moon Rasi lord cancels Bhakoot Dosha")
        elif r_ab == 1 and r_ba == 1:
            bhakoot_canc.append("Mutual natural friendship of Moon Rasi lords cancels Bhakoot Dosha")

    # 8. Nadi (max 8) — same Nadi = 0 unless cancelled
    same_nadi = (nada == nadb)
    nadi_pts = 0.0 if same_nadi else 8.0
    nadi_canc = []
    if same_nadi:
        if sa == sb and na != nb:
            nadi_canc.append("Same Rasi with different Nakshatras mitigates Nadi Dosha")
        elif na == nb and sa != sb:
            nadi_canc.append("Same Nakshatra in different Rasis mitigates Nadi Dosha")
        elif na == nb and pa != pb:
            nadi_canc.append("Same Nakshatra with different Padas reduces Nadi Dosha")

    total = round(varna_pts + vashya_pts + tara_pts + yoni_pts + maitri_pts + gana_pts + bhakoot_pts + nadi_pts, 1)
    uncancelled_nadi = bool(same_nadi and not nadi_canc)
    uncancelled_bhakoot = bool(bhakoot_dosha_pair and not bhakoot_canc)

    if total >= 28:
        verdict = "Excellent Match (Uttama)"
    elif total >= 24:
        verdict = "Very Good Match (Shreshtha)"
    elif total >= 18:
        verdict = "Acceptable / Good Match (Madhyama)"
    else:
        verdict = "Challenging Match (Below 18/36 — Detailed Chart Check Advised)"

    # Classical Dosha Override (B.V. Raman Muhurtha / Muhurta Chintamani):
    # Uncancelled Nadi Dosha (0/8) or Bhakoot Dosha (0/7) must NEVER be stamped 'Excellent' without an explicit override warning!
    if uncancelled_nadi:
        verdict = f"Caution — Uncancelled Nadi Dosha (0/8) Overrides Score ({total}/36 — Horoscope & Medical Review Required)"
    elif uncancelled_bhakoot and total >= 18:
        verdict += " — Caution: Uncancelled Bhakoot Dosha (0/7 — Detailed Chart Check Advised)"

    # Mutual Kuja Dosha comparison (match exact check_kuja_dosha verdict 'Present' without Cancelled/Mild)
    ka = chart_a.kuja_dosha["verdict"]
    kb = chart_b.kuja_dosha["verdict"]
    a_has = (ka == "Present") or ("Active" in ka)
    b_has = (kb == "Present") or ("Active" in kb)
    if (not a_has) and (not b_has):
        kuja_sync = "Harmonious (Neither chart has active uncancelled Kuja Dosha)"
    elif a_has and b_has:
        kuja_sync = "Balanced (Mutual Kuja Dosha cancels out per classical tradition)"
    else:
        kuja_sync = "Asymmetric (One chart has active Kuja Dosha — inspect 7th house & D-9)"

    # D-9 Navamsa Synastry (do Navamsa Lagna/Venus/Jupiter align in Kendra/Trikona?)
    d9_a = chart_a.vargas["D-9"]["asc_sign"]
    d9_b = chart_b.vargas["D-9"]["asc_sign"]
    d9_rel = ((d9_b - d9_a) % 12) + 1
    d9_note = (
        f"Navamsa Lagnas ({SIGNS[d9_a]} & {SIGNS[d9_b]}) are in mutual {d9_rel}/{((14 - d9_rel - 1) % 12) + 1} axis — "
        + ("supportive Kendra/Trikona alignment." if d9_rel in (1, 4, 5, 7, 9, 10) else "requires conscious communication.")
    )

    kootas = [
        {"name": "Varna",        "max": 1, "score": varna_pts,  "a": va_r,  "b": vb_r,  "meaning": "Spiritual & ego alignment"},
        {"name": "Vashya",       "max": 2, "score": vashya_pts, "a": vas_a, "b": vas_b, "meaning": "Mutual attraction & harmony"},
        {"name": "Tara",         "max": 3, "score": tara_pts,   "a": NAKSHATRAS[na][0], "b": NAKSHATRAS[nb][0], "meaning": "Destiny, health & well-being"},
        {"name": "Yoni",         "max": 4, "score": yoni_pts,   "a": ya,    "b": yb,    "meaning": "Physical & instinctual compatibility"},
        {"name": "Graha Maitri", "max": 5, "score": maitri_pts, "a": la,    "b": lb,    "meaning": "Mental friendship & communication"},
        {"name": "Gana",         "max": 6, "score": gana_pts,   "a": ga,    "b": gb,    "meaning": "Temperament & lifestyle values"},
        {"name": "Bhakoot",      "max": 7, "score": bhakoot_pts,"a": SIGNS[sa], "b": SIGNS[sb], "meaning": "Emotional & financial flow", "cancellations": bhakoot_canc},
        {"name": "Nadi",         "max": 8, "score": nadi_pts,   "a": nada,  "b": nadb,  "meaning": "Vitality, constitution & progeny", "cancellations": nadi_canc},
    ]

    return {
        "partner_a": {"name": chart_a.name, "rasi": SIGNS[sa], "nakshatra": f"{NAKSHATRAS[na][0]} P{pa}", "kuja_dosha": ka},
        "partner_b": {"name": chart_b.name, "rasi": SIGNS[sb], "nakshatra": f"{NAKSHATRAS[nb][0]} P{pb}", "kuja_dosha": kb},
        "total_score": total,
        "max_score": 36,
        "verdict": verdict,
        "kootas": kootas,
        "uncancelled_nadi_dosha": uncancelled_nadi,
        "uncancelled_bhakoot_dosha": uncancelled_bhakoot,
        "kuja_dosha_match": kuja_sync,
        "navamsa_synastry": d9_note,
        "raman_dosha_comparison": _raman_dosha_compare(chart_a, chart_b),
    }

def _raman_dosha_compare(chart_a, chart_b) -> dict:
    from .bv_raman_htj2 import compare_dosha_units_raman2
    ua = float(chart_a.dosha_units_raman2["total_dosha_units"])
    ub = float(chart_b.dosha_units_raman2["total_dosha_units"])
    ga = str(chart_a.gender).strip().lower()
    gb = str(chart_b.gender).strip().lower()
    if ga.startswith("f") and gb.startswith("m"):
        cmp_res = compare_dosha_units_raman2(ub, ua)
    else:
        cmp_res = compare_dosha_units_raman2(ua, ub)
    return {
        "partner_a_units": ua,
        "partner_b_units": ub,
        "partner_a_lagna_units": float(chart_a.dosha_units_raman2["lagna_dosha_units"]),
        "partner_b_lagna_units": float(chart_b.dosha_units_raman2["lagna_dosha_units"]),
        **cmp_res,
    }
