"""
Unified VedicHoroscope Engine combining all modules into a single high-level API.
"""

import datetime
import json
from .constants import SIGNS, SIGN_LORDS, NAKSHATRAS, PLANETS_9, PLANETS_7
from .ephemeris import (
    datetime_to_jd, compute_all_planets, compute_ascendant_and_mc,
    compute_sunrise_sunset, validate_coordinates, sign_dms_str, dms_str, norm360,
)
from .panchanga import compute_panchanga
from .vargas import compute_all_vargas, compute_vimsopaka_bala, shashtiamsa_info
from .special_points import (
    compute_upagrahas, compute_gulika_mandi, compute_special_lagnas,
    compute_chara_karakas, compute_arudha_padas,
)
from .strengths import (
    planet_dignity, check_combustion, compute_aspects_summary,
    compute_argala, compute_shadbala, compute_avasthas, detect_planetary_wars,
)
from .ashtakavarga import compute_ashtakavarga
from .dasas import (
    compute_vimshottari, find_running_dasa, compute_yogini_dasa,
    compute_chara_dasa, compute_ashtottari_dasa, check_ashtottari_applicability,
)
from .yogas import detect_all_yogas, check_kuja_dosha
from .longevity import compute_longevity_and_marakas
from .interpretations import generate_interpretations
from .charts import render_south_indian_ascii, render_north_indian_svg, render_south_indian_svg


class VedicHoroscope:
    """
    Complete Vedic Astrology (Jyotish) Horoscope Calculator built from scratch.

    Example:
        chart = VedicHoroscope(
            name="Example Native",
            birth_dt=datetime.datetime(1990, 5, 15, 10, 30, 0),
            tz_offset=5.5,
            latitude=28.6139,
            longitude=77.2090,
            place="New Delhi, India",
            ayanamsa="lahiri",
        )
        print(chart.text_report())
    """

    def __init__(
        self,
        birth_dt: datetime.datetime,
        tz_offset: float = None,
        latitude: float = 22.81731,
        longitude: float = 70.8377,
        name: str = "Native",
        place: str = "Unknown",
        ayanamsa: str = "lahiri",
        true_node: bool = False,
        karaka_scheme: int = 8,
        dasa_year_days: float = 365.2425,
        gender: str = "M",
        tz_name: str = "",
        tz_override: str = "",
    ):
        from .cities import resolve_tz_offset
        self.name = name
        self.gender = (gender or "M").strip().upper()
        self.place = place
        self.birth_dt = birth_dt
        self.tz_name = tz_name or ""
        self.tz_override = "" if tz_override is None else str(tz_override).strip()
        if self.tz_override:
            self.tz_offset = resolve_tz_offset(self.tz_name, birth_dt, self.tz_override)
        elif tz_offset is not None:
            self.tz_offset = float(tz_offset)
        else:
            self.tz_offset = resolve_tz_offset(self.tz_name, birth_dt, "")
        self.latitude = float(latitude)
        self.longitude = float(longitude)
        validate_coordinates(self.latitude, self.longitude)
        self.ayanamsa_mode = ayanamsa
        self.true_node = true_node
        self.karaka_scheme = karaka_scheme
        self.dasa_year_days = dasa_year_days

        self._calculate()

    @classmethod
    def from_default(cls, ayanamsa: str = "lahiri", true_node: bool = False):
        """Create the built-in DEFAULT_CHART (Dishant, 1999-12-18 12:45:00, Morbi, India)."""
        from .cities import DEFAULT_CHART
        bdt = datetime.datetime.strptime(
            f"{DEFAULT_CHART['dob']} {DEFAULT_CHART['tob']}", "%Y-%m-%d %H:%M:%S"
        )
        return cls(
            birth_dt=bdt,
            tz_offset=None,
            latitude=DEFAULT_CHART["lat"],
            longitude=DEFAULT_CHART["lon"],
            name=DEFAULT_CHART["name"],
            gender=DEFAULT_CHART["gender"],
            place=DEFAULT_CHART["place"],
            tz_name=DEFAULT_CHART["tzName"],
            tz_override=DEFAULT_CHART["tzOverride"],
            ayanamsa=ayanamsa,
            true_node=true_node,
        )

    def _calculate(self):
        # 1. Astronomical Ephemeris
        self.jd_ut = datetime_to_jd(self.birth_dt, self.tz_offset)
        self.planets, self.ayanamsa_value = compute_all_planets(
            self.jd_ut, self.ayanamsa_mode, true_node=self.true_node
        )
        self.ascendant = compute_ascendant_and_mc(
            self.jd_ut, self.latitude, self.longitude, self.ayanamsa_mode
        )
        self.asc_sign = self.ascendant["sign_index"]
        self.sunrise_dt, self.sunset_dt = compute_sunrise_sunset(
            self.birth_dt.year, self.birth_dt.month, self.birth_dt.day,
            self.latitude, self.longitude, self.tz_offset,
        )

        # Exact Vedic-day sunrise/sunset boundaries (before-sunrise births belong to previous Vedic day)
        if self.birth_dt < self.sunrise_dt:
            prev_d = self.birth_dt.date() - datetime.timedelta(days=1)
            self.vedic_sunrise_dt, self.vedic_sunset_dt = compute_sunrise_sunset(
                prev_d.year, prev_d.month, prev_d.day,
                self.latitude, self.longitude, self.tz_offset,
            )
            self.next_sunrise_dt = self.sunrise_dt
        else:
            self.vedic_sunrise_dt = self.sunrise_dt
            self.vedic_sunset_dt = self.sunset_dt
            next_d = self.birth_dt.date() + datetime.timedelta(days=1)
            self.next_sunrise_dt, _ = compute_sunrise_sunset(
                next_d.year, next_d.month, next_d.day,
                self.latitude, self.longitude, self.tz_offset,
            )

        # Sun longitude at the exact Vedic-day sunrise (for Bhava/Hora/Ghati Lagnas)
        sr_jd = datetime_to_jd(self.vedic_sunrise_dt, self.tz_offset)
        sr_planets, _ = compute_all_planets(sr_jd, self.ayanamsa_mode, true_node=self.true_node)
        self.sun_at_sunrise = sr_planets["Sun"]["longitude"]

        # Enrich each planet with house, nakshatra, pada, dignity, combustion, D-60 deity
        nak_span = 360.0 / 27.0
        for p in PLANETS_9:
            lon = self.planets[p]["longitude"]
            s_idx = self.planets[p]["sign_index"]
            nak_f = norm360(lon) / nak_span
            n_idx = min(26, max(0, int(nak_f)))
            pada = min(4, max(1, int((nak_f - n_idx) * 4.0) + 1))
            n_name, n_lord, n_deity, _ = NAKSHATRAS[n_idx]
            self.planets[p].update({
                "sign": SIGNS[s_idx],
                "sign_lord": SIGN_LORDS[s_idx],
                "house": ((s_idx - self.asc_sign) % 12) + 1,
                "formatted": sign_dms_str(lon),
                "nakshatra": n_name,
                "nakshatra_lord": n_lord,
                "pada": pada,
                "dignity": planet_dignity(p, self.planets),
                "combustion": check_combustion(p, self.planets),
                "shashtiamsa": shashtiamsa_info(lon),
            })

        # Enrich Ascendant with nakshatra/pada
        asc_nf = norm360(self.ascendant["longitude"]) / nak_span
        asc_ni = min(26, max(0, int(asc_nf)))
        self.ascendant.update({
            "sign": SIGNS[self.asc_sign],
            "sign_lord": SIGN_LORDS[self.asc_sign],
            "formatted": sign_dms_str(self.ascendant["longitude"]),
            "nakshatra": NAKSHATRAS[asc_ni][0],
            "nakshatra_lord": NAKSHATRAS[asc_ni][1],
            "pada": min(4, max(1, int((asc_nf - asc_ni) * 4.0) + 1)),
        })

        # 2. Panchanga
        self.panchanga = compute_panchanga(
            self.birth_dt, self.sunrise_dt, self.sunset_dt,
            self.planets["Sun"]["longitude"], self.planets["Moon"]["longitude"],
            vedic_sunrise_dt=self.vedic_sunrise_dt,
            vedic_sunset_dt=self.vedic_sunset_dt,
        )

        # 3. 16 Divisional Charts (Shodashavarga) & Vimsopaka Bala (full 5-fold compound)
        self.vargas = compute_all_vargas(self.ascendant["longitude"], self.planets)
        self.vimsopaka = compute_vimsopaka_bala(self.vargas, planets=self.planets)

        # 4. Special Points: Upagrahas, Gulika/Mandi, Special Lagnas, Chara Karakas, Arudhas
        self.upagrahas = compute_upagrahas(self.planets["Sun"]["longitude"])
        self.kalavelas = compute_gulika_mandi(
            self.birth_dt, self.sunrise_dt, self.sunset_dt,
            self.latitude, self.longitude, self.tz_offset, self.ayanamsa_mode,
            vedic_sunrise_dt=self.vedic_sunrise_dt,
            vedic_sunset_dt=self.vedic_sunset_dt,
            next_sunrise_dt=self.next_sunrise_dt,
        )
        self.special_lagnas = compute_special_lagnas(
            self.birth_dt, self.vedic_sunrise_dt, self.ascendant["longitude"],
            self.sun_at_sunrise, self.planets["Moon"]["longitude"],
        )
        self.chara_karakas = compute_chara_karakas(self.planets, scheme=self.karaka_scheme)
        self.arudha_padas = compute_arudha_padas(self.asc_sign, self.planets)

        # 5. Strengths, Aspects, Argala, Shadbala & Avasthas
        self.aspects = compute_aspects_summary(self.asc_sign, self.planets)
        self.lagna_argala = compute_argala(self.asc_sign, self.planets)
        self.planetary_wars = detect_planetary_wars(self.planets)
        self.shadbala = compute_shadbala(
            self.ascendant["longitude"], self.ascendant["mc_longitude"],
            self.planets, self.vargas, self.panchanga,
            birth_dt=self.birth_dt,
            vedic_sunrise_dt=self.vedic_sunrise_dt,
            vedic_sunset_dt=self.vedic_sunset_dt,
            next_sunrise_dt=self.next_sunrise_dt,
            jd_ut=self.jd_ut,
        )
        self.avasthas = compute_avasthas(self.planets)

        # 6. Ashtakavarga (BAV, SAV, Sodhita, Pindas)
        self.ashtakavarga = compute_ashtakavarga(self.asc_sign, self.planets)

        # 7. Dasa Systems
        self.vimshottari = compute_vimshottari(
            self.birth_dt, self.planets["Moon"]["longitude"], year_days=self.dasa_year_days
        )
        self.running_dasa = find_running_dasa(self.vimshottari)
        self.yogini_dasa = compute_yogini_dasa(
            self.birth_dt, self.planets["Moon"]["longitude"], year_days=self.dasa_year_days
        )
        self.chara_dasa = compute_chara_dasa(
            self.birth_dt, self.asc_sign, self.planets, year_days=self.dasa_year_days
        )
        asht_app = check_ashtottari_applicability(self.asc_sign, self.planets, self.panchanga)
        self.ashtottari = compute_ashtottari_dasa(
            self.birth_dt, self.planets["Moon"]["longitude"],
            year_days=self.dasa_year_days, applicability=asht_app,
        )
        self.running_ashtottari = find_running_dasa(self.ashtottari)

        # 8. Yogas, Kuja Dosha & Longevity
        self.yogas = detect_all_yogas(
            self.asc_sign, self.planets, self.vargas,
            gender=self.gender, is_day_birth=self.panchanga['is_day_birth'],
        )
        self.kuja_dosha = check_kuja_dosha(self.asc_sign, self.planets)
        self.longevity = compute_longevity_and_marakas(
            self.asc_sign, self.planets, self.special_lagnas,
            asc_lon=self.ascendant["longitude"],
        )

        # 9. Interpretations
        self.interpretations = generate_interpretations(
            self.asc_sign, self.planets, self.ashtakavarga,
            self.shadbala, self.yogas, self.running_dasa,
        )

    def get_svg_chart(self, varga_key: str = "D-1", style: str = "north", size: int = 360, theme: str = "celestial") -> str:
        """Render any divisional chart (D-1..D-60) as North or South Indian SVG."""
        vc = self.vargas[varga_key]
        retro = {p: self.planets[p]["retrograde"] for p in PLANETS_9}
        title = f"{varga_key} {vc['name']}"
        if style.lower().startswith("s"):
            return render_south_indian_svg(title, vc["asc_sign"], vc["planets"], retro, size=size, theme=theme)
        return render_north_indian_svg(title, vc["asc_sign"], vc["planets"], retro, size=size, theme=theme)

    def get_guidance(self) -> dict:
        """Return a personalized 4-step plain-English walkthrough for this horoscope."""
        from .guidance import build_personalized_walkthrough
        return build_personalized_walkthrough(self.to_dict())

    def to_dict(self) -> dict:
        """Export complete horoscope data as a JSON-serializable dictionary."""
        def _clean(obj):
            if isinstance(obj, datetime.datetime):
                return obj.isoformat()
            if isinstance(obj, dict):
                return {k: _clean(v) for k, v in obj.items() if k not in ("start_dt", "end_dt")}
            if isinstance(obj, list):
                return [_clean(v) for v in obj]
            return obj

        return _clean({
            "meta": {
                "name": self.name,
                "gender": self.gender,
                "place": self.place,
                "birth_datetime": self.birth_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "tz_name": self.tz_name,
                "tz_override": self.tz_override,
                "tz_offset": self.tz_offset,
                "latitude": self.latitude,
                "longitude": self.longitude,
                "julian_day_ut": round(self.jd_ut, 6),
                "ayanamsa_mode": self.ayanamsa_mode,
                "ayanamsa_deg": round(self.ayanamsa_value, 6),
                "ayanamsa_dms": dms_str(self.ayanamsa_value),
            },
            "ascendant": self.ascendant,
            "panchanga": self.panchanga,
            "planets": self.planets,
            "vargas": self.vargas,
            "vimsopaka": self.vimsopaka,
            "special_lagnas": self.special_lagnas,
            "upagrahas": self.upagrahas,
            "kalavelas": self.kalavelas,
            "chara_karakas": self.chara_karakas,
            "arudha_padas": self.arudha_padas,
            "aspects": self.aspects,
            "lagna_argala": self.lagna_argala,
            "planetary_wars": self.planetary_wars,
            "shadbala": self.shadbala,
            "avasthas": self.avasthas,
            "ashtakavarga": self.ashtakavarga,
            "running_dasa": self.running_dasa,
            "vimshottari": self.vimshottari,
            "ashtottari": self.ashtottari,
            "running_ashtottari": self.running_ashtottari,
            "yogini_dasa": self.yogini_dasa,
            "chara_dasa": self.chara_dasa,
            "yogas": self.yogas,
            "kuja_dosha": self.kuja_dosha,
            "longevity": self.longevity,
            "interpretations": self.interpretations,
        })

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    def text_report(self) -> str:
        """Render a comprehensive, readable text report for CLI or saving to .txt."""
        lines = []
        lines.append("=" * 78)
        lines.append(f"  VEDIC HOROSCOPE REPORT (JYOTISH) — {self.name.upper()} ({self.gender})")
        lines.append("=" * 78)
        tz_label = f"{self.tz_name}, UTC{self.tz_offset:+.2f}" if self.tz_name else f"UTC{self.tz_offset:+.2f}"
        lines.append(f"  Birth Date/Time : {self.birth_dt.strftime('%Y-%m-%d %H:%M:%S')} ({tz_label})")
        lines.append(f"  Birth Place     : {self.place} (Lat {self.latitude:.4f}, Lon {self.longitude:.4f})")
        lines.append(f"  Ayanamsa        : {self.ayanamsa_mode.title()} ({dms_str(self.ayanamsa_value)})")
        lines.append(f"  Lagna (Asc)     : {self.ascendant['formatted']} | {self.ascendant['nakshatra']} Pada {self.ascendant['pada']}")
        lines.append(f"  Sunrise / Sunset: {self.panchanga['sunrise']} / {self.panchanga['sunset']} ({'Day' if self.panchanga['is_day_birth'] else 'Night'} Birth)")
        lines.append("")

        # Panchanga
        p = self.panchanga
        lines.append("--- PANCHANGA ---")
        lines.append(f"  Vara      : {p['vara']['name']} ({p['vara']['sanskrit']}, Lord: {p['vara']['lord']}) | Hora: {p['hora']['lord']}")
        lines.append(f"  Tithi     : {p['tithi']['name']} (Lord: {p['tithi']['lord']}, {p['tithi']['percent_remaining']}% left)")
        lines.append(f"  Nakshatra : {p['nakshatra']['name']} Pada {p['nakshatra']['pada']} (Lord: {p['nakshatra']['lord']}, Deity: {p['nakshatra']['deity']})")
        lines.append(f"  Yoga      : {p['yoga']['name']} | Karana: {p['karana']['name']}")
        lines.append("")

        # ASCII Rasi & Navamsa
        retro = {pl: self.planets[pl]["retrograde"] for pl in PLANETS_9}
        lines.append(render_south_indian_ascii("D-1 Rasi", self.asc_sign, self.vargas["D-1"]["planets"], retro))
        lines.append("")
        lines.append(render_south_indian_ascii("D-9 Navamsa", self.vargas["D-9"]["asc_sign"], self.vargas["D-9"]["planets"], retro))
        lines.append("")

        # Planetary table
        lines.append("--- PLANETARY POSITIONS (NIRAYANA) ---")
        lines.append(f"  {'Planet':<9} {'Longitude':<15} {'H':>2} {'Nakshatra':<17} {'Pd':>2} {'Dignity':<22} {'Flags'}")
        lines.append("  " + "-" * 74)
        for pl in PLANETS_9:
            d = self.planets[pl]
            flags = []
            if d["retrograde"] and pl not in ("Rahu", "Ketu"): flags.append("R")
            if d["combustion"]["combust"]: flags.append("Combust")
            if self.vimsopaka[pl]["vargottama"]: flags.append("Vargottama")
            lines.append(
                f"  {pl:<9} {d['formatted']:<15} {d['house']:>2} {d['nakshatra']:<17} {d['pada']:>2} "
                f"{d['dignity']:<22} {','.join(flags)}"
            )
        lines.append("")

        # Chara Karakas
        lines.append("--- CHARA KARAKAS (8-KARAKA SCHEME) ---")
        for ck in self.chara_karakas:
            lines.append(f"  {ck['code']:<4} ({ck['name']:<14}): {ck['planet']:<8} in {ck['sign']:<12} ({ck['advancement_deg']:.2f} deg) — {ck['meaning']}")
        lines.append("")

        # Shadbala
        lines.append("--- SHADBALA (SIX-FOLD STRENGTH) ---")
        lines.append(f"  {'Planet':<9} {'Sthana':>7} {'Dig':>6} {'Kala':>7} {'Chesta':>7} {'Naisar':>7} {'Drig':>7} | {'Rupas':>6} {'Ratio':>6}")
        for pl in PLANETS_7:
            sb = self.shadbala[pl]
            lines.append(
                f"  {pl:<9} {sb['sthana_bala']:>7.1f} {sb['dig_bala']:>6.1f} {sb['kala_bala']:>7.1f} "
                f"{sb['chesta_bala']:>7.1f} {sb['naisargika_bala']:>7.1f} {sb['drig_bala']:>7.1f} | "
                f"{sb['total_rupas']:>6.2f} {sb['strength_ratio']:>5.2f}x"
            )
        lines.append("")

        # Ashtakavarga SAV
        lines.append("--- SARVASHTAKAVARGA (SAV, TOTAL = 337) ---")
        sav_h = " ".join(f"H{h}:{self.ashtakavarga['sav_by_house'][h]}" for h in range(1, 13))
        lines.append(f"  By House: {sav_h}")
        lines.append("")

        # Yogas
        lines.append(f"--- CLASSICAL YOGAS DETECTED ({len(self.yogas)}) ---")
        for y in self.yogas:
            lines.append(f"  * [{y['category']}] {y['name']} ({', '.join(y['planets'])}): {y['description']}")
        lines.append(f"  * Kuja Dosha: {self.kuja_dosha['verdict']} (Mars in H{self.kuja_dosha['mars_house_from_lagna']} from Lagna, H{self.kuja_dosha['mars_house_from_moon']} from Moon)")
        lines.append("")

        # Vimshottari Dasa
        lines.append("--- VIMSHOTTARI MAHADASAS (120 YEARS) ---")
        lines.append(f"  Birth Balance: {self.vimshottari['birth_balance_lord']} ({self.vimshottari['birth_balance_years']:.2f} yrs)")
        for md in self.vimshottari["mahadasas"]:
            lines.append(f"  {md['lord']:<9}: {md['start']}  ->  {md['end']} ({md['full_years']}y)")
        lines.append("")
        lines.append(f"  Running Dasa: {self.interpretations['dasa_reading']}")
        ash_app = "Applicable" if self.ashtottari["applicability"]["applicable"] else "Conditional/Reference"
        lines.append(f"  Ashtottari ({ash_app}): {self.running_ashtottari['mahadasa']} / {self.running_ashtottari['antardasa']} (Balance at birth: {self.ashtottari['birth_balance_lord']} {self.ashtottari['birth_balance_years']:.2f}y)")
        lines.append("")

        # Longevity & Ascendant summary
        tp = self.longevity["three_pairs"]
        lines.append("--- LONGEVITY & GENERAL INTERPRETATION ---")
        lines.append(f"  Three Pairs Indication: {tp['compartment']} ({tp['range']}) | Marakas: {', '.join(self.longevity['marakas']['all_marakas'])}")
        lines.append(f"  {self.interpretations['ascendant_profile']}")
        lines.append("")
        lines.append("--- 12-HOUSE JUDGMENT ---")
        for hj in self.interpretations["house_judgments"]:
            lines.append(f"  House {hj['house']:>2} ({hj['bhava_name']}): {hj['summary']}")
        lines.append("=" * 78)
        return "\n".join(lines)
