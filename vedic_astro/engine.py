"""
Unified VedicHoroscope Engine combining all classical Parasari, Jaimini, and Tajaka modules
into a single cohesive API (v1.7.0).
"""

import datetime
import json
from .constants import SIGNS, SIGN_LORDS, NAKSHATRAS, PLANETS_9, PLANETS_7
from .ephemeris import (
    datetime_to_jd, compute_all_planets, compute_ascendant_and_mc,
    compute_sunrise_sunset, validate_coordinates, sign_dms_str, dms_str, norm360,
    classify_planetary_motion,
)
from .swisseph_bridge import resolve_ephemeris, SWISSEPH_WASM_SPEC
from .panchanga import compute_panchanga
from .vargas import compute_all_vargas, compute_extended_vargas_pvr6, compute_vimsopaka_bala, shashtiamsa_info, compute_hora_strength_bphs7, compute_bhava_d60_d16_check
from .special_points import (
    compute_upagrahas, compute_upagraha_afflictions, compute_all_kalavelas, compute_extended_special_lagnas,
    compute_chara_karakas, compute_arudha_padas, compute_karakamsa_analysis,
)
from .strengths import (
    planet_dignity, dignity_effect_ratio, check_combustion, compute_aspects_summary,
    compute_argala, compute_shadbala, compute_avasthas, detect_planetary_wars,
    compute_ishta_kashta, compute_vaiseshikamsa, compute_lajjitadi_avasthas,
    evaluate_shadbala_constituents_bphs27, compute_saptavargaja_subhanka_bphs28,
    evaluate_lajjitadi_house_warnings_bphs45,
)
from .bhava import compute_bhava_chalit, compute_bhava_bala
from .ashtakavarga import (
    compute_ashtakavarga,
    compute_shodhya_pinda_triggers_bphs70,
    compute_ashtakavarga_longevity_bphs71,
    evaluate_samudaya_ashtakavarga_bphs72,
)
from .dasas import (
    compute_vimshottari, find_running_dasa, compute_vimshottari_5level_bphs61_63, compute_yogini_dasa,
    compute_chara_dasa, compute_ashtottari_dasa, check_ashtottari_applicability,
    compute_conditional_nakshatra_dasas,
)
from .advanced_dasas import (
    compute_narayana_dasa, compute_kalachakra_dasa, compute_sudasa,
    compute_drigdasa, compute_shoola_dasa, compute_sudarshana_chakra, render_sudarshana_svg,
)
from .yogas import detect_all_yogas, check_kuja_dosha
from .longevity import compute_longevity_and_marakas
from .interpretations import generate_interpretations
from .bphs_houses import (
    evaluate_bhava_prosperity_bphs11,
    compute_drekkana_body_marks_bphs12,
    evaluate_houses_1_to_12_bphs,
)
from .bphs_jaimini_strengths import (
    evaluate_upagrahas_and_pranapada_bphs25,
    compute_graha_arudhas_bphs29,
    evaluate_arudha_and_upapada_bphs29_30,
    detect_paraspara_yogakarakas_bphs32,
    evaluate_karakamsa_bphs33,
)
from .bphs_yogas_avasthas import (
    detect_bphs_yogas_ch34_42,
    evaluate_longevity_and_marakas_bphs43_44,
    compute_sayanadi_avasthas_bphs45,
)
from .bphs_dasas_v2 import (
    compute_kala_dasa_bphs46,
    compute_chakra_dasa_bphs46,
    compute_brahma_graha_and_sthira_dasa_bphs46,
    compute_yogardha_dasa_bphs46,
    compute_karaka_dasa_bphs46,
    compute_mandooka_dasa_bphs46,
    compute_trikona_dasa_bphs46,
    compute_lagnadi_rasi_dasa_bphs46,
    compute_sandhya_and_pachaka_dasa_bphs46,
    compute_tara_dasa_bphs46,
    evaluate_kalachakra_effects_bphs46_49,
    evaluate_dasa_timing_and_quality_bphs47_50,
    evaluate_antardasa_bphs52_60,
    evaluate_kalachakra_amsa_and_ad_bphs64_65,
)
from .bphs_vol2_misc import (
    compute_planetary_rays_bphs73,
    evaluate_sudarshana_bphs74,
    evaluate_elements_and_gunas_bphs76_77,
    evaluate_asceticism_bphs79,
    evaluate_female_horoscopy_bphs80,
    evaluate_curses_bphs83,
    evaluate_inauspicious_births_bphs85_94,
)
from .pvr_analysis import (
    compute_graha_arudhas_pvr9,
    compute_paaka_and_family_lagnas_pvr13,
    detect_pvr_yogas_ch11_13,
    compute_rudra_trishoola_maheswara_pvr14,
)
from .pvr_dasas_transits import (
    compute_vimshottari_variations_pvr16,
    compute_varga_narayana_dasa_pvr18,
    compute_lagna_kendradi_rasi_dasa_pvr19,
    compute_niryaana_shoola_dasa_pvr22,
    compute_relative_shoola_dasas_pvr23,
    compute_special_taras_pvr26,
    compute_sarvatobhadra_chakra_pvr26,
)
from .pvr_special_topics import compute_fasting_and_finger_remedies_pvr34
from .phaladeepika import (
    compute_phaladeepika_avasthas_pd3,
    compute_chandrakriya_avastha_vela_pd4,
    compute_livelihood_pd5,
    detect_phaladeepika_yogas_pd6_7,
    compute_progeny_sphutas_pd12,
    compute_longevity_checks_pd13,
    evaluate_house_rules_pd15,
    compute_transit_vulnerabilities_pd17,
    evaluate_conjunctions_pd18,
    evaluate_dasa_quality_pd20,
    compute_ashtakavarga_formulas_pd24,
    detect_pravrajya_yogas_pd27,
)
from .brihat_jataka import (
    evaluate_balarishta_cancellations_bj6,
    compute_ayurdaya_systems_bj7,
    compute_varahamihira_dasa_bj8,
    compute_sav_life_sections_and_vastu_bj9,
    evaluate_varga_and_karaka_rules_bj15_22,
    get_drekkana_swarupa_bj27,
)
from .bv_raman_htj1 import (
    evaluate_timing_and_marakas_raman1,
    evaluate_wealth_and_siblings_raman1,
    evaluate_education_vehicles_progeny_raman1,
    evaluate_medical_ayurveda_raman1,
)
from .predictions import build_all_tab_predictions
from .tier1_research import (
    compute_seshadri_iyer_yogi_zero_rasi, compute_pushkara_and_64th_navamsa_patel,
    compute_kn_rao_marriage_timing, compute_data_science_analytics,
)
from .bv_raman_htj2 import (
    compute_dosha_units_raman2,
    evaluate_marriage_timing_raman2,
    compute_chidra_and_maraka_units_raman2,
    evaluate_foreign_travel_and_father_raman2,
    evaluate_profession_raman2,
    evaluate_gains_expenses_moksha_raman2,
)
from .compatibility import compute_avakhada_and_tara, compute_ashtakoota_match
from .remedies import (
    compute_bhava_lord_effects, compute_remedies,
    compute_muhurta_windows, compute_birthtime_sensitivity,
)
from .transits import compute_transits, compute_sade_sati_timeline
from .tajaka import compute_varshaphal
from .candid_analysis import build_candid_astrologer_report
from .charts import render_south_indian_ascii, render_north_indian_svg, render_south_indian_svg


class VedicHoroscope:
    """
    Complete Vedic Astrology (Jyotish) Engine (v2.25.0) with swisseph-wasm (^1.1.0) bridge & built-in fallback.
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
        dasa_year_days: float = None,
        dasa_year_type: str = "gregorian",
        gender: str = "M",
        tz_name: str = "",
        tz_override: str = "",
        ashtakavarga_school: str = "parasara",
        chara_mode: str = "parasara",
        drig_school: str = "bphs",
        bhava_system: str = "sripati",
        include_pratyantardasa: bool = True,
        ephemeris_backend: str = "auto",
        external_ephemeris: dict = None,
        kalavela_school: str = "standard",
        ashtottari_mode: str = "27_star",
        rahu_latta_offset: int = 8,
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
        _DASA_YEAR_MAP = {"gregorian": 365.2425, "sidereal": 365.25636, "savana": 360.0}
        self.dasa_year_type = (dasa_year_type or "gregorian").strip().lower()
        if self.dasa_year_type not in _DASA_YEAR_MAP:
            self.dasa_year_type = "gregorian"
        self.dasa_year_days = float(dasa_year_days) if dasa_year_days is not None else _DASA_YEAR_MAP[self.dasa_year_type]
        self.ashtakavarga_school = (ashtakavarga_school or "parasara").strip().lower()
        self.chara_mode = (chara_mode or "parasara").strip().lower()
        self.drig_school = (drig_school or "bphs").strip().lower()
        self.bhava_system = (bhava_system or "sripati").strip().lower()
        self.kalavela_school = (kalavela_school or "standard").strip().lower()
        self.ashtottari_mode = (ashtottari_mode or "27_star").strip().lower()
        self.rahu_latta_offset = 9 if int(rahu_latta_offset or 8) == 9 else 8
        self.include_pratyantardasa = bool(include_pratyantardasa)
        self.ephemeris_backend = (ephemeris_backend or 'auto').strip().lower()
        self.external_ephemeris = external_ephemeris

        self._calculate()

    @classmethod
    def from_default(cls, **overrides):
        """Create the built-in DEFAULT_CHART (Dishant, 1999-12-18 12:45:00, Morbi, India)."""
        from .cities import DEFAULT_CHART
        bdt = datetime.datetime.strptime(
            f"{DEFAULT_CHART['dob']} {DEFAULT_CHART['tob']}", "%Y-%m-%d %H:%M:%S"
        )
        kwargs = {
            "birth_dt": bdt,
            "tz_offset": None,
            "latitude": DEFAULT_CHART["lat"],
            "longitude": DEFAULT_CHART["lon"],
            "name": DEFAULT_CHART["name"],
            "gender": DEFAULT_CHART["gender"],
            "place": DEFAULT_CHART["place"],
            "tz_name": DEFAULT_CHART["tzName"],
            "tz_override": DEFAULT_CHART["tzOverride"],
        }
        kwargs.update(overrides)
        return cls(**kwargs)

    def _calculate(self):
        # 1. Astronomical Ephemeris (swisseph-wasm bridge -> external payload -> built-in fallback)
        self.jd_ut = datetime_to_jd(self.birth_dt, self.tz_offset)
        self.sunrise_dt, self.sunset_dt = compute_sunrise_sunset(
            self.birth_dt.year, self.birth_dt.month, self.birth_dt.day,
            self.latitude, self.longitude, self.tz_offset,
        )

        # Exact Vedic-day sunrise/sunset boundaries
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

        sr_jd = datetime_to_jd(self.vedic_sunrise_dt, self.tz_offset)
        ephem_res = resolve_ephemeris(
            jd_ut=self.jd_ut,
            lat_deg=self.latitude,
            lon_deg=self.longitude,
            ayanamsa_mode=self.ayanamsa_mode,
            true_node=self.true_node,
            include_asc=True,
            extra_jds=[sr_jd],
            backend=self.ephemeris_backend,
            external_ephemeris=self.external_ephemeris,
        )
        self.planets = ephem_res["planets"]
        self.ayanamsa_value = ephem_res["ayanamsa"]
        self.ascendant = ephem_res["ascendant"]
        self.asc_sign = self.ascendant["sign_index"]
        self.ephemeris_meta = {
            "backend_requested": ephem_res["backend_requested"],
            "backend_used": ephem_res["backend_used"],
            "fallback_reason": ephem_res["fallback_reason"],
            "package_version": ephem_res["package_version"],
            "ephe_flags_used": ephem_res["ephe_flags_used"],
            "swisseph_wasm_spec": SWISSEPH_WASM_SPEC,
        }
        if ephem_res.get("sun_at_sunrise") is not None:
            self.sun_at_sunrise = ephem_res["sun_at_sunrise"]
        elif ephem_res.get("extras"):
            self.sun_at_sunrise = ephem_res["extras"][0]["planets"]["Sun"]["longitude"]
        else:
            sr_planets, _ = compute_all_planets(sr_jd, self.ayanamsa_mode, true_node=self.true_node)
            self.sun_at_sunrise = sr_planets["Sun"]["longitude"]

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
                "bphs_effect_ratio": dignity_effect_ratio(p, self.planets),
                "combustion": check_combustion(p, self.planets),
                "shashtiamsa": shashtiamsa_info(lon),
                "motion_state": classify_planetary_motion(p, self.planets[p]["speed"], self.planets[p]["degree_in_sign"], self.planets[p]["retrograde"]),
            })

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

        # 2. Panchanga & Avakhada / Tara Chakra
        self.panchanga = compute_panchanga(
            self.birth_dt, self.sunrise_dt, self.sunset_dt,
            self.planets["Sun"]["longitude"], self.planets["Moon"]["longitude"],
            vedic_sunrise_dt=self.vedic_sunrise_dt,
            vedic_sunset_dt=self.vedic_sunset_dt,
        )
        avk = compute_avakhada_and_tara(self.planets["Moon"]["longitude"], self.asc_sign)
        self.avakhada = avk["avakhada"]
        self.tara_chakra = avk["tara_chakra"]

        # 3. 16 Divisional Charts, Vimsopaka Bala & Vaiseshikamsa
        self.vargas = compute_all_vargas(self.ascendant["longitude"], self.planets)
        self.vimsopaka = compute_vimsopaka_bala(self.vargas, planets=self.planets)
        self.hora_strength_bphs7 = compute_hora_strength_bphs7(self.planets)
        self.bhava_d60_d16 = compute_bhava_d60_d16_check(self.asc_sign, self.planets, self.vargas)
        self.vaiseshikamsa = compute_vaiseshikamsa(self.vargas, self.planets)

        # 4. Special Points: Upagrahas, All 5 Kalavelas, Extended Special Lagnas, Chara Karakas, Arudhas, Karakamsa
        self.upagrahas = compute_upagrahas(self.planets["Sun"]["longitude"])
        self.upagraha_afflictions = compute_upagraha_afflictions(self.upagrahas, self.asc_sign, self.planets)
        self.kalavelas = compute_all_kalavelas(
            self.birth_dt, self.sunrise_dt, self.sunset_dt,
            self.latitude, self.longitude, self.tz_offset, self.ayanamsa_mode,
            vedic_sunrise_dt=self.vedic_sunrise_dt,
            vedic_sunset_dt=self.vedic_sunset_dt,
            next_sunrise_dt=self.next_sunrise_dt,
            ephemeris_backend=self.ephemeris_meta['backend_used'],
                    kalavela_school=self.kalavela_school,
        )
        self.special_lagnas = compute_extended_special_lagnas(
            self.birth_dt, self.vedic_sunrise_dt, self.ascendant["longitude"],
            self.sun_at_sunrise, self.planets["Moon"]["longitude"], self.planets,
        )
        self.chara_karakas = compute_chara_karakas(self.planets, scheme=self.karaka_scheme)
        self.arudha_padas = compute_arudha_padas(self.asc_sign, self.planets)
        self.karakamsa = compute_karakamsa_analysis(self.chara_karakas, self.vargas, self.planets)

        # 5. Strengths, Bhava Chalit, Bhava Bala, Ishta/Kashta, Avasthas & Lajjitadi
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
            ayanamsa_mode=self.ayanamsa_mode,
            drig_school=self.drig_school,
        )
        self.ishta_kashta = compute_ishta_kashta(self.shadbala)
        self.bhava_chalit = compute_bhava_chalit(
            self.ascendant["longitude"], self.ascendant["mc_longitude"],
            self.planets, system=self.bhava_system,
        )
        self.bhava_bala = compute_bhava_bala(
            self.bhava_chalit, self.planets, self.shadbala,
            drig_school=self.drig_school, is_day_birth=self.panchanga['is_day_birth'],
        )
        self.avasthas = compute_avasthas(self.planets)
        self.lajjitadi_avasthas = compute_lajjitadi_avasthas(self.asc_sign, self.planets)

        # 6. Ashtakavarga (BAV, Prasthara, Lagna BAV, SAV, Sodhita, Pindas)
        self.ashtakavarga = compute_ashtakavarga(self.asc_sign, self.planets, school=self.ashtakavarga_school)

        # 7. All Dasa Systems (Nakshatra + Rasi + Ayur + Conditional + Sudarshana)
        self.vimshottari = compute_vimshottari(
            self.birth_dt, self.planets["Moon"]["longitude"],
            year_days=self.dasa_year_days, include_pratyantardasa=self.include_pratyantardasa,
        )
        self.running_dasa = find_running_dasa(self.vimshottari, tz_offset=self.tz_offset)
        self.yogini_dasa = compute_yogini_dasa(
            self.birth_dt, self.planets["Moon"]["longitude"], year_days=self.dasa_year_days
        )
        self.chara_dasa = compute_chara_dasa(
            self.birth_dt, self.asc_sign, self.planets,
            year_days=self.dasa_year_days, mode=self.chara_mode,
        )
        asht_app = check_ashtottari_applicability(self.asc_sign, self.planets, self.panchanga)
        self.ashtottari = compute_ashtottari_dasa(
            self.birth_dt, self.planets["Moon"]["longitude"],
            year_days=self.dasa_year_days, applicability=asht_app,
                    ashtottari_mode=self.ashtottari_mode,
        )
        self.running_ashtottari = find_running_dasa(self.ashtottari, tz_offset=self.tz_offset)
        self.narayana_dasa = compute_narayana_dasa(
            self.birth_dt, self.asc_sign, self.planets, year_days=self.dasa_year_days
        )
        self.kalachakra_dasa = compute_kalachakra_dasa(
            self.birth_dt, self.planets["Moon"]["longitude"], year_days=self.dasa_year_days
        )
        self.sudasa = compute_sudasa(
            self.birth_dt, self.special_lagnas["Sree Lagna"]["longitude"], self.planets, year_days=self.dasa_year_days
        )
        self.drigdasa = compute_drigdasa(
            self.birth_dt, self.asc_sign, self.planets, year_days=self.dasa_year_days
        )
        self.shoola_dasa = compute_shoola_dasa(
            self.birth_dt, self.asc_sign, self.planets, year_days=self.dasa_year_days
        )
        self.conditional_dasas = compute_conditional_nakshatra_dasas(
            self.birth_dt, self.asc_sign, self.ascendant["longitude"],
            self.planets, self.panchanga, self.vargas, year_days=self.dasa_year_days,
        )
        self.sudarshana = compute_sudarshana_chakra(self.birth_dt, self.asc_sign, self.planets)

        # 8. Yogas, Kuja Dosha & Longevity
        self.yogas = detect_all_yogas(
            self.asc_sign, self.planets, self.vargas,
            gender=self.gender, is_day_birth=self.panchanga["is_day_birth"],
        )
        self.kuja_dosha = check_kuja_dosha(self.asc_sign, self.planets)
        self.longevity = compute_longevity_and_marakas(
            self.asc_sign, self.planets, self.special_lagnas,
            asc_lon=self.ascendant["longitude"],
            shadbala=self.shadbala,
        )

        # 9. Interpretations, 144 Bhava-Lord-in-House Effects & Classical Remedies
        self.bhava_prosperity_bphs11 = evaluate_bhava_prosperity_bphs11(
            self.asc_sign, self.planets, self.avasthas, self.planetary_wars,
        )
        self.drekkana_body_marks = compute_drekkana_body_marks_bphs12(
            self.ascendant["longitude"], self.planets,
        )
        self.bphs_house_effects = evaluate_houses_1_to_12_bphs(
            self.asc_sign, self.ascendant["longitude"], self.planets,
            vargas=self.vargas, shadbala=self.shadbala, vaiseshikamsa=self.vaiseshikamsa,
        )
        self.upagraha_effects_bphs25 = evaluate_upagrahas_and_pranapada_bphs25(
            self.asc_sign, self.upagrahas, self.kalavelas, self.special_lagnas, self.planets,
        )
        self.shadbala_constituents_bphs27 = evaluate_shadbala_constituents_bphs27(self.shadbala)
        self.saptavargaja_subhanka_bphs28 = compute_saptavargaja_subhanka_bphs28(self.vargas, self.planets)
        self.graha_arudhas_bphs29 = compute_graha_arudhas_bphs29(self.planets)
        self.arudha_upapada_bphs29_30 = evaluate_arudha_and_upapada_bphs29_30(
            self.asc_sign, self.planets, self.arudha_padas, vargas=self.vargas,
        )
        self.paraspara_yogakarakas_bphs32 = detect_paraspara_yogakarakas_bphs32(self.asc_sign, self.planets)
        self.karakamsa_bphs33 = evaluate_karakamsa_bphs33(
            self.chara_karakas, self.vargas, self.planets, arudha_padas=self.arudha_padas,
        )
        self.bphs_yogas_ch34_42 = detect_bphs_yogas_ch34_42(
            self.asc_sign, self.planets, vargas=self.vargas, shadbala=self.shadbala,
            chara_karakas=self.chara_karakas, arudha_padas=self.arudha_padas,
            vaiseshikamsa=self.vaiseshikamsa, panchanga=self.panchanga,
            birth_dt=self.birth_dt, vedic_sunrise_dt=self.vedic_sunrise_dt,
            vedic_sunset_dt=self.vedic_sunset_dt, next_sunrise_dt=self.next_sunrise_dt,
        )
        self.longevity_marakas_bphs43_44 = evaluate_longevity_and_marakas_bphs43_44(
            self.asc_sign, self.ascendant["longitude"], self.planets, shadbala=self.shadbala,
        )
        self.lajjitadi_house_warnings_bphs45 = evaluate_lajjitadi_house_warnings_bphs45(
            self.asc_sign, self.planets, self.lajjitadi_avasthas,
        )
        self.sayanadi_avasthas_bphs45 = compute_sayanadi_avasthas_bphs45(
            self.asc_sign, self.planets, self.birth_dt, self.vedic_sunrise_dt, name=self.name,
        )
        self.bphs_extended_dasas = {
            "kala_dasa": compute_kala_dasa_bphs46(
                self.birth_dt, self.vedic_sunrise_dt, self.vedic_sunset_dt, self.next_sunrise_dt,
                year_days=self.dasa_year_days,
            ),
            "chakra_dasa": compute_chakra_dasa_bphs46(
                self.birth_dt, self.asc_sign, self.planets, self.panchanga["is_day_birth"],
                year_days=self.dasa_year_days,
            ),
            "sthira_dasa": compute_brahma_graha_and_sthira_dasa_bphs46(
                self.birth_dt, self.asc_sign, self.planets, year_days=self.dasa_year_days,
            ),
            "yogardha_dasa": compute_yogardha_dasa_bphs46(
                self.birth_dt, self.asc_sign, self.planets, year_days=self.dasa_year_days,
            ),
            "karaka_dasa": compute_karaka_dasa_bphs46(
                self.birth_dt, self.asc_sign, self.planets, self.chara_karakas, year_days=self.dasa_year_days,
            ),
            "mandooka_dasa": compute_mandooka_dasa_bphs46(
                self.birth_dt, self.asc_sign, self.planets, year_days=self.dasa_year_days,
            ),
            "trikona_dasa": compute_trikona_dasa_bphs46(
                self.birth_dt, self.asc_sign, self.planets, year_days=self.dasa_year_days,
            ),
            "lagnadi_rasi_dasa": compute_lagnadi_rasi_dasa_bphs46(
                self.birth_dt, self.ascendant["longitude"], self.planets["Moon"]["longitude"],
                year_days=self.dasa_year_days,
            ),
            "sandhya_pachaka_dasa": compute_sandhya_and_pachaka_dasa_bphs46(
                self.birth_dt, self.asc_sign, year_days=self.dasa_year_days,
            ),
            "tara_dasa": compute_tara_dasa_bphs46(
                self.birth_dt, self.asc_sign, self.planets, shadbala=self.shadbala, year_days=self.dasa_year_days,
            ),
        }
        self.kalachakra_effects_bphs46_49 = evaluate_kalachakra_effects_bphs46_49(self.kalachakra_dasa, self.planets)
        self.dasa_timing_quality_bphs47_50 = evaluate_dasa_timing_and_quality_bphs47_50(
            self.asc_sign, self.planets, self.vargas, self.shadbala,
        )
        _now_dt = datetime.datetime.now()
        self.vimshottari_5level = compute_vimshottari_5level_bphs61_63(
            self.vimshottari, _now_dt, year_days=self.dasa_year_days,
        )
        _md_val = self.running_dasa.get("mahadasa", "Sun")
        _ad_val = self.running_dasa.get("antardasa", _md_val)
        _md_now = _md_val.get("lord", "Sun") if isinstance(_md_val, dict) else (str(_md_val) if _md_val else "Sun")
        _ad_now = _ad_val.get("lord", _md_now) if isinstance(_ad_val, dict) else (str(_ad_val) if _ad_val else _md_now)
        if _md_now not in self.planets:
            _md_now = self.vimshottari.get("birth_balance_lord", "Sun")
        if _ad_now not in self.planets:
            _ad_now = _md_now
        self.running_antardasa_bphs52_60 = evaluate_antardasa_bphs52_60(
            self.asc_sign, self.planets, _md_now, _ad_now,
        )
        _kcd_p0 = self.kalachakra_dasa["periods"][0] if self.kalachakra_dasa.get("periods") else {"sign_index": 0, "antardasas": []}
        _kcd_ad0_s = SIGNS.index(_kcd_p0["antardasas"][0]["sign"]) if _kcd_p0.get("antardasas") else _kcd_p0["sign_index"]
        self.kalachakra_amsa_bphs64_65 = evaluate_kalachakra_amsa_and_ad_bphs64_65(
            self.planets["Moon"]["longitude"], _kcd_p0["sign_index"], _kcd_ad0_s,
        )
        self.shodhya_pinda_triggers_bphs70 = compute_shodhya_pinda_triggers_bphs70(self.ashtakavarga, self.planets)
        self.ashtakavarga_longevity_bphs71 = compute_ashtakavarga_longevity_bphs71(self.ashtakavarga)
        self.samudaya_ashtakavarga_bphs72 = evaluate_samudaya_ashtakavarga_bphs72(self.asc_sign, self.planets, self.ashtakavarga)
        self.planetary_rays_bphs73 = compute_planetary_rays_bphs73(self.planets)
        self.sudarshana_bphs74 = evaluate_sudarshana_bphs74(self.asc_sign, self.planets, self.vargas)
        self.elements_gunas_bphs76_77 = evaluate_elements_and_gunas_bphs76_77(self.asc_sign, self.planets, self.shadbala)
        self.asceticism_bphs79 = evaluate_asceticism_bphs79(
            self.asc_sign, self.planets, self.vargas, self.shadbala, self.planetary_wars,
        )
        self.female_horoscopy_bphs80 = (
            evaluate_female_horoscopy_bphs80(
                self.asc_sign, self.ascendant["longitude"], self.planets, self.vargas, self.panchanga, self.shadbala,
            ) if str(self.gender).strip().lower().startswith("f") else None
        )
        self.curses_bphs83 = evaluate_curses_bphs83(
            self.asc_sign, self.planets, self.vargas, self.shadbala, kalavelas=self.kalavelas,
        )
        self.inauspicious_births_bphs85_94 = evaluate_inauspicious_births_bphs85_94(
            self.ascendant["longitude"], self.planets, self.panchanga, gender=self.gender,
        )
        self.extended_vargas_pvr6 = compute_extended_vargas_pvr6(self.ascendant["longitude"], self.planets)
        self.graha_arudhas_pvr9 = compute_graha_arudhas_pvr9(self.planets)
        self.paaka_family_lagnas_pvr13 = compute_paaka_and_family_lagnas_pvr13(self.asc_sign, self.planets, self.vargas)
        self.pvr_yogas_ch11_13 = detect_pvr_yogas_ch11_13(
            self.asc_sign, self.planets, self.vargas, self.shadbala, chara_karakas=self.chara_karakas,
        )
        self.rudra_maheswara_pvr14 = compute_rudra_trishoola_maheswara_pvr14(
            self.asc_sign, self.planets, self.chara_karakas, self.special_lagnas,
        )
        self.vimshottari_variations_pvr16 = compute_vimshottari_variations_pvr16(
            self.birth_dt, self.planets["Moon"]["longitude"], self.ascendant["longitude"],
            year_days=self.dasa_year_days,
        )
        self.varga_narayana_dasas_pvr18 = {
            vk: compute_varga_narayana_dasa_pvr18(
                self.birth_dt, self.asc_sign, self.planets, self.vargas[vk]["planets"],
                int(vk.split("-")[1]), year_days=self.dasa_year_days,
            )
            for vk in ("D-4", "D-9", "D-10")
        }
        self.lagna_kendradi_rasi_dasa_pvr19 = compute_lagna_kendradi_rasi_dasa_pvr19(
            self.birth_dt, self.asc_sign, self.planets, year_days=self.dasa_year_days,
        )
        self.niryaana_shoola_dasa_pvr22 = compute_niryaana_shoola_dasa_pvr22(
            self.birth_dt, self.asc_sign, self.planets,
            trishoola_rasis=self.rudra_maheswara_pvr14["trishoola_rasis"],
            year_days=self.dasa_year_days,
        )
        self.relative_shoola_dasas_pvr23 = compute_relative_shoola_dasas_pvr23(
            self.birth_dt, self.asc_sign, self.planets, year_days=self.dasa_year_days,
        )
        self.special_taras_pvr26 = compute_special_taras_pvr26(self.planets["Moon"]["longitude"])
        self.sarvatobhadra_pvr26 = compute_sarvatobhadra_chakra_pvr26(
            self.asc_sign, self.planets, self.panchanga,
        )
        self.fasting_finger_remedies_pvr34 = compute_fasting_and_finger_remedies_pvr34(self.arudha_padas)
        self.phaladeepika_avasthas_pd3 = compute_phaladeepika_avasthas_pd3(self.planets)
        self.chandrakriya_pd4 = compute_chandrakriya_avastha_vela_pd4(self.planets["Moon"]["longitude"])
        self.livelihood_pd5 = compute_livelihood_pd5(self.asc_sign, self.planets, self.vargas)
        self.phaladeepika_yogas_pd6_7 = detect_phaladeepika_yogas_pd6_7(
            self.asc_sign, self.planets, is_day_birth=self.panchanga["is_day_birth"], gender=self.gender,
        )
        self.progeny_sphutas_pd12 = compute_progeny_sphutas_pd12(self.asc_sign, self.planets, gender=self.gender)
        self.longevity_checks_pd13 = compute_longevity_checks_pd13(
            self.ascendant["longitude"], self.asc_sign, self.planets, is_day_birth=self.panchanga["is_day_birth"],
        )
        self.house_rules_pd15 = evaluate_house_rules_pd15(self.asc_sign, self.planets)
        self.transit_vulnerabilities_pd17 = compute_transit_vulnerabilities_pd17(
            self.ascendant["longitude"], self.asc_sign, self.planets, kalavelas=self.kalavelas,
        )
        self.conjunctions_pd18 = evaluate_conjunctions_pd18(self.asc_sign, self.planets)
        self.dasa_quality_pd20 = evaluate_dasa_quality_pd20(self.planets, self.vimshottari)
        self.ashtakavarga_formulas_pd24 = compute_ashtakavarga_formulas_pd24(
            self.asc_sign, self.planets, self.ashtakavarga,
        )
        self.pravrajya_yogas_pd27 = detect_pravrajya_yogas_pd27(
            self.ascendant["longitude"], self.asc_sign, self.planets, shadbala=self.shadbala,
        )
        self.balarishta_cancellations_bj6 = evaluate_balarishta_cancellations_bj6(
            self.asc_sign, self.planets, is_day_birth=self.panchanga["is_day_birth"],
        )
        self.ayurdaya_systems_bj7 = compute_ayurdaya_systems_bj7(
            self.ascendant["longitude"], self.asc_sign, self.planets,
        )
        _bj7_amsa_map = {
            **self.ayurdaya_systems_bj7["satyacharya_amsayurdaya_bj7"]["by_planet"],
            "Lagna": self.ayurdaya_systems_bj7["satyacharya_amsayurdaya_bj7"]["lagna_amsa_years"],
        }
        self.varahamihira_dasa_bj8 = compute_varahamihira_dasa_bj8(
            self.ascendant["longitude"], self.asc_sign, self.planets, self.shadbala, _bj7_amsa_map,
        )
        self.sav_sections_vastu_bj9 = compute_sav_life_sections_and_vastu_bj9(self.ashtakavarga)
        self.varga_karaka_bj15_22 = evaluate_varga_and_karaka_rules_bj15_22(
            self.ascendant["longitude"], self.asc_sign, self.planets,
        )
        self.rising_drekkana_swarupa_bj27 = get_drekkana_swarupa_bj27(self.ascendant["longitude"])
        self.timing_marakas_raman1 = evaluate_timing_and_marakas_raman1(self.asc_sign, self.planets, self.shadbala)
        self.wealth_siblings_raman1 = evaluate_wealth_and_siblings_raman1(
            self.ascendant["longitude"], self.asc_sign, self.planets, self.special_lagnas,
        )
        self.edu_vehicles_progeny_raman1 = evaluate_education_vehicles_progeny_raman1(
            self.ascendant["longitude"], self.asc_sign, self.planets, self.vargas, chara_karakas=self.chara_karakas,
        )
        self.medical_ayurveda_raman1 = evaluate_medical_ayurveda_raman1(
            self.asc_sign, self.planets, self.shadbala, kalavelas=self.kalavelas,
        )
        self.dosha_units_raman2 = compute_dosha_units_raman2(self.asc_sign, self.planets)
        self.marriage_timing_raman2 = evaluate_marriage_timing_raman2(
            self.ascendant["longitude"], self.asc_sign, self.planets, self.vargas,
        )
        self.chidra_maraka_units_raman2 = compute_chidra_and_maraka_units_raman2(
            self.ascendant["longitude"], self.asc_sign, self.planets, self.vargas, kalavelas=self.kalavelas,
        )
        self.foreign_travel_father_raman2 = evaluate_foreign_travel_and_father_raman2(
            self.ascendant["longitude"], self.asc_sign, self.planets,
        )
        self.profession_raman2 = evaluate_profession_raman2(
            self.ascendant["longitude"], self.asc_sign, self.planets, self.vargas, self.shadbala, chara_karakas=self.chara_karakas,
        )
        self.gains_expenses_moksha_raman2 = evaluate_gains_expenses_moksha_raman2(
            self.asc_sign, self.planets, self.vargas, chara_karakas=self.chara_karakas,
        )
        self.interpretations = generate_interpretations(
            self.asc_sign, self.planets, self.ashtakavarga,
            self.shadbala, self.yogas, self.running_dasa,
            bhava_chalit=self.bhava_chalit,
        )
        self.bhava_lord_effects = compute_bhava_lord_effects(self.asc_sign, self.planets, self.shadbala)
        self.remedies = compute_remedies(
            self.asc_sign, self.planets, self.shadbala,
            self.interpretations["functional_nature"], self.karakamsa,
        )

    # --- Dynamic / On-Demand Computations ---

        # Tier-1 Research & Data-Science Analytics (v2.25.0)
        _run_md_lord = self.vimshottari_5level["mahadasa"]["lord"]
        self.seshadri_iyer_yogi = compute_seshadri_iyer_yogi_zero_rasi(
            self.planets, self.asc_sign, self.panchanga, running_md_lord=_run_md_lord,
        )
        self.pushkara_patel = compute_pushkara_and_64th_navamsa_patel(
            self.ascendant["longitude"], self.planets,
        )
        self.kn_rao_marriage_timing = compute_kn_rao_marriage_timing(self)
        self.data_science_analytics = compute_data_science_analytics(self)

    def get_svg_chart(self, varga_key: str = "D-1", style: str = "north", size: int = 360, theme: str = "celestial") -> str:
        vc = self.vargas[varga_key]
        retro = {p: self.planets[p]["retrograde"] for p in PLANETS_9}
        title = f"{varga_key} {vc['name']}"
        if style.lower().startswith("s"):
            return render_south_indian_svg(title, vc["asc_sign"], vc["planets"], retro, size=size, theme=theme)
        return render_north_indian_svg(title, vc["asc_sign"], vc["planets"], retro, size=size, theme=theme)

    def get_sudarshana_svg(self, size: int = 360, theme: str = "celestial") -> str:
        return render_sudarshana_svg(self.asc_sign, self.planets, size=size, theme=theme)

    def get_book_predictions(self, transit_dict: dict = None, varshaphal_dict: dict = None, match_res: dict = None) -> dict:
        """Compute full book-backed predictions for every tab across all 7 audited classics."""
        return build_all_tab_predictions(self, transit_dict=transit_dict, varshaphal_dict=varshaphal_dict, match_res=match_res)

    def predictions_text_report(self, tab: str = "all", transit_dict: dict = None, varshaphal_dict: dict = None) -> str:
        """Plain-text full book-backed predictions report (for CLI --predictions)."""
        p = self.get_book_predictions(transit_dict=transit_dict, varshaphal_dict=varshaphal_dict)
        tb = (tab or "all").strip().lower()
        lines = ["=" * 78, f"  FULL CLASSICAL BOOK PREDICTIONS — {self.name.upper()} [tab={tb}]", "=" * 78]
        if tb in ("all", "overview"):
            ov = p["overview"]
            lines += [
                "", "[TAB 1 — OVERVIEW: LAGNA, MOON, SUN, NAKSHATRA & 9 PLANETS]",
                f"  Lagna ({ov['lagna_sign']}) Mental   : {ov['lagna_mental']}",
                f"  Lagna Physical        : {ov['lagna_physical']}",
                f"  Lagna General         : {ov['lagna_general']}",
                f"  {ov['moon_sign_prediction']}",
                f"  {ov['sun_sign_prediction']}",
                f"  Janma Nakshatra       : {ov['janma_nakshatra_prediction']}",
                f"  Rising Drekkana       : {ov['rising_drekkana_prediction']}",
            ]
            for x in ov["planetary_house_predictions"]:
                lines.append(f"  * {x['planet']:<8} in H{x['house']:>2} ({x['sign']}, {x['dignity']}): {x['prediction']}")
        if tb in ("all", "vargas"):
            vg = p["vargas"]
            lines += ["", "[TAB 3 — 16+4 DIVISIONAL CHARTS]", f"  {vg['vargottama_prediction']}", f"  {vg['brihat_jataka_ch21_dignity_summary']}"]
            for x in vg["by_varga"]:
                lines.append(f"  * {x['varga']:<4} [{x['tone']}]: {x['prediction']}")
        if tb in ("all", "strength"):
            st = p["strength"]
            lines += ["", "[TAB 4 — SHADBALA, BHAVA BALA & AVASTHAS]", f"  {st['headline_prediction']}", f"  {st['planetary_rays_prediction']}"]
            for x in st["by_planet"]:
                lines.append(f"  * {x['planet']:<8}: {x['prediction']}")
        if tb in ("all", "ashtaka"):
            av = p["ashtaka"]
            lines += ["", "[TAB 5 — ASHTAKAVARGA]", f"  {av['house_power_prediction']}", f"  {av['life_stages_prediction']}", f"  {av['prosperity_and_ages_prediction']}", f"  {av['vastu_prediction']}"]
        if tb in ("all", "dasas"):
            da = p["dasas"]
            lines += ["", "[TAB 6 — DASAS]", f"  {da['running_5level_prediction']}", f"  {da['kalachakra_prediction']}"]
            for m in da["mahadasa_predictions"]:
                lines.append(f"  * {m['lord']:<8} ({m['span']}): {m['prediction']}")
        if tb in ("all", "yogas"):
            yg = p["yogas"]
            lines += ["", "[TAB 7 — EXTENDED BOOK YOGAS & TIMING]", f"  {yg['timing_principle']}"]
            for y in yg["additional_book_yogas"]:
                lines.append(f"  * [{y['source']}] {y['name']} ({y['timing']}): {y['effect']}")
        if tb in ("all", "special"):
            sp = p["special"]
            lines += ["", "[TAB 8 — SPECIAL POINTS & ARUDHAS]", f"  {sp['atmakaraka_karakamsa_prediction']}", f"  {sp['arudha_upapada_prediction']}", f"  {sp['special_lagnas_prediction']}"]
        if tb in ("all", "houses"):
            lines += ["", "[TAB 9 — COMPLETE 12-HOUSE BOOK PREDICTIONS]"]
            for hb in p["houses"]["by_house"]:
                lines.append(f"  House {hb['house']:>2} ({hb['bhava_name']} — {hb['prosperity_verdict']}): {hb['lord_in_house_bphs24']} | {hb['special_book_insight']} [Activators: {', '.join(hb['timing_activators'])}]")
        if tb in ("all", "transits") and p["transits"].get("gochara_predictions"):
            lines += ["", "[TAB 10 — GOCHARA TRANSITS & SADE SATI]", f"  {p['transits']['sade_sati_guidance']}"]
            for x in p["transits"]["gochara_predictions"]:
                lines.append(f"  * {x['planet']:<8} H{x['house_from_moon']:>2}(Mo) [{x['verdict']}]: {x['prediction']}")
        if tb in ("all", "varshaphal") and p["varshaphal"]:
            vp = p["varshaphal"]
            lines += ["", f"[TAB 11 — VARSHAPHAL {vp['year']}]", f"  {vp['muntha_prediction']}", f"  {vp['year_lord_prediction']}", f"  {vp['tajaka_yoga_summary']}"]
        if tb in ("all", "compat"):
            lines += ["", "[TAB 12 — MARRIAGE & COMPATIBILITY]", f"  {p['compat']['natal_marriage_forecast']}"]
        if tb in ("all", "remedies"):
            re_p = p["remedies"]
            lines += ["", "[TAB 13 — REMEDIES & SPIRITUAL PATH]", f"  {re_p['spiritual_path_prediction']}", f"  {re_p['fasting_and_gem_prediction']}", f"  {re_p['shanti_outcome']}"]
        lines.append("=" * 78)
        return "\n".join(lines)

    def research_text_report(self) -> str:
        """Plain-text report of Tier-1 Research (Seshadri Iyer, C.S. Patel, K.N. Rao) & Data-Science Analytics."""
        ds = self.data_science_analytics
        se = self.seshadri_iyer_yogi
        pu = self.pushkara_patel
        kn = self.kn_rao_marriage_timing
        lines = [
            "=" * 78,
            f"  TIER-1 RESEARCH & DATA-SCIENCE ANALYTICS REPORT — {self.name.upper()}",
            "=" * 78,
            "",
            "[1] CALIBRATED MULTI-BOOK ENSEMBLE INDICES (0–100) & PERCENTILES",
        ]
        for e in ds["ensemble_indices"]:
            lines.append(f"  * {e['domain']:<30s}: {e['score']:5.1f}/100 ({e['band']})")
        lines.append("  Population Percentiles: " + " | ".join(f"{v['label']}={v['value']} ({v['percentile']:.0f}%ile)" for v in ds["percentiles"].values()))
        lines += ["", "[2] 2D PLANETARY POWER QUADRANT (HORSEPOWER vs. HARMONY)"]
        for q in ds["power_quadrant"]:
            lines.append(f"  * {q['planet']:<8s}: Shadbala={q['shadbala_rupas']:.2f}R ({q['horsepower_ratio']:.2f}x, {q['shadbala_percentile']:.0f}%ile) | Harmony={q['harmony_score']:.1f}/100 -> {q['quadrant']}")
        lines += [
            "",
            "[3] H.R. SESHADRI IYER: YOGI, AVAYOGI & DAGDHA (ZERO) RASIS",
            f"  Yogi={se['yogi_planet']} ({se['yogi_point_formatted']}, {se['yogi_nakshatra']}) | Dup Yogi={se['duplicate_yogi']} | Avayogi={se['avayogi_planet']} ({se['avayogi_nakshatra']})",
            f"  Zero (Dagdha) Rasis (Tithi #{se['tithi_in_paksha']}): {', '.join(se['zero_rasis']) or 'None'} | Zero-Strained Planets: {', '.join(se['zero_afflicted_planets']) or 'None'}",
            "",
            "[4] C.S. PATEL: PUSHKARA NAVAMSAS, BHAGAS & 64TH NAVAMSA",
            f"  Active Pushkara Navamsas ({pu['active_pushkara_count']}): " + (", ".join(f"{x['body']}({x['sign']}->{x['navamsa_sign']})" for x in pu["pushkara_navamsa_hits"] if not x["dusthana_cancelled"]) or "None"),
            f"  Pushkara Bhaga Hits (±1°): " + (", ".join(f"{x['body']}({x['degree']}° {x['sign']})" for x in pu["pushkara_bhaga_hits"]) or "None"),
            f"  64th Navamsa -> Lagna: {pu['navamsa_64th']['from_lagna']['rasi_sign']} D-9 {pu['navamsa_64th']['from_lagna']['navamsa_sign']} ({pu['navamsa_64th']['from_lagna']['navamsa_lord']}) | Moon: {pu['navamsa_64th']['from_moon']['rasi_sign']} D-9 {pu['navamsa_64th']['from_moon']['navamsa_sign']} ({pu['navamsa_64th']['from_moon']['navamsa_lord']}) | Sun: {pu['navamsa_64th']['from_sun']['rasi_sign']} D-9 {pu['navamsa_64th']['from_sun']['navamsa_sign']} ({pu['navamsa_64th']['from_sun']['navamsa_lord']})",
            "",
            "[5] K.N. RAO DOUBLE-TRANSIT MARRIAGE TIMING SCANNER",
            f"  Vivah Saham: {kn['vivah_saham']['formatted']} ({kn['vivah_saham']['formula']}) | DK(7): {kn['darakaraka_7scheme']['planet']} ({kn['darakaraka_7scheme']['rasi']} / D-9 {kn['darakaraka_7scheme']['d9_sign']}) | Peak Years: {', '.join(str(y) for y in kn['peak_years']) or 'None in default span'}",
        ]
        for w in [x for x in kn["windows"] if x["score_out_of_6"] >= 4][:6]:
            lines.append(f"  * {w['year']} (Age {w['age']:>2}): {w['vimshottari']:<15s} | Chara={w['chara_md']:<11s} | {w['score_out_of_6']}/6 [{w['tier']}] ({', '.join(w['parameters_met'])})")
        lines.append("=" * 78)
        return "\n".join(lines)

    def get_transits(self, transit_dt: datetime.datetime = None) -> dict:
        return compute_transits(
            self.asc_sign, self.planets, self.ashtakavarga,
            transit_dt=transit_dt, tz_offset=self.tz_offset,
            ayanamsa_mode=self.ayanamsa_mode, true_node=self.true_node,
            ephemeris_backend=self.ephemeris_backend,
                    rahu_latta_offset=self.rahu_latta_offset,
        )

    def get_sade_sati_timeline(self, years_span: int = 100) -> list:
        return compute_sade_sati_timeline(
            self.birth_dt, self.planets["Moon"]["sign_index"],
            tz_offset=self.tz_offset, ayanamsa_mode=self.ayanamsa_mode, years_span=years_span,
        )

    def get_varshaphal(self, target_year: int = None) -> dict:
        return compute_varshaphal(
            self.birth_dt, self.asc_sign,
            self.planets["Sun"]["longitude"], self.planets["Moon"]["longitude"],
            self.latitude, self.longitude, self.tz_offset,
            target_year=target_year, ayanamsa_mode=self.ayanamsa_mode, true_node=self.true_node,
            ephemeris_backend=self.ephemeris_backend,
        )

    def get_muhurta(self, target_date: datetime.date = None) -> dict:
        if target_date is None:
            target_date = datetime.date.today()
        return compute_muhurta_windows(target_date, self.latitude, self.longitude, self.tz_offset)

    def get_birthtime_sensitivity(self, offsets_min: tuple = (-10, -5, -2, 0, 2, 5, 10)) -> list:
        return compute_birthtime_sensitivity(
            self.birth_dt, self.tz_offset, self.latitude, self.longitude,
            ayanamsa_mode=self.ayanamsa_mode, offsets_min=offsets_min,
            ephemeris_backend=self.ephemeris_meta['backend_used'],
        )

    def match_with(self, partner_chart) -> dict:
        return compute_ashtakoota_match(self, partner_chart)

    def get_guidance(self) -> dict:
        from .guidance import build_personalized_walkthrough
        return build_personalized_walkthrough(self.to_dict())

    def get_candid_report(self, transit_dt: datetime.datetime = None) -> dict:
        """Return the genuine, unfiltered, zero-sugarcoating classical Jyotish audit."""
        tr = self.get_transits(transit_dt) if transit_dt is not None else self.get_transits()
        return build_candid_astrologer_report(self.to_dict(), transit_dict=tr)

    def to_dict(self) -> dict:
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
                "ashtakavarga_school": self.ashtakavarga_school,
                "chara_mode": self.chara_mode,
                "drig_school": self.drig_school,
                "bhava_system": self.bhava_system,
                "dasa_year_type": self.dasa_year_type,
                "dasa_year_days": self.dasa_year_days,
                "kalavela_school": self.kalavela_school,
                "ashtottari_mode": self.ashtottari_mode,
                "rahu_latta_offset": self.rahu_latta_offset,
                "ephemeris_backend_requested": self.ephemeris_meta["backend_requested"],
                "ephemeris_backend_used": self.ephemeris_meta["backend_used"],
                "ephemeris_fallback_reason": self.ephemeris_meta["fallback_reason"],
                "ephemeris_flags_used": self.ephemeris_meta["ephe_flags_used"],
                "swisseph_wasm_spec": self.ephemeris_meta["swisseph_wasm_spec"],
                "swisseph_wasm_version": self.ephemeris_meta["package_version"],
            },
            "ascendant": self.ascendant,
            "panchanga": self.panchanga,
            "avakhada": self.avakhada,
            "tara_chakra": self.tara_chakra,
            "planets": self.planets,
            "vargas": self.vargas,
            "vimsopaka": self.vimsopaka,
            "vaiseshikamsa": self.vaiseshikamsa,
            "special_lagnas": self.special_lagnas,
            "upagrahas": self.upagrahas,
            "upagraha_afflictions": self.upagraha_afflictions,
            "hora_strength_bphs7": self.hora_strength_bphs7,
            "bhava_d60_d16": self.bhava_d60_d16,
            "bhava_prosperity_bphs11": self.bhava_prosperity_bphs11,
            "drekkana_body_marks": self.drekkana_body_marks,
            "bphs_house_effects": self.bphs_house_effects,
            "upagraha_effects_bphs25": self.upagraha_effects_bphs25,
            "shadbala_constituents_bphs27": self.shadbala_constituents_bphs27,
            "saptavargaja_subhanka_bphs28": self.saptavargaja_subhanka_bphs28,
            "graha_arudhas_bphs29": self.graha_arudhas_bphs29,
            "arudha_upapada_bphs29_30": self.arudha_upapada_bphs29_30,
            "paraspara_yogakarakas_bphs32": self.paraspara_yogakarakas_bphs32,
            "karakamsa_bphs33": self.karakamsa_bphs33,
            "bphs_yogas_ch34_42": self.bphs_yogas_ch34_42,
            "longevity_marakas_bphs43_44": self.longevity_marakas_bphs43_44,
            "lajjitadi_house_warnings_bphs45": self.lajjitadi_house_warnings_bphs45,
            "sayanadi_avasthas_bphs45": self.sayanadi_avasthas_bphs45,
            "bphs_extended_dasas": self.bphs_extended_dasas,
            "kalachakra_effects_bphs46_49": self.kalachakra_effects_bphs46_49,
            "dasa_timing_quality_bphs47_50": self.dasa_timing_quality_bphs47_50,
            "vimshottari_5level": self.vimshottari_5level,
            "running_antardasa_bphs52_60": self.running_antardasa_bphs52_60,
            "kalachakra_amsa_bphs64_65": self.kalachakra_amsa_bphs64_65,
            "shodhya_pinda_triggers_bphs70": self.shodhya_pinda_triggers_bphs70,
            "ashtakavarga_longevity_bphs71": self.ashtakavarga_longevity_bphs71,
            "samudaya_ashtakavarga_bphs72": self.samudaya_ashtakavarga_bphs72,
            "planetary_rays_bphs73": self.planetary_rays_bphs73,
            "sudarshana_bphs74": self.sudarshana_bphs74,
            "elements_gunas_bphs76_77": self.elements_gunas_bphs76_77,
            "asceticism_bphs79": self.asceticism_bphs79,
            "female_horoscopy_bphs80": self.female_horoscopy_bphs80,
            "curses_bphs83": self.curses_bphs83,
            "inauspicious_births_bphs85_94": self.inauspicious_births_bphs85_94,
            "extended_vargas_pvr6": self.extended_vargas_pvr6,
            "graha_arudhas_pvr9": self.graha_arudhas_pvr9,
            "paaka_family_lagnas_pvr13": self.paaka_family_lagnas_pvr13,
            "pvr_yogas_ch11_13": self.pvr_yogas_ch11_13,
            "rudra_maheswara_pvr14": self.rudra_maheswara_pvr14,
            "vimshottari_variations_pvr16": self.vimshottari_variations_pvr16,
            "varga_narayana_dasas_pvr18": self.varga_narayana_dasas_pvr18,
            "lagna_kendradi_rasi_dasa_pvr19": self.lagna_kendradi_rasi_dasa_pvr19,
            "niryaana_shoola_dasa_pvr22": self.niryaana_shoola_dasa_pvr22,
            "relative_shoola_dasas_pvr23": self.relative_shoola_dasas_pvr23,
            "special_taras_pvr26": self.special_taras_pvr26,
            "sarvatobhadra_pvr26": self.sarvatobhadra_pvr26,
            "fasting_finger_remedies_pvr34": self.fasting_finger_remedies_pvr34,
            "phaladeepika_avasthas_pd3": self.phaladeepika_avasthas_pd3,
            "chandrakriya_pd4": self.chandrakriya_pd4,
            "livelihood_pd5": self.livelihood_pd5,
            "phaladeepika_yogas_pd6_7": self.phaladeepika_yogas_pd6_7,
            "progeny_sphutas_pd12": self.progeny_sphutas_pd12,
            "longevity_checks_pd13": self.longevity_checks_pd13,
            "house_rules_pd15": self.house_rules_pd15,
            "transit_vulnerabilities_pd17": self.transit_vulnerabilities_pd17,
            "conjunctions_pd18": self.conjunctions_pd18,
            "dasa_quality_pd20": self.dasa_quality_pd20,
            "ashtakavarga_formulas_pd24": self.ashtakavarga_formulas_pd24,
            "pravrajya_yogas_pd27": self.pravrajya_yogas_pd27,
            "balarishta_cancellations_bj6": self.balarishta_cancellations_bj6,
            "ayurdaya_systems_bj7": self.ayurdaya_systems_bj7,
            "varahamihira_dasa_bj8": self.varahamihira_dasa_bj8,
            "sav_sections_vastu_bj9": self.sav_sections_vastu_bj9,
            "varga_karaka_bj15_22": self.varga_karaka_bj15_22,
            "rising_drekkana_swarupa_bj27": self.rising_drekkana_swarupa_bj27,
            "timing_marakas_raman1": self.timing_marakas_raman1,
            "wealth_siblings_raman1": self.wealth_siblings_raman1,
            "edu_vehicles_progeny_raman1": self.edu_vehicles_progeny_raman1,
            "medical_ayurveda_raman1": self.medical_ayurveda_raman1,
            "dosha_units_raman2": self.dosha_units_raman2,
            "marriage_timing_raman2": self.marriage_timing_raman2,
            "chidra_maraka_units_raman2": self.chidra_maraka_units_raman2,
            "foreign_travel_father_raman2": self.foreign_travel_father_raman2,
            "profession_raman2": self.profession_raman2,
            "gains_expenses_moksha_raman2": self.gains_expenses_moksha_raman2,
            "kalavelas": self.kalavelas,
            "chara_karakas": self.chara_karakas,
            "arudha_padas": self.arudha_padas,
            "karakamsa": self.karakamsa,
            "aspects": self.aspects,
            "lagna_argala": self.lagna_argala,
            "planetary_wars": self.planetary_wars,
            "shadbala": self.shadbala,
            "ishta_kashta": self.ishta_kashta,
            "bhava_chalit": self.bhava_chalit,
            "bhava_bala": self.bhava_bala,
            "avasthas": self.avasthas,
            "lajjitadi_avasthas": self.lajjitadi_avasthas,
            "ashtakavarga": self.ashtakavarga,
            "running_dasa": self.running_dasa,
            "vimshottari": self.vimshottari,
            "ashtottari": self.ashtottari,
            "running_ashtottari": self.running_ashtottari,
            "yogini_dasa": self.yogini_dasa,
            "chara_dasa": self.chara_dasa,
            "narayana_dasa": self.narayana_dasa,
            "kalachakra_dasa": self.kalachakra_dasa,
            "sudasa": self.sudasa,
            "drigdasa": self.drigdasa,
            "shoola_dasa": self.shoola_dasa,
            "conditional_dasas": self.conditional_dasas,
            "sudarshana": self.sudarshana,
            "yogas": self.yogas,
            "kuja_dosha": self.kuja_dosha,
            "longevity": self.longevity,
            "interpretations": self.interpretations,
            "bhava_lord_effects": self.bhava_lord_effects,
            "remedies": self.remedies,
            "seshadri_iyer_yogi": self.seshadri_iyer_yogi,
            "pushkara_patel": self.pushkara_patel,
            "kn_rao_marriage_timing": self.kn_rao_marriage_timing,
            "data_science_analytics": self.data_science_analytics,
            "book_predictions": self.get_book_predictions(),
        })

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    def text_report(self) -> str:
        lines = []
        lines.append("=" * 78)
        lines.append(f"  VEDIC HOROSCOPE REPORT (JYOTISH) — {self.name.upper()} ({self.gender})")
        lines.append("=" * 78)
        tz_label = f"{self.tz_name}, UTC{self.tz_offset:+.2f}" if self.tz_name else f"UTC{self.tz_offset:+.2f}"
        lines.append(f"  Birth Date/Time : {self.birth_dt.strftime('%Y-%m-%d %H:%M:%S')} ({tz_label})")
        lines.append(f"  Birth Place     : {self.place} (Lat {self.latitude:.4f}, Lon {self.longitude:.4f})")
        lines.append(f"  Ayanamsa        : {self.ayanamsa_mode.title()} ({dms_str(self.ayanamsa_value)})")
        ep_note = f" ({self.ephemeris_meta['fallback_reason'][:80]}...)" if self.ephemeris_meta.get("fallback_reason") else ""
        lines.append(f"  Ephemeris       : {self.ephemeris_meta['backend_used']} [requested={self.ephemeris_meta['backend_requested']}]{ep_note}")
        lines.append(f"  Lagna (Asc)     : {self.ascendant['formatted']} | {self.ascendant['nakshatra']} Pada {self.ascendant['pada']}")
        lines.append(f"  Sunrise / Sunset: {self.panchanga['sunrise']} / {self.panchanga['sunset']} ({'Day' if self.panchanga['is_day_birth'] else 'Night'} Birth)")
        lines.append(f"  Avakhada        : Gana={self.avakhada['gana']}, Yoni={self.avakhada['yoni']}, Nadi={self.avakhada['nadi']}, Varna={self.avakhada['varna']}, Vashya={self.avakhada['vashya']}, Syllable={self.avakhada['name_syllable']}")
        lines.append("")

        p = self.panchanga
        lines.append("--- PANCHANGA ---")
        lines.append(f"  Vara      : {p['vara']['name']} ({p['vara']['sanskrit']}, Lord: {p['vara']['lord']}) | Equal Hora: {p['hora']['lord']} | Solar Hora: {p['hora']['solar_unequal_lord']}")
        lines.append(f"  Tithi     : {p['tithi']['name']} (Lord: {p['tithi']['lord']}, {p['tithi']['percent_remaining']}% left)")
        lines.append(f"  Nakshatra : {p['nakshatra']['name']} Pada {p['nakshatra']['pada']} (Lord: {p['nakshatra']['lord']}, Deity: {p['nakshatra']['deity']})")
        lines.append(f"  Yoga      : {p['yoga']['name']} | Karana: {p['karana']['name']}")
        lines.append("")

        retro = {pl: self.planets[pl]["retrograde"] for pl in PLANETS_9}
        lines.append(render_south_indian_ascii("D-1 Rasi", self.asc_sign, self.vargas["D-1"]["planets"], retro))
        lines.append("")
        lines.append(render_south_indian_ascii("D-9 Navamsa", self.vargas["D-9"]["asc_sign"], self.vargas["D-9"]["planets"], retro))
        lines.append("")

        lines.append("--- PLANETARY POSITIONS (NIRAYANA) ---")
        lines.append(f"  {'Planet':<9} {'Longitude':<15} {'H':>2} {'Ch':>2} {'Nakshatra':<17} {'Pd':>2} {'Dignity':<22} {'Flags'}")
        lines.append("  " + "-" * 76)
        for pl in PLANETS_9:
            d = self.planets[pl]
            ch_h = self.bhava_chalit["planet_houses"][pl]["chalit_house"]
            flags = []
            if d["retrograde"] and pl not in ("Sun", "Moon"): flags.append("R")
            elif pl in ("Rahu", "Ketu"): flags.append("Direct")
            if d["combustion"]["combust"]: flags.append("Combust")
            if self.vimsopaka[pl]["vargottama"]: flags.append("Vargottama")
            if ch_h != d["house"]: flags.append(f"Ch->H{ch_h}")
            lines.append(
                f"  {pl:<9} {d['formatted']:<15} {d['house']:>2} {ch_h:>2} {d['nakshatra']:<17} {d['pada']:>2} "
                f"{d['dignity']:<22} {','.join(flags)}"
            )
        lines.append("")

        lines.append("--- SHADBALA, ISHTA/KASHTA & BHAVA BALA ---")
        lines.append(f"  {'Planet':<9} {'Sthana':>7} {'Dig':>6} {'Kala':>7} {'Chesta':>7} {'Naisar':>7} {'Drig':>7} | {'Rupas':>6} {'Ishta':>6} {'Kashta':>6}")
        for pl in PLANETS_7:
            sb = self.shadbala[pl]
            ik = self.ishta_kashta[pl]
            lines.append(
                f"  {pl:<9} {sb['sthana_bala']:>7.1f} {sb['dig_bala']:>6.1f} {sb['kala_bala']:>7.1f} "
                f"{sb['chesta_bala']:>7.1f} {sb['naisargika_bala']:>7.1f} {sb['drig_bala']:>7.1f} | "
                f"{sb['total_rupas']:>6.2f} {ik['ishta']:>6.1f} {ik['kashta']:>6.1f}"
            )
        top_b = sorted(self.bhava_bala, key=lambda x: x["rank"])[:3]
        lines.append("  Top 3 Strongest Houses (Bhava Bala): " + ", ".join(f"H{b['house']} ({b['total_rupas']:.2f}R)" for b in top_b))
        lines.append("")

        lines.append(f"--- SARVASHTAKAVARGA (SAV = {self.ashtakavarga['sav_total']}, School: {self.ashtakavarga['school'].title()}) ---")
        sav_h = " ".join(f"H{h}:{self.ashtakavarga['sav_by_house'][h]}" for h in range(1, 13))
        lines.append(f"  By House: {sav_h}")
        lines.append("")

        lines.append(f"--- CLASSICAL YOGAS DETECTED ({len(self.yogas)}) ---")
        for y in self.yogas:
            lines.append(f"  * [{y['category']}] {y['name']} ({', '.join(y['planets'])}): {y['description']}")
        lines.append(f"  * Kuja Dosha: {self.kuja_dosha['verdict']} (Mars H{self.kuja_dosha['mars_house_from_lagna']} Lagna, H{self.kuja_dosha['mars_house_from_moon']} Moon)")
        lines.append("")

        lines.append("--- DASA SUMMARY ---")
        lines.append(f"  Vimshottari : {self.interpretations['dasa_reading']}")
        ash_app = "Applicable" if self.ashtottari["applicability"]["applicable"] else "Conditional"
        lines.append(f"  Ashtottari  : ({ash_app}) {self.running_ashtottari['mahadasa']} / {self.running_ashtottari['antardasa']}")
        lines.append(f"  Narayana    : Seed {self.narayana_dasa['seed']} ({self.narayana_dasa['progression']}, {self.narayana_dasa['direction']})")
        lines.append(f"  Kalachakra  : {self.kalachakra_dasa['group']} | Deha={self.kalachakra_dasa['deha']} | Jeeva={self.kalachakra_dasa['jeeva']} (Paramayush {self.kalachakra_dasa['paramayush']}y)")
        lines.append(f"  Karakamsa   : {self.karakamsa['karakamsa_sign']} (AK={self.karakamsa['atmakaraka']}) | Ishta Devata: {self.karakamsa['ishta_devata']['deity']}")
        lines.append("")

        tp = self.longevity["three_pairs"]
        lines.append("--- LONGEVITY & 12-HOUSE JUDGMENT ---")
        sy = self.longevity["synthesized"]
        lines.append(f"  Synthesized: {sy['compartment']} ({sy['range']}) | Three Pairs: {tp['compartment']} (Raw: {tp['raw_compartment']}, Kaksha {tp['kaksha_adjustment']:+d}) | Pindayu: {self.longevity['pindayurdaya_estimate']['total_years']}y | Amsayu: {self.longevity['amsayurdaya_estimate']['total_years']}y | Naisargayu: {self.longevity['naisargayurdaya_estimate']['total_years']}y")
        for hj in self.interpretations["house_judgments"]:
            lines.append(f"  House {hj['house']:>2} ({hj['bhava_name']}): {hj['summary']}")
        lines.append("")
        lines.append("--- 7-BOOK CLASSICAL LIBRARY HIGHLIGHTS (BPHS, PVR, PD, BJ, RAMAN) ---")
        lines.append(f"  BPHS (Vols 1-2)   : Rays={self.planetary_rays_bphs73['total_rays']:.2f} | Element={self.elements_gunas_bphs76_77['dominant_element']} | Guna={self.elements_gunas_bphs76_77['dominant_guna']} | AV Longevity={self.ashtakavarga_longevity_bphs71['total_years']:.2f}y | Running AD={self.running_antardasa_bphs52_60['verdict']}")
        lines.append(f"  PVR Integrated    : Paaka={self.paaka_family_lagnas_pvr13['paaka_lagna']['sign']} | Rudra={self.rudra_maheswara_pvr14['rudra']} | Maheswara={self.rudra_maheswara_pvr14['maheswara']} | UL Fast={self.fasting_finger_remedies_pvr34['marriage_fasting_day']['recommended_weekday']} | A10 Fast={self.fasting_finger_remedies_pvr34['career_fasting_day']['recommended_weekday']}")
        lines.append(f"  Phaladeepika      : Chandrakriya=#{self.chandrakriya_pd4['chandrakriya']['number']} | Beeja={self.progeny_sphutas_pd12['beeja_sphuta_male']['formatted']} | Kshetra={self.progeny_sphutas_pd12['kshetra_sphuta_female']['formatted']} | Santhana Tithi=#{self.progeny_sphutas_pd12['santhana_tithi']['tithi_number']} | AV Ayurdaya={self.ashtakavarga_formulas_pd24['ashtakavarga_ayurdaya_v27_32']['total_years']}y")
        lines.append(f"  Brihat Jataka     : Drekkana #{self.rising_drekkana_swarupa_bj27['index_1_to_36']} ({self.rising_drekkana_swarupa_bj27['label']}) | Pindayu={self.ayurdaya_systems_bj7['pindayurdaya_bj7']['total_years_navamsa_lagna']:.2f}y | Satyacharya Amsayu={self.ayurdaya_systems_bj7['satyacharya_amsayurdaya_bj7']['total_years']:.2f}y | SAV Best={self.sav_sections_vastu_bj9['three_life_sections']['strongest_section']}")
        lines.append(f"  B.V. Raman (1-2)  : Indu={self.wealth_siblings_raman1['indu_lagna_wealth_ch5']['indu_sign']} | Career={self.profession_raman2['primary_vocational_planet']} ({self.profession_raman2['career_category']}) | Dosha={self.dosha_units_raman2['total_dosha_units']}u | 64th Navamsa(Mo)={self.chidra_maraka_units_raman2['seven_chidra_grahas_p111']['6_64th_navamsa_from_moon_lord']} | Paradesa={self.foreign_travel_father_raman2['paradesa_saham_p229']['sign']}")
        lines.append("=" * 78)
        return "\n".join(lines)

    def classical_text_report(self, book: str = "all") -> str:
        """Full, untruncated plain-English classical library report across all 7 audited books (filterable by book)."""
        bk = (book or "all").strip().lower()
        lines = [
            "=" * 78,
            f"  7-BOOK CLASSICAL JYOTISH FULL REPORT — {self.name.upper()} [filter={bk}]",
            "=" * 78,
        ]

        if bk in ("all", "bphs"):
            v5 = self.vimshottari_5level
            rad = self.running_antardasa_bphs52_60
            lines.append("")
            lines.append("[BOOKS 1 & 2] BRIHAT PARASHARA HORA SHASTRA (BPHS Vols. 1 & 2 — 97 Chapters)")
            lines.append("  What this covers: Foundational rays, planetary moods (Sayanadi), 5-level timing, 12-house")
            lines.append("  prosperity/verses, Arudha/Upapada, Upagrahas, extended Dasas, Shodhya Pinda & Shanti.")
            lines.append(f"  5-Level Vimshottari : MD={v5['mahadasa']['lord']} ({v5['mahadasa']['start']}->{v5['mahadasa']['end']}) > AD={v5['antardasa']['lord']} > PD={v5['pratyantar']['lord']} > SD={v5['sookshma']['lord']} > Prana={v5['prana']['lord']}")
            lines.append(f"  Running AD (Ch.52)  : {rad['verdict']} | Remedy: {rad.get('remedial_measure','')}")
            lines.append(f"  Planetary Rays (73) : Total={self.planetary_rays_bphs73['total_rays']:.2f} ({self.planetary_rays_bphs73['tier_interpretation']})")
            lines.append(f"  Elements & Gunas    : {self.elements_gunas_bphs76_77['dominant_element']} ({self.elements_gunas_bphs76_77['dominant_planet']}) | Guna={self.elements_gunas_bphs76_77['dominant_guna']}")
            lines.append("  Sayanadi Avasthas   :")
            for p in PLANETS_7:
                sa = self.sayanadi_avasthas_bphs45["by_planet"][p]
                lines.append(f"    - {p:<8}: {sa['avastha']} [{sa['sub_state']} / {sa['effect_intensity']}] — {sa['effect']}")
            lines.append("  Planetary Aspects   : " + "; ".join(f"{p}(H{v['house']})->H{v['aspects_houses']}" for p, v in self.aspects.items()))
            lines.append("  Lagna Argala        : " + "; ".join(f"{k}={v['status']}({','.join(v['argala']) or 'none'})" for k, v in self.lagna_argala.items() if isinstance(v, dict)))
            lines.append("  BPHS Ch.34-42 Yogas : " + (", ".join(f"{y['name']} ({y['effect']})" for y in self.bphs_yogas_ch34_42["yogas"]) or "None"))
            lines.append("  AL / UL Findings    : " + ("; ".join(f"{x['title']}: {x['effect']}" for x in (self.arudha_upapada_bphs29_30.get("al_findings", []) + self.arudha_upapada_bphs29_30.get("ul_findings", []))) or "Standard"))
            lines.append("  Upagraha Ch. 25     : " + "; ".join(f"{u['point']}(H{u['house']} {u['sign']}): {u['effect']}" for u in self.upagraha_effects_bphs25))
            lines.append(f"  Kalachakra (46-65)  : Deha={self.kalachakra_effects_bphs46_49['deha_sign']} | Jeeva={self.kalachakra_effects_bphs46_49['jeeva_sign']} | {self.kalachakra_amsa_bphs64_65['ad_friendship_modifier_ch64']}")
            lines.append(f"  Sudarshana (Ch.74)  : {self.sudarshana_bphs74['applicability_note']}")
            lines.append(f"  AV Longevity (Ch.71): {self.ashtakavarga_longevity_bphs71['total_years']:.2f}y | Curses(83)={len(self.curses_bphs83.get('curses',[]))} | Birth Doshas(85-94)={len(self.inauspicious_births_bphs85_94.get('doshas',[]))}")
            if self.female_horoscopy_bphs80:
                lines.append(f"  Female Ch. 80       : {self.female_horoscopy_bphs80.get('lagna_moon_polarity_v5_7','')} | {self.female_horoscopy_bphs80.get('trimsamsa_reading_v8_16','')}")

        if bk in ("all", "pvr"):
            pf = self.paaka_family_lagnas_pvr13
            rm = self.rudra_maheswara_pvr14
            ff = self.fasting_finger_remedies_pvr34
            lines.append("")
            lines.append("[BOOK 3] P.V.R. NARASIMHA RAO — INTEGRATED APPROACH (37 Chapters)")
            lines.append("  What this covers: Extended D-5/6/8/11 Vargas, Paaka Lagna, Rudra/Maheswara, Varga Narayana")
            lines.append("  Dasas, Shoola Dasas, 11 Special Taras, Sarvatobhadra anchors & weekday fasting remedies.")
            lines.append(f"  Extended Vargas (6) : " + ", ".join(f"{k}({v['name']})={SIGNS[v['asc_sign']]}" for k, v in self.extended_vargas_pvr6.items()))
            lines.append(f"  Paaka Lagna (13)    : {pf['paaka_lagna']['sign']} (H{pf['paaka_lagna']['house']}, Lord {pf['paaka_lagna']['lord']})")
            lines.append(f"  Rudra / Maheswara   : Rudra={rm['rudra']} ({rm['rudra_sign']}, Trishoola={','.join(rm['trishoola_rasis'])}) | Maheswara={rm['maheswara']} ({rm['maheswara_basis']}) | Table32={rm['table32_three_pairs']['category']} ({rm['table32_three_pairs']['paramaayush_years_table34']}y)")
            lines.append(f"  PVR Yogas (11-13)   : " + (", ".join(f"{y['name']}: {y['effect']}" for y in self.pvr_yogas_ch11_13) or "None"))
            lines.append("  Lagna Kendradi (19) : " + ", ".join(f"{x['sign']}({x['years']}y)" for x in self.lagna_kendradi_rasi_dasa_pvr19["periods"]))
            lines.append("  Niryaana Shoola (22): " + ", ".join(f"{x['sign']}({x['years']}y{'*' if x.get('is_trishoola') else ''})" for x in self.niryaana_shoola_dasa_pvr22["periods"]))
            lines.append("  Special Taras (26)  : " + ", ".join(f"{k}={v['nakshatra']}" for k, v in self.special_taras_pvr26["special_taras"].items()))
            lines.append(f"  Fasting Remedies(34): Marriage={ff['marriage_fasting_day']['recommended_weekday']} (UL {ff['marriage_fasting_day']['upapada_sign']}) | Career={ff['career_fasting_day']['recommended_weekday']} (A10 {ff['career_fasting_day']['rajyapada_sign']})")

        if bk in ("all", "phaladeepika"):
            ck = self.chandrakriya_pd4
            pr = self.progeny_sphutas_pd12
            lc = self.longevity_checks_pd13
            av = self.ashtakavarga_formulas_pd24
            lines.append("")
            lines.append("[BOOK 4] MANTRESWARA'S PHALADEEPIKA (28 Chapters)")
            lines.append("  What this covers: Pradeepta % planetary yields, Moon micro-divisions, 10th-lord D-9 career,")
            lines.append("  all 5 Neechabhanga rules, Beeja/Kshetra fertility points, Vishaghatika & Horasara AV ages.")
            lines.append(f"  Pradeepta Avasthas  : " + ", ".join(f"{p}={self.phaladeepika_avasthas_pd3[p]['avastha']}({self.phaladeepika_avasthas_pd3[p]['effect_pct']:+d}%)" for p in PLANETS_7))
            lines.append(f"  Chandrakriya (Ch.4) : Kriya=#{ck['chandrakriya']['number']} ({ck['chandrakriya']['effect']}) | Avastha=#{ck['chandra_avastha']['number']} ({ck['chandra_avastha']['effect']}) | Vela=#{ck['chandravela']['number']} ({ck['chandravela']['effect']})")
            for rn, rv in self.livelihood_pd5["by_reference"].items():
                lines.append(f"  Livelihood ({rn:<5}) : H10 {rv['tenth_sign']} -> D-9 Lord {rv['tenth_lord_d9_lord']}: {rv['livelihood_indication']}")
            lines.append(f"  Yogas (Ch.6-7, 27)  : " + (", ".join(f"{y['name']} ({y['source']})" for y in (self.phaladeepika_yogas_pd6_7 + self.pravrajya_yogas_pd27)) or "None"))
            lines.append(f"  Conjunctions (18)   : " + ("; ".join(f"{'+'.join(c['planets'])}(H{c['house']}): {c['effect']}" for c in self.conjunctions_pd18) or "None"))
            lines.append(f"  Progeny Sphutas(12) : Beeja={pr['beeja_sphuta_male']['formatted']} ({pr['beeja_sphuta_male']['fecundity']}) | Kshetra={pr['kshetra_sphuta_female']['formatted']} ({pr['kshetra_sphuta_female']['fecundity']}) | Santhana Tithi=#{pr['santhana_tithi']['tithi_number']} ({pr['santhana_tithi']['verdict']}: {pr['santhana_tithi']['remedy']})")
            lines.append(f"  Longevity/AV (13,24): Vishaghatika={'ACTIVE' if lc['vishaghatika']['in_vishaghatika'] else 'Clear'} | 22nd Drek={self.transit_vulnerabilities_pd17['khar_22nd_drekkana_sign']}({self.transit_vulnerabilities_pd17['khar_22nd_drekkana_lord']}) | AV Ayurdaya={av['ashtakavarga_ayurdaya_v27_32']['total_years']}y | Ausp SAV Age={av['sav_event_ages_v41_43']['benefic_auspicious_age']}y")

        if bk in ("all", "brihat_jataka"):
            ay = self.ayurdaya_systems_bj7
            vd = self.varahamihira_dasa_bj8
            sv = self.sav_sections_vastu_bj9
            ds = self.rising_drekkana_swarupa_bj27
            vk = self.varga_karaka_bj15_22
            lines.append("")
            lines.append("[BOOK 5] VARAHAMIHIRA'S BRIHAT JATAKA (28 Chapters)")
            lines.append("  What this covers: Rising Drekkana archetype, Nakshatra character, 3 classic Ayurdaya formulas,")
            lines.append("  Varahamihira Dasa (1:1/2:1/3:1/7:1/4 ratios), SAV life thirds & Vastu compass directions.")
            lines.append(f"  Drekkana Swarupa(27): #{ds['index_1_to_36']} {ds['label']} (Lord {ds['lord']}, {', '.join(ds['tags'])}) — {ds['iconography']}")
            lines.append(f"  Janma Nakshatra (16): {vk['janma_nakshatra_bj16']['nakshatra']} — {vk['janma_nakshatra_bj16']['delineation']}")
            lines.append(f"  Ch. 7 Ayurdaya      : Pindayu={ay['pindayurdaya_bj7']['total_years_navamsa_lagna']:.2f}y | Satyacharya Amsayu={ay['satyacharya_amsayurdaya_bj7']['total_years']:.2f}y | Jeevasarma={ay['jeevasarma_ayurdaya_bj7']['total_years']:.2f}y")
            lines.append("  Ch. 8 Ayurdaya Dasa : " + ", ".join(f"{x['lord']}({x['years']:.2f}y)" for x in vd["dasas"]))
            lines.append("  Ch. 9 Vastu Rooms   : " + ", ".join(f"{v['room']}={v['best_direction']}({v['trikona_bindus']})" for v in sv["vastu_room_directions"].values()))
            lines.append(f"  Ch. 9 SAV Life 3rds : Early(Pi-Ge)={sv['three_life_sections']['early_Pi_Ge']} | Middle(Cn-Li)={sv['three_life_sections']['middle_Cn_Li']} | Late(Sc-Aq)={sv['three_life_sections']['late_Sc_Aq']} -> Best: {sv['three_life_sections']['strongest_section']}")
            lines.append(f"  Ch. 6 Balarishta    : {self.balarishta_cancellations_bj6['cancellation_count']} cancellation(s) active")

        if bk in ("all", "raman"):
            indu = self.wealth_siblings_raman1["indu_lagna_wealth_ch5"]
            fy = self.wealth_siblings_raman1["financial_turning_years_ch5"]
            du = self.dosha_units_raman2
            cm = self.chidra_maraka_units_raman2
            ft = self.foreign_travel_father_raman2
            pr = self.profession_raman2
            ge = self.gains_expenses_moksha_raman2
            lines.append("")
            lines.append("[BOOKS 6 & 7] DR. B.V. RAMAN & G.D. VASUDEV — HOW TO JUDGE A HOROSCOPE (Vols. 1 & 2)")
            lines.append("  What this covers: Practical all-12-house judgment, Indu Lagna wealth, 3-case career selection,")
            lines.append("  Kuja Dosha units, 7 Chidra Grahas, Chart 35 Marakas, foreign travel Sahams & Ayurveda.")
            lines.append(f"  Indu Lagna Wealth   : {indu['indu_sign']} ({indu['grade']}) | Wealth Dasas: {', '.join(indu['wealth_giving_dasas'])} | Turning Ages(Drek #{fy['drekkana_1_to_3']}): {', '.join(str(x) for x in fy['important_years'])}")
            lines.append(f"  Profession (Ch.14)  : {pr['primary_vocational_planet']} ({pr['career_category']}) via {pr['strongest_reference_anchor']} H10 {pr['tenth_sign_from_anchor']} — {pr['vocational_profile']}")
            lines.append(f"  Dosha Units (Ch.11) : Total={du['total_dosha_units']}u (Lagna={du['lagna_dosha_units']}u, Moon={du['by_reference']['Moon']['subtotal_units']}u, Venus={du['by_reference']['Venus']['subtotal_units']}u)")
            lines.append(f"  Marriage Jupiter Pts: L1+L7={self.marriage_timing_raman2['jupiter_transit_points_p19']['L1_plus_L7']['formatted']} | Moon+L7={self.marriage_timing_raman2['jupiter_transit_points_p19']['Moon_plus_L7']['formatted']}")
            lines.append(f"  Chidra & Marakas(12): 64th Navamsa(Mo)={cm['seven_chidra_grahas_p111']['6_64th_navamsa_from_moon_lord']} | 22nd Drek={cm['seven_chidra_grahas_p111']['4_22nd_drekkana_lord']} | Maraka Units: " + ", ".join(f"{m['planet']}({m['units']}u)" for m in cm["maraka_power_units_chart35_method"]))
            lines.append(f"  Foreign Travel (13) : {ft['homeland_vs_abroad_p218']['verdict']} | Paradesa={ft['paradesa_saham_p229']['formatted']} | Jalapathana={ft['jalapathana_saham_p230']['formatted']}")
            lines.append(f"  Ayurveda & Moksha   : {self.medical_ayurveda_raman1['dominant_planet_constitution']['strongest_planet']} ({self.medical_ayurveda_raman1['dominant_planet_constitution']['tridosha']}) | H12 Karaka Fortune: {'; '.join(ge['bhavartha_ratnakara_h12_fortunes_p422']) or 'None'} | Moksha Yogas: {'; '.join(ge['moksha_spiritual_yogas_p422']) or 'None'}")
            h12_all = {**self.timing_marakas_raman1["house_timing_influencers_H1_H6"], **ge["house_timing_influencers_H7_H12"]}
            lines.append("  12-House Activators : " + " | ".join(f"H{h}:{','.join(h12_all[f'H{h}']['primary_timing_planets'])}" for h in range(1, 13)))

        lines.append("=" * 78)
        return "\n".join(lines)
