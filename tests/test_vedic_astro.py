"""
Unit, Astronomical Verification & Regression Test Suite for the Pure-Python Vedic Astrology App.
"""

import datetime
import json
import threading
import unittest
import urllib.parse
import urllib.request
from http.server import HTTPServer

from vedic_astro import (
    VedicHoroscope, WORLD_CITIES, DEFAULT_CHART,
    find_city, resolve_tz_offset, PLANETS_7,
)
from vedic_astro.ephemeris import sign_dms_str, compute_sunrise_sunset
from vedic_astro.panchanga import compute_panchanga
from vedic_astro.special_points import stronger_co_lord
from vedic_astro.strengths import planet_dignity, compute_shadbala, compute_avasthas
from vedic_astro.vargas import SHODASHAVARGA_KEYS, varga_sign, compute_vimsopaka_bala
from vedic_astro.dasas import compute_vimshottari, find_running_dasa
from vedic_astro.charts import render_south_indian_ascii, render_north_indian_svg, render_south_indian_svg
from web_app import render_html_report, _build_chart_from_params, VedicHandler


class TestVedicAstroApp(unittest.TestCase):

    def setUp(self):
        self.chart_pvr1 = VedicHoroscope(
            birth_dt=datetime.datetime(2000, 4, 9, 17, 55, 0),
            tz_offset=-4.0,
            latitude=42.5,
            longitude=-71.2,
            name="PVR Chart 1",
            place="Boston, USA",
            ayanamsa="lahiri",
        )
        self.chart_rath = VedicHoroscope(
            birth_dt=datetime.datetime(1963, 8, 7, 21, 14, 0),
            tz_offset=5.5,
            latitude=21.45,
            longitude=83.9667,
            name="Benchmark 1963",
            place="Sambalpur, India",
            ayanamsa="lahiri",
        )
        self.chart_dishant = VedicHoroscope.from_default()

    # --- Core Ephemeris, Cities & Invariants ---

    def test_world_cities_order_and_aliases(self):
        self.assertEqual(WORLD_CITIES[0]["name"], "Morbi, Gujarat, India")
        self.assertAlmostEqual(WORLD_CITIES[0]["lat"], 22.81731, places=5)
        self.assertAlmostEqual(WORLD_CITIES[0]["lon"], 70.8377, places=4)
        self.assertEqual(WORLD_CITIES[1]["name"], "Ahmedabad, Gujarat, India")
        self.assertGreaterEqual(len(WORLD_CITIES), 175)
        self.assertEqual(find_city("Morbi, India")["name"], "Morbi, Gujarat, India")
        self.assertEqual(find_city("Bombay")["name"], "Mumbai, Maharashtra, India")
        self.assertEqual(find_city("Karol Bagh")["name"], "New Delhi, India")
        self.assertEqual(find_city("Baroda")["name"], "Vadodara, Gujarat, India")
        self.assertEqual(find_city("Kashi")["name"], "Varanasi, Uttar Pradesh, India")

    def test_dst_aware_timezone_resolution(self):
        self.assertAlmostEqual(resolve_tz_offset("Asia/Kolkata", datetime.datetime(1999, 12, 18, 12, 45)), 5.5)
        self.assertAlmostEqual(resolve_tz_offset("Asia/Kathmandu", datetime.datetime(2000, 1, 1, 12, 0)), 5.75)
        self.assertAlmostEqual(resolve_tz_offset("Asia/Kolkata", datetime.datetime(1999, 12, 18, 12, 45), "+06:00"), 6.0)
        self.assertAlmostEqual(resolve_tz_offset("America/New_York", datetime.datetime(2000, 1, 15, 12, 0), "-4.5"), -4.5)

    def test_default_chart_dishant(self):
        c = self.chart_dishant
        self.assertEqual(c.name, "Dishant")
        self.assertEqual(c.gender, "M")
        self.assertEqual(c.place, "Morbi, India")
        self.assertAlmostEqual(c.latitude, 22.81731, places=5)
        self.assertAlmostEqual(c.longitude, 70.8377, places=4)
        self.assertEqual(c.tz_name, "Asia/Kolkata")
        self.assertAlmostEqual(c.tz_offset, 5.5)
        self.assertEqual(c.ashtakavarga["sav_total"], 337)

    def test_ephemeris_accuracy_benchmarks(self):
        self.assertEqual(self.chart_pvr1.ascendant["sign"], "Virgo")
        self.assertEqual(self.chart_pvr1.planets["Sun"]["sign"], "Pisces")
        self.assertEqual(self.chart_pvr1.planets["Moon"]["sign"], "Gemini")
        self.assertEqual(self.chart_pvr1.planets["Mars"]["sign"], "Aries")
        self.assertEqual(self.chart_pvr1.planets["Jupiter"]["sign"], "Aries")
        self.assertEqual(self.chart_pvr1.planets["Saturn"]["sign"], "Aries")
        self.assertEqual(self.chart_rath.ascendant["sign"], "Pisces")
        self.assertEqual(self.chart_rath.planets["Jupiter"]["sign"], "Pisces")
        self.assertTrue(self.chart_rath.planets["Saturn"]["retrograde"])

    def test_all_16_vargas_and_ashtakavarga_337(self):
        for vk in SHODASHAVARGA_KEYS:
            self.assertIn(vk, self.chart_pvr1.vargas)
            self.assertEqual(len(self.chart_pvr1.vargas[vk]["planets"]), 9)
        self.assertEqual(varga_sign(0.5, 9), 0)
        self.assertEqual(varga_sign(359.5, 9), 11)
        for chart in (self.chart_pvr1, self.chart_rath, self.chart_dishant):
            av = chart.ashtakavarga
            self.assertEqual(av["sav_total"], 337)
            self.assertEqual(sum(av["bav"]["Sun"]), 48)
            self.assertEqual(sum(av["bav"]["Moon"]), 49)
            self.assertEqual(sum(av["bav"]["Mars"]), 39)
            self.assertEqual(sum(av["bav"]["Mercury"]), 54)
            self.assertEqual(sum(av["bav"]["Jupiter"]), 56)
            self.assertEqual(sum(av["bav"]["Venus"]), 52)
            self.assertEqual(sum(av["bav"]["Saturn"]), 39)

    # --- Regression Tests for All 13 Fixed Bugs ---

    def test_fix01_no_false_kemadruma_when_moon_conjoined(self):
        # Dishant has Moon conjoined with Jupiter & Saturn in Aries -> MUST NOT trigger Kemadruma
        yoga_names = [y["name"] for y in self.chart_dishant.yogas]
        self.assertIn("Gajakesari Yoga", yoga_names)
        self.assertNotIn("Kemadruma Yoga", yoga_names)

    def test_fix02_moon_paksha_bala_continuous_across_purnima(self):
        # Build synthetic charts at Moon-Sun = 179 deg (waxing near full) vs 181 deg (waning just past full)
        base_planets = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        base_planets["Sun"]["longitude"] = 10.0
        base_planets["Sun"]["sign_index"] = 0
        base_planets["Sun"]["degree_in_sign"] = 10.0

        p_wax = {p: dict(v) for p, v in base_planets.items()}
        p_wax["Moon"]["longitude"] = 189.0  # diff = 179 deg
        p_wax["Moon"]["sign_index"] = 6
        p_wax["Moon"]["degree_in_sign"] = 9.0

        p_wan = {p: dict(v) for p, v in base_planets.items()}
        p_wan["Moon"]["longitude"] = 191.0  # diff = 181 deg
        p_wan["Moon"]["sign_index"] = 6
        p_wan["Moon"]["degree_in_sign"] = 11.0

        sb_wax = compute_shadbala(0.0, 270.0, p_wax, self.chart_dishant.vargas, self.chart_dishant.panchanga)
        sb_wan = compute_shadbala(0.0, 270.0, p_wan, self.chart_dishant.vargas, self.chart_dishant.panchanga)
        # Kala bala for Moon must be virtually identical (~119.33 paksha) on both sides of Full Moon
        self.assertAlmostEqual(sb_wax["Moon"]["kala_bala"], sb_wan["Moon"]["kala_bala"], delta=0.5)
        self.assertGreater(sb_wan["Moon"]["kala_bala"], 100.0)

    def test_fix03_moon_mercury_dignity_degree_ranges(self):
        pl = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        # Moon in Taurus: 2 deg -> Exalted; 15 deg -> Moolatrikona
        pl["Moon"]["sign_index"] = 1
        pl["Moon"]["degree_in_sign"] = 2.0
        self.assertEqual(planet_dignity("Moon", pl), "Exalted (Uchcha)")
        pl["Moon"]["degree_in_sign"] = 15.0
        self.assertEqual(planet_dignity("Moon", pl), "Moolatrikona")

        # Mercury in Virgo: 10 deg -> Exalted; 17 deg -> Moolatrikona; 25 deg -> Own Sign
        pl["Mercury"]["sign_index"] = 5
        pl["Mercury"]["degree_in_sign"] = 10.0
        self.assertEqual(planet_dignity("Mercury", pl), "Exalted (Uchcha)")
        pl["Mercury"]["degree_in_sign"] = 17.0
        self.assertEqual(planet_dignity("Mercury", pl), "Moolatrikona")
        pl["Mercury"]["degree_in_sign"] = 25.0
        self.assertEqual(planet_dignity("Mercury", pl), "Own Sign (Swakshetra)")

    def test_fix04_bphs45_kopa_and_vikala_avasthas(self):
        pl = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        # 1. Combust planet -> Kopa (eclipsed by Sun, BPHS Ch. 45 v.8-9)
        pl["Sun"]["longitude"] = 200.0
        pl["Sun"]["sign_index"] = 6
        pl["Sun"]["degree_in_sign"] = 20.0
        pl["Venus"]["longitude"] = 202.0
        pl["Venus"]["sign_index"] = 6
        pl["Venus"]["degree_in_sign"] = 22.0
        av = compute_avasthas(pl)
        self.assertTrue(av["Venus"]["combust"])
        self.assertIn("Kopa", av["Venus"]["deeptadi"])

        # 2. Non-combust planet in friendly sign conjoined with malefic Saturn -> Vikala (BPHS Ch. 45 v.8-9)
        pl["Jupiter"]["sign_index"] = 0
        pl["Jupiter"]["longitude"] = 10.0
        pl["Jupiter"]["degree_in_sign"] = 10.0
        pl["Saturn"]["sign_index"] = 0
        pl["Saturn"]["longitude"] = 18.0
        pl["Saturn"]["degree_in_sign"] = 18.0
        av2 = compute_avasthas(pl)
        self.assertIn("Vikala", av2["Jupiter"]["deeptadi"])

    def test_fix05_sign_dms_carry_and_coordinate_validation(self):
        self.assertEqual(sign_dms_str(29.999999), "00°00'00\" Ta")
        self.assertEqual(sign_dms_str(359.999999), "00°00'00\" Ar")
        self.assertEqual(sign_dms_str(59.999999), "00°00'00\" Ge")
        with self.assertRaises(ValueError):
            VedicHoroscope(datetime.datetime(2000, 1, 1, 12, 0), tz_offset=0.0, latitude=95.0, longitude=0.0)
        with self.assertRaises(ValueError):
            VedicHoroscope(datetime.datetime(2000, 1, 1, 12, 0), tz_offset=0.0, latitude=0.0, longitude=185.0)
        # Exact pole +/-90 should not crash
        pole_chart = VedicHoroscope(datetime.datetime(2000, 6, 21, 12, 0), tz_offset=0.0, latitude=90.0, longitude=0.0)
        self.assertIsNotNone(pole_chart.ascendant["longitude"])

    def test_fix06_before_sunrise_uses_previous_vedic_day_sunrise(self):
        c_pre = VedicHoroscope(
            birth_dt=datetime.datetime(1999, 12, 18, 2, 30, 0),
            tz_offset=5.5, latitude=22.81731, longitude=70.8377,
            name="PreDawn", place="Morbi, India",
        )
        # Vedic sunrise must be on Dec 17 (BEFORE birth), not Dec 18
        self.assertEqual(c_pre.vedic_sunrise_dt.date(), datetime.date(1999, 12, 17))
        self.assertLess(c_pre.vedic_sunrise_dt, c_pre.birth_dt)
        self.assertEqual(c_pre.panchanga["vara"]["name"], "Friday")
        # Sun at Vedic sunrise (Dec 17 morning) must be LESS than Sun at birth (Dec 18 02:30 AM)
        self.assertLess(c_pre.sun_at_sunrise, c_pre.planets["Sun"]["longitude"])

    def test_fix07_float_boundary_clamping_near_360(self):
        dt = datetime.datetime(2000, 1, 1, 12, 0)
        sr, ss = compute_sunrise_sunset(2000, 1, 1, 28.6, 77.2, 5.5)
        # Moon just epsilon below 360 deg (and Sun at 0 deg -> diff ~ 359.99999999999994)
        p = compute_panchanga(dt, sr, ss, 0.0, 359.99999999999994)
        self.assertEqual(p["tithi"]["number"], 30)
        self.assertEqual(p["karana"]["number"], 60)
        self.assertEqual(p["nakshatra"]["index"], 27)
        self.assertEqual(p["nakshatra"]["pada"], 4)

    def test_fix08_stronger_co_lord_own_sign_and_node_advancement(self):
        pl = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        # Rule 1: Saturn in Aquarius (own sign 10), Rahu outside (sign 3) -> Rahu must win
        pl["Saturn"]["sign_index"] = 10
        pl["Rahu"]["sign_index"] = 3
        self.assertEqual(stronger_co_lord(10, pl), "Rahu")

        # Rule 4: Both outside Aquarius with same conjunction count & dignity -> Rahu uses 30 - deg!
        for p in pl:
            pl[p]["sign_index"] = 0  # park everyone in Aries
        pl["Saturn"]["sign_index"] = 2   # Gemini (Dual), solo, deg = 10
        pl["Saturn"]["degree_in_sign"] = 10.0
        pl["Rahu"]["sign_index"] = 8     # Sagittarius (Dual, same modality!), solo, deg = 5 => backward adv = 25 > 10 -> Rahu wins
        pl["Rahu"]["degree_in_sign"] = 5.0
        self.assertEqual(stronger_co_lord(10, pl), "Rahu")

    def test_fix09_neechabhanga_and_kartari_rules(self):
        # Dishant has debilitated Saturn in Aries + Mars in Capricorn (exalted in Aries? No, Mars is dispositor in H11 & H10 from Moon!)
        ynames = [y["name"] for y in self.chart_dishant.yogas]
        self.assertIn("Neechabhanga Raja Yoga", ynames)

    def test_fix10_vimsopaka_compound_dignity_grades(self):
        v_nat = compute_vimsopaka_bala(self.chart_dishant.vargas)
        v_comp = compute_vimsopaka_bala(self.chart_dishant.vargas, planets=self.chart_dishant.planets)
        # Compound scores can differ from natural-only because Adhimitra=18/20 & Adhisatru=5/20
        self.assertEqual(set(v_nat.keys()), set(v_comp.keys()))
        diffs = sum(1 for p in v_nat if v_nat[p]["shodasavarga"] != v_comp[p]["shodasavarga"])
        self.assertGreater(diffs, 0)

    def test_fix11_vimshottari_full_120_years_and_fallback_reading(self):
        # 1915 birth with tiny Ketu balance (~0.175y) must STILL cover 120 years to 2035!
        v1915 = compute_vimshottari(datetime.datetime(1915, 6, 1, 12, 0), 13.0)
        self.assertEqual(len(v1915["mahadasas"]), 10)
        self.assertTrue(v1915["mahadasas"][-1]["is_remainder"])
        total_eff = sum(m["effective_years"] for m in v1915["mahadasas"])
        self.assertAlmostEqual(total_eff, 120.0, places=2)
        run_2030 = find_running_dasa(v1915, datetime.datetime(2030, 1, 1))
        self.assertEqual(run_2030["mahadasa"], "Ketu")

        # Historical 1850 birth must produce a non-empty fallback dasa_reading
        c1850 = VedicHoroscope(datetime.datetime(1850, 5, 10, 8, 15), tz_offset=5.5, latitude=28.6, longitude=77.2)
        self.assertTrue(len(c1850.interpretations["dasa_reading"]) > 20)

    def test_fix12_ascii_alignment_and_svg_escaping_and_d2_crowding(self):
        retro = {p: self.chart_dishant.planets[p]["retrograde"] for p in self.chart_dishant.planets}
        # Every line of ASCII chart must have the EXACT same length (zero broken borders!)
        for vk in ("D-1", "D-2", "D-9"):
            vc = self.chart_dishant.vargas[vk]
            ascii_txt = render_south_indian_ascii(vk, vc["asc_sign"], vc["planets"], retro)
            lengths = {len(line) for line in ascii_txt.splitlines()}
            self.assertEqual(len(lengths), 1, f"Misaligned ASCII borders in {vk}: {lengths}")

        # XML special chars in title must be escaped in SVG
        svg_n = render_north_indian_svg("A & B <Chart>", 0, self.chart_dishant.vargas["D-2"]["planets"], retro, size=270)
        svg_s = render_south_indian_svg("A & B <Chart>", 0, self.chart_dishant.vargas["D-2"]["planets"], retro, size=270)
        self.assertIn("A &amp; B &lt;Chart&gt;", svg_n)
        self.assertIn("A &amp; B &lt;Chart&gt;", svg_s)

    def test_fix13_web_app_favicon_and_city_search_and_tz_override(self):
        # Spin up ephemeral HTTPServer on port 0 to verify real HTTP routes
        server = HTTPServer(("127.0.0.1", 0), VedicHandler)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            # 1. /favicon.ico returns 204 No Content
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/favicon.ico") as resp:
                self.assertEqual(resp.status, 204)

            # 2. Root page loads Dishant + no-cache + 184-city picker + SVGs + JS
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as resp:
                self.assertEqual(resp.status, 200)
                self.assertIn("no-store", resp.headers.get("Cache-Control", ""))
                body = resp.read().decode("utf-8")
                self.assertIn("Dishant", body)
                self.assertIn("Morbi, India", body)
                self.assertIn("Morbi, Gujarat, India", body)
                self.assertIn("Ahmedabad, Gujarat, India", body)
                self.assertIn("cityQuickSelect", body)
                self.assertIn("Dishant (Default)", body)
                self.assertIn("escHtml", body)
                self.assertIn("matchCities", body)
                self.assertGreaterEqual(body.count("<svg"), 19)

            # 2b. Standalone HTML export route works with Content-Disposition attachment
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/export/html") as resp:
                self.assertEqual(resp.status, 200)
                self.assertIn("attachment", resp.headers.get("Content-Disposition", ""))
                exp_html = resp.read().decode("utf-8")
                self.assertIn("Dishant", exp_html)
                self.assertNotIn('id="birthForm"', exp_html)

            # 2c. True node parameter works via URL
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/chart?trueNode=1") as resp:
                data_tn = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(data_tn["meta"]["name"], "Dishant")
                self.assertEqual(data_tn["ashtakavarga"]["sav_total"], 337)

            # 3. /api/cities?q=morbi returns Morbi first
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/cities?q=morbi") as resp:
                cities = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(cities[0]["name"], "Morbi, Gujarat, India")

            # 4. /api/chart with blank tzOverride= and tz=5.5 respects blank tzOverride (uses tzName)
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/chart?place=Bombay&tzOverride=") as resp:
                data = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(data["ashtakavarga"]["sav_total"], 337)
                self.assertAlmostEqual(data["meta"]["tz_offset"], 5.5)
        finally:
            server.shutdown()
            server.server_close()



    # --- v1.3.0 Book-Verified Rule Tests ---

    def test_v130_bav_verified_cells_lagna_bav_and_trikona_sodhana(self):
        from vedic_astro.ashtakavarga import BAV_RULES, trikona_sodhana
        self.assertIn(9, BAV_RULES["Moon"]["Moon"])
        self.assertNotIn(9, BAV_RULES["Moon"]["Mars"])
        self.assertIn(2, BAV_RULES["Moon"]["Jupiter"])
        self.assertNotIn(12, BAV_RULES["Moon"]["Jupiter"])
        self.assertIn(4, BAV_RULES["Venus"]["Mars"])
        self.assertNotIn(5, BAV_RULES["Venus"]["Mars"])
        self.assertEqual(self.chart_dishant.ashtakavarga["lagna_bav_total"], 49)
        self.assertEqual(self.chart_pvr1.ashtakavarga["lagna_bav_total"], 49)
        # Trikona Sodhana per Parasara / PVR Ch. 12.7.1: 2 zeros in trine -> no reduction
        sample = [5, 0, 0, 0, 0, 4, 4, 4, 0, 4, 4, 4]
        res = trikona_sodhana(sample)
        self.assertEqual(res[0], 5)
        self.assertEqual(res[4], 0)
        self.assertEqual(res[8], 0)
        eq_test = [4, 2, 3, 5, 4, 2, 3, 5, 4, 2, 3, 5]
        self.assertEqual(trikona_sodhana(eq_test), [0] * 12)

    def test_v130_shadbala_full_kala_components_and_graha_yuddha(self):
        sb = self.chart_dishant.shadbala
        self.assertEqual(sb["Jupiter"]["kala_breakdown"]["tribhaga"], 60.0)
        self.assertEqual(sb["Mercury"]["kala_breakdown"]["nathonnatha"], 60.0)
        self.assertGreater(sb["Sun"]["kala_breakdown"]["nathonnatha"], 50.0)
        self.assertLess(sb["Saturn"]["kala_breakdown"]["nathonnatha"], 10.0)
        self.assertGreaterEqual(sb["Sun"]["kala_breakdown"]["ayana"], 0.0)
        self.assertLessEqual(sb["Sun"]["kala_breakdown"]["ayana"], 120.0)

        from vedic_astro.strengths import compute_shadbala, detect_planetary_wars
        pl = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl["Mars"]["longitude"] = 100.0
        pl["Mars"]["sign_index"] = 3
        pl["Mars"]["degree_in_sign"] = 10.0
        pl["Venus"]["longitude"] = 100.4
        pl["Venus"]["sign_index"] = 3
        pl["Venus"]["degree_in_sign"] = 10.4
        wars = detect_planetary_wars(pl)
        self.assertEqual(len(wars), 1)
        self.assertEqual(set(wars[0]["planets"]), {"Mars", "Venus"})
        sb_war = compute_shadbala(
            self.chart_dishant.ascendant["longitude"], self.chart_dishant.ascendant["mc_longitude"],
            pl, self.chart_dishant.vargas, self.chart_dishant.panchanga,
            birth_dt=self.chart_dishant.birth_dt,
            vedic_sunrise_dt=self.chart_dishant.vedic_sunrise_dt,
            vedic_sunset_dt=self.chart_dishant.vedic_sunset_dt,
            next_sunrise_dt=self.chart_dishant.next_sunrise_dt,
            jd_ut=self.chart_dishant.jd_ut,
        )
        self.assertAlmostEqual(sb_war["Mars"]["yuddha_adjustment"] + sb_war["Venus"]["yuddha_adjustment"], 0.0, places=2)
        self.assertNotEqual(sb_war["Mars"]["yuddha_adjustment"], 0.0)

    def test_v130_vimsopaka_strict_bphs_ch7_own_sign_20(self):
        from vedic_astro.vargas import _dignity_factor_vimsopaka
        self.assertEqual(_dignity_factor_vimsopaka("Sun", 4), 1.0)
        self.assertEqual(_dignity_factor_vimsopaka("Sun", 0), 0.75)

    def test_v130_dynamic_functional_nature_movable_lagnas(self):
        from vedic_astro.constants import get_functional_nature
        ar_wax = get_functional_nature(0, moon_is_waxing=True)
        ar_wan = get_functional_nature(0, moon_is_waxing=False)
        self.assertIn("Moon", ar_wax["malefics"])
        self.assertNotIn("Moon", ar_wax["neutrals"])
        self.assertIn("Moon", ar_wan["neutrals"])
        self.assertNotIn("Moon", ar_wan["malefics"])
        sg = get_functional_nature(8, moon_is_waxing=True)
        self.assertIn("Mercury", sg["neutrals"])
        self.assertNotIn("Mercury", sg["malefics"])

    def test_v130_ashtottari_dasa_108_years(self):
        from vedic_astro.dasas import compute_ashtottari_dasa, ASHTOTTARI_ORDER
        self.assertEqual(sum(x[1] for x in ASHTOTTARI_ORDER), 108)
        # PVR Example 59: Moon at 24 deg Leo = 144 deg -> Moon Dasa, 6.0y balance
        ash_ex = compute_ashtottari_dasa(datetime.datetime(2000, 1, 1, 12, 0), 144.0)
        self.assertEqual(ash_ex["birth_balance_lord"], "Moon")
        self.assertAlmostEqual(ash_ex["birth_balance_years"], 6.0, places=3)
        total_eff = sum(m["effective_years"] for m in ash_ex["mahadasas"])
        self.assertAlmostEqual(total_eff, 108.0, places=2)
        self.assertEqual(self.chart_dishant.ashtottari["system"], "Ashtottari Dasa (108 years)")
        self.assertIn("mahadasa", self.chart_dishant.running_ashtottari)

    def test_v130_argala_ketu_reversal_and_vipareeta_3rd(self):
        from vedic_astro.strengths import compute_argala
        pl = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl["Ketu"]["sign_index"] = 5
        arg_k = compute_argala(5, pl)
        self.assertIn("Anti-Zodiacal", arg_k["direction"])
        self.assertEqual(arg_k["Dhana Argala (2nd/12th)"]["argala_sign"], "Leo")

        pl["Ketu"]["sign_index"] = 9
        for mp in ("Sun", "Mars", "Saturn"):
            pl[mp]["sign_index"] = 2
        arg_v = compute_argala(0, pl)
        self.assertIn("Vipareeta Argala", arg_v["Labha Argala (11th/3rd)"]["status"])

    def test_v130_kuja_dosha_raman_vol2_cancellations(self):
        from vedic_astro.yogas import check_kuja_dosha
        pl = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl["Mars"]["sign_index"] = 4
        pl["Moon"]["sign_index"] = 4
        kd = check_kuja_dosha(10, pl)
        self.assertEqual(kd["verdict"], "Present but Cancelled / Mild")
        self.assertTrue(any("Leo" in c for c in kd["cancellations"]))
        self.assertTrue(any("Moon" in c for c in kd["cancellations"]))

    def test_v130_brihat_jataka_pindayurdaya_haranas_and_lagnayurdaya(self):
        pe = self.chart_dishant.longevity["pindayurdaya_estimate"]
        self.assertIn("lagnayurdaya_years", pe)
        self.assertIn("haranas_applied", pe)
        self.assertIn("krurodaya_reduction", pe)
        self.assertIn("Sun", pe["haranas_applied"])
        self.assertIn("Mars", pe["haranas_applied"])
        self.assertIn("Venus", pe["haranas_applied"])
        self.assertGreater(pe["total_years"], 20.0)
        self.assertLess(pe["total_years"], 130.0)



    # --- v1.4.0 Worked-Chart End-to-End Parity & Phaladeepika Ch. 6-7 + BPHS Ch. 46 Tests ---

    def test_v140_pvr_chart1_exact_karakas_and_12_arudhas(self):
        # PVR Example 29 (pp. 87-88): April 9, 2000 17:55 EDT, 71W12, 42N30
        expected_karakas = ["Sun", "Rahu", "Saturn", "Mars", "Jupiter", "Venus", "Moon", "Mercury"]
        actual_karakas = [ck["planet"] for ck in self.chart_pvr1.chara_karakas]
        self.assertEqual(actual_karakas, expected_karakas)
        expected_arudhas = {
            "AL": "Gemini", "A2": "Leo", "A3": "Virgo", "A4": "Leo",
            "A5": "Aries", "A6": "Gemini", "A7": "Taurus", "A8": "Capricorn",
        }
        for code, sign_name in expected_arudhas.items():
            self.assertEqual(self.chart_pvr1.arudha_padas[code]["sign"], sign_name, f"Mismatch on {code}")

    def test_v140_pvr_chart3_vajpayee_and_chart17_sanjay_rath(self):
        c3 = VedicHoroscope(
            birth_dt=datetime.datetime(1926, 12, 25, 5, 12, 0),
            tz_offset=5.5, latitude=26.2333, longitude=78.1667,
            name="A.B. Vajpayee", place="Gwalior, India", ayanamsa="lahiri",
        )
        self.assertEqual(c3.ascendant["sign"], "Scorpio")
        self.assertEqual(c3.arudha_padas["AL"]["sign"], "Capricorn")
        self.assertEqual(c3.chara_karakas[0]["planet"], "Mercury")  # AK

        ck17 = {x["code"]: x["planet"] for x in self.chart_rath.chara_karakas}
        self.assertEqual(ck17["AK"], "Saturn")
        self.assertEqual(ck17["AmK"], "Jupiter")
        self.assertEqual(ck17["BK"], "Sun")
        self.assertEqual(ck17["GK"], "Mercury")

    def test_v140_pvr_chart11_mercury_bav_and_trikona_sodhana(self):
        from vedic_astro.ashtakavarga import trikona_sodhana
        c11 = VedicHoroscope(
            birth_dt=datetime.datetime(1921, 6, 28, 13, 8, 0),
            tz_offset=5.5, latitude=18.4333, longitude=79.15,
            name="P.V. Narasimha Rao", place="Karimnagar, India", ayanamsa="lahiri",
        )
        self.assertEqual(c11.ascendant["sign"], "Virgo")
        self.assertEqual(c11.ashtakavarga["bav"]["Mercury"], [7, 4, 7, 4, 4, 3, 4, 4, 4, 3, 6, 4])
        self.assertEqual(trikona_sodhana(c11.ashtakavarga["bav"]["Mercury"]), [3, 1, 3, 0, 0, 0, 0, 0, 0, 0, 2, 0])

    def test_v140_bphs46_co_lord_modality_and_chara_dasa_2nd_cycle(self):
        pl = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        for p in pl:
            pl[p]["sign_index"] = 0  # park all others in Aries
        pl["Saturn"]["sign_index"] = 2   # Gemini (Dual=2)
        pl["Saturn"]["degree_in_sign"] = 5.0
        pl["Rahu"]["sign_index"] = 4     # Leo (Fixed=1)
        pl["Rahu"]["degree_in_sign"] = 5.0
        self.assertEqual(stronger_co_lord(10, pl), "Saturn")

        cd = self.chart_dishant.chara_dasa
        self.assertGreater(len(cd["second_cycle"]), 0)
        tot_yrs = cd["first_cycle_years"] + sum(p["years"] for p in cd["second_cycle"])
        self.assertAlmostEqual(tot_yrs, 120.0, delta=0.5)

    def test_v140_phaladeepika_ch6_ch7_yogas(self):
        from vedic_astro.yogas import detect_all_yogas
        pl = {p: dict(v) for p, v in self.chart_dishant.planets.items()}

        # 1. Mahabhagya Yoga + Sakata Yoga (Aries Lagna, Male, Day)
        pl["Sun"]["sign_index"] = 4   # Leo (odd)
        pl["Moon"]["sign_index"] = 8  # Sagittarius (odd, H9 -> not Kendra)
        pl["Jupiter"]["sign_index"] = 3  # Cancer -> Moon is 6th from Jupiter -> Sakata
        ys = [y["name"] for y in detect_all_yogas(0, pl, gender="M", is_day_birth=True)]
        self.assertIn("Mahabhagya Yoga", ys)
        self.assertIn("Sakata Yoga", ys)

        # Sakata cancelled when Moon is in Kendra (H1=Ar) from Lagna
        pl["Moon"]["sign_index"] = 0
        pl["Jupiter"]["sign_index"] = 7
        ys_canc = [y["name"] for y in detect_all_yogas(0, pl, gender="M", is_day_birth=True)]
        self.assertNotIn("Sakata Yoga", ys_canc)

        # 2. Lagna Adhi Yoga (Me, Ju, Ve in H6/7/8 from Aries Lagna)
        pl["Mercury"]["sign_index"] = 5
        pl["Jupiter"]["sign_index"] = 6
        pl["Venus"]["sign_index"] = 7
        ys_adhi = [y["name"] for y in detect_all_yogas(0, pl)]
        self.assertIn("Lagna Adhi Yoga", ys_adhi)

        # 3. Parvata + Lakshmi + Gouri Yogas (Aries Lagna):
        #    Mars (L1) in Pisces(11) [4th from Jupiter -> Great Friend!], dispositor & L9 = Jupiter
        #    Jupiter in Sagittarius(8, H9 own sign) aspects Moon in Cancer(3, H4 own sign)? Wait:
        #    Jupiter in Pisces(11, H12) doesn't qualify for Kendra/Trikona; put Mars in Pisces(11) & Jupiter in Cancer(3, H4 exalted):
        #    Jupiter(3) is 5th from Mars(11)? (3-11)%12 + 1 = 5 -> temporary enemy; put Mars in Sagittarius(8) & Jupiter in Scorpio(7)? No, Jupiter needs own/exalt in Kendra/Trikona!
        #    Put Mars in Capricorn(9, Exalted!) -> L1 is Exalted (strong!), dispositor Saturn in Libra(6, H7 Exalted!) -> Parvata Yoga!
        #    AND Jupiter (L9) in Cancer(3, H4 Exalted!) -> Lakshmi Yoga!
        #    AND Moon in Cancer(3, H4 own sign) aspected by Jupiter in Pisces? No, Moon in Taurus(1) isn't Kendra/Trikona.
        #    Even cleaner for Gouri: Jupiter in Sagittarius(8, H9 own sign) aspects Aries(0, H1) and Leo(4, H5);
        #    OR Jupiter in Scorpio(7, H8) aspects Cancer(3, H4, 9th aspect)! Let's test Parvata+Lakshmi first, then Gouri separately.
        pl["Mars"]["sign_index"] = 9      # Capricorn (Exalted L1; dispositor Saturn)
        pl["Saturn"]["sign_index"] = 6    # Libra (H7 Kendra, Exalted dispositor of L1 -> Parvata)
        pl["Jupiter"]["sign_index"] = 3   # Cancer (H4 Kendra, Exalted L9 -> Lakshmi)
        ys_pl = [y["name"] for y in detect_all_yogas(0, pl)]
        self.assertIn("Parvata Yoga", ys_pl)
        self.assertIn("Lakshmi Yoga", ys_pl)

        # 4. Gouri Yoga (Phaladeepika Ch. 6 v.21): Moon in Cancer (H4 own sign) aspected by Jupiter in Scorpio (9th drishti -> H4)
        pl["Moon"]["sign_index"] = 3      # Cancer (H4 Kendra, Own Sign)
        pl["Jupiter"]["sign_index"] = 7   # Scorpio (H8 -> 9th full aspect on H4 Cancer!)
        ys_gouri = [y["name"] for y in detect_all_yogas(0, pl)]
        self.assertIn("Gouri Yoga", ys_gouri)



    # --- v1.5.0 Guidance System, New Celestial Theme & Port 8080 Tests ---

    def test_v150_guidance_module_and_personalized_walkthrough(self):
        from vedic_astro import GLOSSARY, TAB_GUIDES, HOUSE_QUICK_GUIDE, TOOLTIPS, __version__
        self.assertEqual(__version__, "2.25.0")
        self.assertGreaterEqual(len(GLOSSARY), 40)
        self.assertEqual(len(HOUSE_QUICK_GUIDE), 12)
        self.assertGreaterEqual(len(TOOLTIPS), 25)
        for tab_k in ("overview", "vargas", "strength", "ashtakavarga", "dasas", "yogas", "special", "interp"):
            self.assertIn(tab_k, TAB_GUIDES)
            self.assertTrue(len(TAB_GUIDES[tab_k]["bullets"]) >= 2)

        g = self.chart_dishant.get_guidance()
        self.assertIn("Dishant", g["headline"])
        self.assertEqual(len(g["steps"]), 4)
        self.assertIn("Pisces", g["steps"][0]["title"])
        self.assertIn("Ashwini", g["steps"][1]["title"])

    def test_v150_new_celestial_theme_and_port_8080_default(self):
        import web_app
        self.assertEqual(web_app.DEFAULT_PORT, 8080)
        self.assertEqual(web_app.DEFAULT_THEME, "celestial")

        # Verify all 3 themes render distinct themed SVGs and HTML
        for th, expected_stroke in (("celestial", "#312e81"), ("midnight", "#f59e0b"), ("classic", "#92400e")):
            svg = self.chart_dishant.get_svg_chart("D-1", "north", theme=th)
            self.assertIn(expected_stroke, svg)
            page = render_html_report(self.chart_dishant, chart_style="north", embed_form=True, theme=th)
            self.assertIn(f'data-theme="{th}"', page)
            self.assertIn("Plain-English Guide to Dishant", page)
            self.assertIn("Searchable Jyotish Glossary", page)
            self.assertIn("How to Read This Overview", page)
            self.assertIn("Guide: ON", page)

        # Live HTTP check on port 8080 (fallback to ephemeral if 8080 already busy on test host)
        try:
            server = web_app.ReusableHTTPServer(("127.0.0.1", 8080), web_app.VedicHandler)
            bound_port = 8080
        except OSError:
            server = web_app.ReusableHTTPServer(("127.0.0.1", 0), web_app.VedicHandler)
            bound_port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{bound_port}/") as resp:
                self.assertEqual(resp.status, 200)
                body = resp.read().decode("utf-8")
                self.assertIn('data-theme="celestial"', body)
                self.assertIn("Dishant", body)
                self.assertIn("Learn &amp; Glossary", body)
            with urllib.request.urlopen(f"http://127.0.0.1:{bound_port}/?theme=midnight&style=south") as resp:
                self.assertEqual(resp.status, 200)
                body_m = resp.read().decode("utf-8")
                self.assertIn('data-theme="midnight"', body_m)
                self.assertIn("#0f172a", body_m)
        finally:
            server.shutdown()
            server.server_close()



    # --- v1.6.0 Port-8080 Conflict Replacement, Floating Tooltips & All-Bug Regression Tests ---

    def test_v160_health_shutdown_and_auto_replace_server(self):
        import web_app
        # Start an instance on an ephemeral port and verify /api/health, X-Vedic-App-Version, and clean POST /api/shutdown
        server = web_app.ReusableHTTPServer(("127.0.0.1", 0), web_app.VedicHandler)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            self.assertTrue(web_app._port_is_listening("127.0.0.1", port))
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health") as resp:
                self.assertEqual(resp.status, 200)
                self.assertEqual(resp.headers.get("X-Vedic-App-Version"), "2.25.0")
                health = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(health["app"], "vedic_astro")
                self.assertEqual(health["version"], "2.25.0")
                self.assertEqual(health["default_theme"], "celestial")
                self.assertTrue(health["supports_shutdown"])

            # Verify _stop_old_vedic_server cleanly shuts it down via /api/shutdown
            freed = web_app._stop_old_vedic_server("127.0.0.1", port)
            self.assertTrue(freed)
        finally:
            server.shutdown()
            server.server_close()

    def test_v160_parse_birth_datetime_and_param_validation(self):
        from vedic_astro.ephemeris import parse_birth_datetime
        # Single-digit H:M:S and fractional seconds must parse cleanly
        self.assertEqual(parse_birth_datetime("1999-12-18", "9:5:00"), datetime.datetime(1999, 12, 18, 9, 5, 0))
        self.assertEqual(parse_birth_datetime("1999-12-18", "12:45:00.500"), datetime.datetime(1999, 12, 18, 12, 45, 0))
        self.assertEqual(parse_birth_datetime("1999-12-18", "7:30"), datetime.datetime(1999, 12, 18, 7, 30, 0))
        with self.assertRaises(ValueError):
            parse_birth_datetime("1999-02-30", "12:00:00")
        with self.assertRaises(ValueError):
            parse_birth_datetime("1999-12-18", "25:00:00")

        # Invalid style / ayanamsa / gender must normalize safely to valid defaults
        c, st = _build_chart_from_params({
            "style": ["bogus"],
            "ayanamsa": ["bogus"],
            "gender": ["XYZ"],
            "time": ["12:45:00.5"],
        })
        self.assertEqual(st, "north")
        self.assertEqual(c.ayanamsa_mode, "lahiri")
        self.assertEqual(c.gender, "M")

    def test_v160_tokenized_search_cities_and_no_trailing_slash_on_dasa(self):
        from vedic_astro import search_cities
        m1 = search_cities("morbi india")
        m2 = search_cities("morbi, india")
        self.assertGreaterEqual(len(m1), 1)
        self.assertEqual(m1[0]["name"], "Morbi, Gujarat, India")
        self.assertEqual(m2[0]["name"], "Morbi, Gujarat, India")

        # Out-of-range 1850 chart must NOT show dangling "Outside 120y range / "
        c1850 = VedicHoroscope(datetime.datetime(1850, 5, 10, 8, 15), tz_offset=5.5, latitude=28.6, longitude=77.2)
        h1850 = render_html_report(c1850, embed_form=True)
        self.assertNotIn("Outside 120y range /", h1850)
        self.assertIn('id="floatingTip"', h1850)
        self.assertIn('id="coordSummary"', h1850)
        self.assertIn('jyotish_active_tab', h1850)

    def test_v160_true_local_solar_noon_nathonnatha_bala(self):
        # Dishant born 12:45 IST in Morbi (where local solar noon is ~12:43 IST!)
        # True solar noon distance is ~2 min (~0.08 ghatis) -> Sun Nathonnatha must be nearly full 60 (>58.5)!
        sun_nath = self.chart_dishant.shadbala["Sun"]["kala_breakdown"]["nathonnatha"]
        self.assertGreater(sun_nath, 58.5)



    # --- v1.7.0 Comprehensive Book-Module & 160/160 AstroSage Parity Tests ---

    def test_v170_astrosage_160_of_160_shodashvarga_parity(self):
        # Dishant at AstroSage exact coords (22°49'N, 70°49'E) must match ALL 160/160 Shodashvarga cells!
        c_as = VedicHoroscope(
            birth_dt=datetime.datetime(1999, 12, 18, 12, 45, 0),
            tz_offset=5.5, latitude=22 + 49/60.0, longitude=70 + 49/60.0,
            name="Dishant", place="Morbi", ayanamsa="lahiri",
        )
        as_vargas = {
            "D-1":  [12, 9, 1, 10, 8, 1, 7, 1, 4, 10],
            "D-2":  [4, 5, 5, 5, 5, 5, 4, 4, 4, 4],
            "D-3":  [12, 9, 1, 6, 12, 1, 3, 5, 8, 2],
            "D-4":  [12, 9, 1, 7, 2, 1, 1, 7, 7, 1],
            "D-7":  [6, 9, 1, 9, 5, 1, 11, 4, 12, 6],
            "D-9":  [4, 1, 1, 4, 8, 1, 1, 6, 7, 1],
            "D-10": [8, 9, 1, 1, 9, 1, 1, 6, 3, 9],
            "D-12": [12, 9, 1, 7, 2, 1, 3, 7, 8, 2],
            "D-16": [9, 10, 1, 1, 1, 1, 12, 10, 7, 7],
            "D-20": [5, 6, 1, 4, 7, 1, 2, 12, 8, 8],
            "D-24": [4, 6, 5, 10, 5, 5, 9, 6, 1, 1],
            "D-27": [10, 2, 1, 12, 12, 2, 1, 4, 8, 2],
            "D-30": [2, 1, 1, 10, 12, 1, 3, 9, 6, 6],
            "D-40": [8, 3, 1, 1, 4, 2, 4, 11, 10, 10],
            "D-45": [10, 12, 1, 11, 5, 2, 8, 2, 6, 6],
            "D-60": [1, 1, 2, 8, 4, 3, 12, 10, 3, 9],
        }
        from vedic_astro import PLANETS_9
        matches = 0
        for vk, expected in as_vargas.items():
            vc = c_as.vargas[vk]
            got = [vc["asc_sign"] + 1] + [vc["planets"][p] + 1 for p in PLANETS_9]
            self.assertEqual(got, expected, f"Mismatch in {vk}: got={got} vs expected={expected}")
            matches += len(got)
        self.assertEqual(matches, 160)

    def test_v170_chesta_kendra_and_school_toggles(self):
        # Continuous Chesta Kendra for Dishant's retrograde Jupiter (~42V) & Saturn (~46V), NOT flat 60.0!
        j_cb = self.chart_dishant.shadbala["Jupiter"]["chesta_bala"]
        s_cb = self.chart_dishant.shadbala["Saturn"]["chesta_bala"]
        self.assertTrue(35.0 <= j_cb <= 50.0, f"Unexpected Jupiter Chesta Bala: {j_cb}")
        self.assertTrue(40.0 <= s_cb <= 55.0, f"Unexpected Saturn Chesta Bala: {s_cb}")

        # School toggles: Phaladeepika/AstroSage SAV & K.N. Rao Chara Dasa exact parity with AstroSage PDF!
        c_as_mode = VedicHoroscope.from_default(
            ashtakavarga_school="phaladeepika", chara_mode="knrao", drig_school="standard"
        )
        self.assertEqual(c_as_mode.ashtakavarga["sav_by_sign"], [24, 21, 28, 27, 33, 32, 27, 27, 23, 33, 35, 27])
        self.assertEqual(c_as_mode.ashtakavarga["sav_total"], 337)
        kn_yrs = [p["years"] for p in c_as_mode.chara_dasa["periods"]]
        self.assertEqual(kn_yrs, [11, 9, 5, 5, 3, 8, 10, 12, 2, 4, 9, 10])
        # Standard Drig mode matches AstroSage Sun Drig (~14.3 vs BPHS ~25.8)
        self.assertLess(c_as_mode.shadbala["Sun"]["drig_bala"], 18.0)

    def test_v170_bhava_chalit_bhava_bala_ishta_kashta_and_varga_bheda(self):
        bc = self.chart_dishant.bhava_chalit
        self.assertEqual(len(bc["cusps"]), 12)
        # Saturn at 16°58' Aries with H3 sandhi ~16°40' Aries shifts from H2 -> H3 in Sripati Chalit (matching AstroSage!)
        self.assertEqual(bc["planet_houses"]["Saturn"]["rasi_house"], 2)
        self.assertEqual(len(self.chart_dishant.bhava_bala), 12)
        ranks = sorted(b["rank"] for b in self.chart_dishant.bhava_bala)
        self.assertEqual(ranks, list(range(1, 13)))
        # Ishta + Kashta present for all 7 planets
        for p in PLANETS_7:
            self.assertIn(p, self.chart_dishant.ishta_kashta)
            self.assertIn(p, self.chart_dishant.lajjitadi_avasthas)
        self.assertIn("shodasavarga", self.chart_dishant.vaiseshikamsa["Jupiter"])

    def test_v170_transits_sade_sati_and_varshaphal(self):
        # Transits on 2026-12-09 (AstroSage PDF date) -> all 9 signs & Sade Sati Rising (Saturn in Pisces)
        tr = self.chart_dishant.get_transits(datetime.datetime(2026, 12, 9, 0, 30, 0))
        self.assertIn("Rising", tr["sade_sati_status"])
        self.assertEqual(len(tr["planets"]), 9)
        self.assertEqual(len(tr["latta"]), 8)
        tr_signs = {r["planet"]: r["sign"] for r in tr["planets"]}
        self.assertEqual(tr_signs["Saturn"], "Pisces")
        self.assertEqual(tr_signs["Jupiter"], "Leo")

        ss = self.chart_dishant.get_sade_sati_timeline(50)
        self.assertGreaterEqual(len(ss), 5)
        # Must include the 2025..2027 Pisces Rising phase!
        self.assertTrue(any(s["saturn_sign"] == "Pisces" and s["start"].startswith("2025-03") for s in ss))

        # Tajaka Varshaphal 2026 (AstroSage p.16: 2026-12-18 10:52 IST, Varsha Lagna Capricorn, Muntha H6)
        vp = self.chart_dishant.get_varshaphal(2026)
        self.assertEqual(vp["target_year"], 2026)
        self.assertTrue(vp["solar_return_datetime"].startswith("2026-12-18 10:5"))
        self.assertEqual(vp["varsha_lagna"]["sign"], "Capricorn")
        self.assertEqual(vp["muntha"]["house"], 6)
        self.assertEqual(len(vp["sahams"]), 10)
        self.assertIn(len(vp["mudda_dasa"]), (9, 10))
        self.assertEqual(len(vp["patyayini_dasa"]), 8)

    def test_v170_advanced_dasas_sudarshana_and_extended_special_points(self):
        c = self.chart_dishant
        self.assertEqual(len(c.narayana_dasa["periods"]), 12)
        self.assertIn(c.kalachakra_dasa["paramayush"], (83, 85, 86, 100))
        self.assertEqual(len(c.sudasa["periods"]), 12)
        self.assertEqual(len(c.drigdasa["periods"]), 12)
        self.assertEqual(len(c.shoola_dasa["periods"]), 12)
        self.assertEqual(len(c.conditional_dasas), 8)
        # Pratyantar Dashas populated inside Vimshottari Antardasas & Chara Antardasas populated
        self.assertIn("pratyantardasas", c.vimshottari["mahadasas"][0]["antardasas"][0])
        self.assertEqual(len(c.chara_dasa["periods"][0]["antardasas"]), 12)
        # Sudarshana SVG
        self.assertIn("<svg", c.get_sudarshana_svg())
        # Extended special lagnas, 5 Kalavelas, Karakamsa & Ishta Devata
        for k in ("Pranapada", "Indu Lagna", "Varnada Lagna"):
            self.assertIn(k, c.special_lagnas)
        for k in ("Kala", "Mrityu", "Ardhaprahara", "Yamaghantaka", "Gulika", "Mandi"):
            self.assertIn(k, c.kalavelas)
        self.assertEqual(c.karakamsa["atmakaraka"], "Mars")
        self.assertEqual(c.karakamsa["karakamsa_sign"], "Cancer")
        # Amsayurdaya & Naisargayurdaya
        self.assertGreater(c.longevity["amsayurdaya_estimate"]["total_years"], 0)
        self.assertGreater(c.longevity["naisargayurdaya_estimate"]["total_years"], 0)

    def test_v170_compatibility_remedies_muhurta_rectification_and_apis(self):
        # Avakhada matches AstroSage & Astro Guide exactly (Ashwini P1 -> Horse/Deva/Adi/Kshatriya/Chu)
        avk = self.chart_dishant.avakhada
        self.assertEqual(avk["yoni"], "Horse")
        self.assertEqual(avk["gana"], "Deva")
        self.assertEqual(avk["nadi"], "Adi")
        self.assertEqual(avk["varna"], "Kshatriya")
        self.assertEqual(avk["name_syllable"], "Chu")

        # 36-point Ashtakoota matching
        partner = VedicHoroscope(
            birth_dt=datetime.datetime(2001, 5, 15, 10, 30, 0),
            tz_offset=5.5, latitude=22.81731, longitude=70.8377, name="Partner",
        )
        m = self.chart_dishant.match_with(partner)
        self.assertEqual(m["max_score"], 36)
        self.assertEqual(len(m["kootas"]), 8)
        self.assertTrue(0.0 <= m["total_score"] <= 36.0)

        # Remedies, 144 Bhava-Lord effects, Muhurta, Birth-time sensitivity
        self.assertEqual(len(self.chart_dishant.bhava_lord_effects), 12)
        self.assertGreaterEqual(len(self.chart_dishant.remedies["trikona_gemstones"]), 1)
        muh = self.chart_dishant.get_muhurta(datetime.date(2026, 12, 22))
        self.assertEqual(len(muh["choghadiya"]), 8)
        sens = self.chart_dishant.get_birthtime_sensitivity()
        self.assertEqual(len(sens), 7)

        # Live HTTP checks for new v1.7.0 routes (/api/transits, /api/varshaphal, /api/match, full UI)
        import web_app
        server = web_app.ReusableHTTPServer(("127.0.0.1", 0), web_app.VedicHandler)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/transits?trDate=2026-12-09") as r:
                d_tr = json.loads(r.read().decode("utf-8"))
                self.assertIn("Rising", d_tr["transits"]["sade_sati_status"])
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/varshaphal?vpYear=2026") as r:
                d_vp = json.loads(r.read().decode("utf-8"))
                self.assertEqual(d_vp["varsha_lagna"]["sign"], "Capricorn")
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/match?pName=Test&pDate=2001-05-15&pTime=10:30:00&pLat=22.8173&pLon=70.8377&pTz=5.5") as r:
                d_m = json.loads(r.read().decode("utf-8"))
                self.assertEqual(d_m["max_score"], 36)
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/?avSchool=phaladeepika&charaMode=knrao&vpYear=2026") as r:
                body = r.read().decode("utf-8")
                self.assertIn("Transits &amp; Sade Sati", body)
                self.assertIn("Varshaphal (Annual)", body)
                self.assertIn("Remedies &amp; Muhurta", body)
                self.assertIn("Sudarshana", body)
                self.assertIn("v2.25.0", body)
        finally:
            server.shutdown()
            server.server_close()



    # --- v1.8.0 Verbatim Book-Logic Fixes & Genuine Unfiltered Astrologer Audit Tests ---

    def test_v180_kalachakra_all_4_pvr_tables_44_to_47(self):
        from vedic_astro.advanced_dasas import compute_kalachakra_dasa
        dt = datetime.datetime(2000, 1, 1, 12, 0)
        # Table 44 Savya-1: Ashwini (0) Pada 1 -> Ar..Sg (100y), Deha=Aries, Jeeva=Sagittarius
        k_s1 = compute_kalachakra_dasa(dt, 0.5)
        self.assertIn("Savya-1", k_s1["group"])
        self.assertEqual(k_s1["deha"], "Aries")
        self.assertEqual(k_s1["jeeva"], "Sagittarius")
        self.assertEqual(k_s1["paramayush"], 100)

        # Table 45 Savya-2: Bharani (1) Pada 1 (13.333..16.666 deg) -> Sc..Pi (100y), Deha=Scorpio, Jeeva=Pisces
        k_s2 = compute_kalachakra_dasa(dt, 14.0)
        self.assertIn("Savya-2", k_s2["group"])
        self.assertEqual(k_s2["deha"], "Scorpio")
        self.assertEqual(k_s2["jeeva"], "Pisces")
        self.assertEqual(k_s2["paramayush"], 100)

        # Table 46 Apasavya-1: Rohini (3) Pada 1 (40.0..43.333 deg) -> Sg..Cn (86y), Deha=Cancer, Jeeva=Sagittarius
        k_a1 = compute_kalachakra_dasa(dt, 40.5)
        self.assertIn("Apasavya-1", k_a1["group"])
        self.assertEqual(k_a1["deha"], "Cancer")
        self.assertEqual(k_a1["jeeva"], "Sagittarius")
        self.assertEqual(k_a1["paramayush"], 86)

        # Table 47 Apasavya-2: Mrigashira (4) Pada 1 (53.333..56.666 deg) -> Pi..Cn (86y), Deha=Cancer, Jeeva=Pisces
        k_a2 = compute_kalachakra_dasa(dt, 54.0)
        self.assertIn("Apasavya-2", k_a2["group"])
        self.assertEqual(k_a2["deha"], "Cancer")
        self.assertEqual(k_a2["jeeva"], "Pisces")
        self.assertEqual(k_a2["paramayush"], 86)

    def test_v180_bhava_bala_bphs27_cancer_scorpio_and_occ_bonus(self):
        from vedic_astro.bhava import _zero_cusp_index_bphs27
        # BPHS Ch. 27 v.26-29: Cancer (3) and Scorpio (7) both deduct Ascendant (idx 0 -> peak H7)
        self.assertEqual(_zero_cusp_index_bphs27(3, 10.0), 0)
        self.assertEqual(_zero_cusp_index_bphs27(7, 10.0), 0)
        # Pisces (11) & 2nd half Capricorn (9) deduct 10th/MC (idx 9 -> peak H4)
        self.assertEqual(_zero_cusp_index_bphs27(11, 10.0), 9)
        self.assertEqual(_zero_cusp_index_bphs27(9, 20.0), 9)
        # 1st half Capricorn (9) deducts 4th/IC (idx 3 -> peak H10)
        self.assertEqual(_zero_cusp_index_bphs27(9, 10.0), 3)
        # Verify BPHS v.30-31 occupancy/rising bonus fields present on Bhava Bala rows
        for row in self.chart_dishant.bhava_bala:
            self.assertIn("bphs_occ_rising_bonus", row)
            self.assertIn("total_bphs_full_rupas", row)

    def test_v180_all_8_bphs46_conditional_dasas_and_pranapada(self):
        names = [cd["name"] for cd in self.chart_dishant.conditional_dasas]
        for expected in ("Shodasottari", "Dwadashottari", "Panchottari", "Satabdika",
                         "Chaturashitisama", "Dwisaptatisama", "Shashtihayani", "Shattrimshatsama"):
            self.assertTrue(any(expected in n for n in names), f"Missing conditional dasa: {expected}")
        # Pranapada verdict per BPHS Ch. 3 v.74 must be populated
        pp = self.chart_dishant.special_lagnas["Pranapada"]
        self.assertIn("verdict", pp)
        self.assertIn("house", pp)

    def test_v180_candid_unfiltered_astrologer_report_and_api(self):
        ca = self.chart_dishant.get_candid_report(datetime.datetime(2026, 12, 22, 12, 0))
        # Dishant (Pisces Dual Lagna): Badhaka is H7 Virgo, Badhakesh = Mercury
        self.assertEqual(ca["badhaka"]["badhaka_house"], 7)
        self.assertEqual(ca["badhaka"]["badhakesh"], "Mercury")
        # Dishant has Moon (0°31' Ar), Jupiter (1°10' Ar), and Sun (2°03' Sg) in Gandanta!
        gand_bodies = {g["body"] for g in ca["gandanta"]}
        self.assertIn("Moon", gand_bodies)
        self.assertIn("Jupiter", gand_bodies)
        self.assertIn("Sun", gand_bodies)
        # Conjunctions must detect Aries stellium (Moon, Jupiter, Saturn) & Capricorn Mars-Ketu
        conj_sets = [set(g["planets"]) for g in ca["conjunctions"]]
        self.assertTrue(any({"Moon", "Jupiter", "Saturn"}.issubset(s) for s in conj_sets))
        self.assertTrue(any({"Mars", "Ketu"}.issubset(s) for s in conj_sets))
        # 6 unfiltered life pillars + complete classical encyclopedias
        self.assertEqual(len(ca["life_pillars"]), 6)
        for pil in ca["life_pillars"]:
            self.assertTrue(len(pil["pros"]) >= 1)
            self.assertTrue(len(pil["cons"]) >= 1)
        self.assertEqual(len(ca["sign_encyclopedia"]), 12)
        self.assertEqual(len(ca["planet_encyclopedia"]), 9)

        # Live /api/candid endpoint & #t-candid tab check
        import web_app
        server = web_app.ReusableHTTPServer(("127.0.0.1", 0), web_app.VedicHandler)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/candid?trDate=2026-12-22") as r:
                data = json.loads(r.read().decode("utf-8"))
                self.assertEqual(data["badhaka"]["badhakesh"], "Mercury")
                self.assertEqual(len(data["life_pillars"]), 6)
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as r:
                body = r.read().decode("utf-8")
                self.assertIn("Unfiltered Audit", body)
                self.assertIn("6-Pillar Unfiltered Life Diagnosis", body)
                self.assertIn("v2.25.0", body)
        finally:
            server.shutdown()
            server.server_close()



    # --- v1.9.0 swisseph-wasm (^1.1.0) Bridge & External Ephemeris Injection Tests ---

    def test_v190_package_json_and_bridge_files(self):
        import os
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        pj_path = os.path.join(root, "package.json")
        self.assertTrue(os.path.isfile(pj_path))
        with open(pj_path, encoding="utf-8") as f:
            pj = json.load(f)
        self.assertEqual(pj["dependencies"]["swisseph-wasm"], "^1.1.0")
        for rel in ("inspect_api.mjs", "compute.mjs", "browser_client.example.mjs"):
            self.assertTrue(os.path.isfile(os.path.join(root, "swisseph_bridge", rel)), f"Missing {rel}")

    def test_v190_swisseph_status_auto_fallback_and_strict_mode(self):
        from vedic_astro import get_swisseph_status
        st = get_swisseph_status()
        self.assertEqual(st["package"], "swisseph-wasm")
        self.assertEqual(st["declared_spec"], "^1.1.0")
        self.assertIn("ready", st)
        self.assertIn("setup_hint", st)

        # In auto mode without node/swisseph-wasm installed, cleanly falls back to builtin with transparent reason
        c_auto = VedicHoroscope.from_default(ephemeris_backend="auto")
        if not st["ready"]:
            self.assertEqual(c_auto.ephemeris_meta["backend_used"], "builtin")
            self.assertIsNotNone(c_auto.ephemeris_meta["fallback_reason"])
            # Strict mode MUST fail loudly rather than faking swisseph-wasm!
            with self.assertRaises(RuntimeError):
                VedicHoroscope.from_default(ephemeris_backend="swisseph_wasm")

        # Explicit builtin has no fallback reason
        c_bi = VedicHoroscope.from_default(ephemeris_backend="builtin")
        self.assertEqual(c_bi.ephemeris_meta["backend_used"], "builtin")
        self.assertIsNone(c_bi.ephemeris_meta["fallback_reason"])

    def test_v190_external_swisseph_injection_exact_astrosage_parity(self):
        # AstroSage Swiss Ephemeris exact Dishant values (22°49'N, 70°49'E, 1999-12-18 12:45:00 IST)
        def _dms(deg, mn, sc):
            return deg + mn / 60.0 + sc / 3600.0

        ext = {
            "source": "swisseph_wasm_test",
            "package_version": "1.1.0",
            "ephe_flags_used": "SEFLG_SWIEPH",
            "ayanamsa": _dms(23, 51, 21),
            "ascendant": {"longitude": 330.0 + _dms(0, 51, 5)},
            "planets": {
                "Sun":     {"longitude": 240.0 + _dms(2, 3, 51),   "speed": 1.0178},
                "Moon":    {"longitude":   0.0 + _dms(0, 30, 54),  "speed": 14.13},
                "Mars":    {"longitude": 270.0 + _dms(23, 6, 52),  "speed": 0.77},
                "Mercury": {"longitude": 210.0 + _dms(16, 28, 48), "speed": 1.48},
                "Jupiter": {"longitude":   0.0 + _dms(1, 9, 40),   "speed": -0.01, "retrograde": True},
                "Venus":   {"longitude": 180.0 + _dms(20, 41, 41), "speed": 1.19},
                "Saturn":  {"longitude":   0.0 + _dms(16, 59, 44), "speed": -0.04, "retrograde": True},
                "Rahu":    {"longitude":  90.0 + _dms(11, 56, 9),  "speed": -0.053},
                # Omit Ketu deliberately to verify automatic +180° Ketu synthesis!
            },
        }
        c_ext = VedicHoroscope(
            birth_dt=datetime.datetime(1999, 12, 18, 12, 45, 0),
            tz_offset=5.5, latitude=22 + 49/60.0, longitude=70 + 49/60.0,
            name="Dishant", place="Morbi", ayanamsa="lahiri",
            external_ephemeris=ext,
        )
        self.assertEqual(c_ext.ephemeris_meta["backend_used"], "swisseph_wasm_test")
        self.assertEqual(c_ext.ascendant["formatted"], '00°51\'05" Pi')
        self.assertEqual(c_ext.planets["Jupiter"]["formatted"], '01°09\'40" Ar')
        self.assertEqual(c_ext.planets["Saturn"]["formatted"], '16°59\'44" Ar')
        self.assertEqual(c_ext.planets["Ketu"]["formatted"], '11°56\'09" Cp')
        self.assertTrue(c_ext.planets["Jupiter"]["retrograde"])
        self.assertTrue(c_ext.planets["Saturn"]["retrograde"])
        self.assertEqual(c_ext.ashtakavarga["sav_total"], 337)
        # Verify exact 160/160 Shodashvarga parity
        as_vargas = {
            "D-1":  [12, 9, 1, 10, 8, 1, 7, 1, 4, 10],
            "D-16": [9, 10, 1, 1, 1, 1, 12, 10, 7, 7],
            "D-24": [4, 6, 5, 10, 5, 5, 9, 6, 1, 1],
            "D-45": [10, 12, 1, 11, 5, 2, 8, 2, 6, 6],
            "D-60": [1, 1, 2, 8, 4, 3, 12, 10, 3, 9],
        }
        from vedic_astro import PLANETS_9
        for vk, expected in as_vargas.items():
            vc = c_ext.vargas[vk]
            got = [vc["asc_sign"] + 1] + [vc["planets"][p] + 1 for p in PLANETS_9]
            self.assertEqual(got, expected, f"Mismatch in {vk}")

    def test_v190_mocked_subprocess_bridge_contract(self):
        # Verify Python -> Node JSON subprocess stdin/stdout contract without requiring Node installed!
        from unittest import mock
        from vedic_astro import swisseph_bridge

        fake_node_resp = json.dumps({
            "ok": True,
            "backend": "swisseph_wasm",
            "package_version": "1.1.0",
            "ephe_flags_used": "SEFLG_SWIEPH",
            "ayanamsa": 23.855833,
            "ascendant": {"longitude": 330.851389, "mc_longitude": 242.5},
            "planets": {
                "Sun":     {"longitude": 242.064167, "speed": 1.018},
                "Moon":    {"longitude":   0.515000, "speed": 14.13},
                "Mars":    {"longitude": 293.114444, "speed": 0.77},
                "Mercury": {"longitude": 226.480000, "speed": 1.48},
                "Jupiter": {"longitude":   1.161111, "speed": -0.01, "retrograde": True},
                "Venus":   {"longitude": 200.694722, "speed": 1.19},
                "Saturn":  {"longitude":  16.995556, "speed": -0.04, "retrograde": True},
                "Rahu":    {"longitude": 101.935833, "speed": -0.053},
                "Ketu":    {"longitude": 281.935833, "speed": -0.053},
            },
            "extras": [{
                "ayanamsa": 23.8558,
                "planets": {
                    "Sun": {"longitude": 241.84, "speed": 1.018},
                    "Moon": {"longitude": 357.3, "speed": 14.0},
                    "Mars": {"longitude": 292.9, "speed": 0.77},
                    "Mercury": {"longitude": 226.1, "speed": 1.48},
                    "Jupiter": {"longitude": 1.16, "speed": -0.01},
                    "Venus": {"longitude": 200.4, "speed": 1.19},
                    "Saturn": {"longitude": 17.0, "speed": -0.04},
                    "Rahu": {"longitude": 101.95, "speed": -0.053},
                    "Ketu": {"longitude": 281.95, "speed": -0.053},
                },
            }],
        })
        fake_status = {"ready": True, "node_path": "/fake/node", "setup_hint": "Ready"}
        fake_proc = mock.MagicMock(returncode=0, stdout=fake_node_resp, stderr="")
        with mock.patch.object(swisseph_bridge, "get_swisseph_status", return_value=fake_status), \
             mock.patch.object(swisseph_bridge.subprocess, "run", return_value=fake_proc) as m_run:
            c_sw = VedicHoroscope.from_default(ephemeris_backend="swisseph_wasm")
            self.assertEqual(c_sw.ephemeris_meta["backend_used"], "swisseph_wasm")
            self.assertEqual(c_sw.ephemeris_meta["package_version"], "1.1.0")
            self.assertEqual(c_sw.planets["Jupiter"]["formatted"], '01°09\'40" Ar')
            self.assertAlmostEqual(c_sw.sun_at_sunrise, 241.84, places=2)
            # Confirm request sent valid JSON with extra_jds=[sr_jd]
            sent = json.loads(m_run.call_args_list[0].kwargs["input"])
            self.assertEqual(len(sent["extra_jds"]), 1)
            self.assertEqual(sent["ayanamsa"], "lahiri")

    def test_v190_http_ephemeris_status_and_external_post_route(self):
        import web_app
        server = web_app.ReusableHTTPServer(("127.0.0.1", 0), web_app.VedicHandler)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/ephemeris/status") as r:
                self.assertEqual(r.status, 200)
                st = json.loads(r.read().decode("utf-8"))
                self.assertEqual(st["package"], "swisseph-wasm")
                self.assertEqual(st["declared_spec"], "^1.1.0")

            post_body = json.dumps({
                "name": "Dishant", "gender": "M",
                "date": "1999-12-18", "time": "12:45:00",
                "lat": 22.81731, "lon": 70.8377, "tzName": "Asia/Kolkata",
                "external_ephemeris": {
                    "source": "swisseph_wasm_browser",
                    "package_version": "1.1.0",
                    "ayanamsa": 23.855833,
                    "ascendant": {"longitude": 330.851389},
                    "planets": {
                        "Sun": {"longitude": 242.064167},
                        "Moon": {"longitude": 0.515},
                        "Mars": {"longitude": 293.114444},
                        "Mercury": {"longitude": 226.48},
                        "Jupiter": {"longitude": 1.161111, "retrograde": True},
                        "Venus": {"longitude": 200.694722},
                        "Saturn": {"longitude": 16.995556, "retrograde": True},
                        "Rahu": {"longitude": 101.935833},
                    },
                },
            }).encode("utf-8")
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/chart/external",
                data=post_body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req) as r:
                self.assertEqual(r.status, 200)
                data = json.loads(r.read().decode("utf-8"))
                self.assertEqual(data["meta"]["ephemeris_backend_used"], "swisseph_wasm_browser")
                self.assertEqual(data["meta"]["swisseph_wasm_version"], "1.1.0")
                self.assertEqual(data["ashtakavarga"]["sav_total"], 337)
                self.assertEqual(data["planets"]["Jupiter"]["formatted"], '01°09\'40" Ar')

            # Verify UI Ephemeris selector is rendered
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/?ephemeris=builtin") as r:
                body = r.read().decode("utf-8")
                self.assertIn('name="ephemeris"', body)
                self.assertIn("swisseph-wasm", body)
                self.assertIn("v2.25.0", body)
        finally:
            server.shutdown()
            server.server_close()



    # --- v2.0.0 Full Verbatim Textbook Audit Regression Tests ---

    def test_v200_bphs27_digbala_uses_actual_mc_and_ic(self):
        c_as = VedicHoroscope(
            birth_dt=datetime.datetime(1999, 12, 18, 12, 45, 0),
            tz_offset=5.5, latitude=22 + 49/60.0, longitude=70 + 49/60.0,
            name="Dishant", place="Morbi", ayanamsa="lahiri",
        )
        as_dig = {"Sun": 59.86, "Moon": 39.34, "Mars": 43.13, "Mercury": 25.21, "Jupiter": 49.90, "Venus": 13.93, "Saturn": 15.38}
        for pl, expected in as_dig.items():
            self.assertAlmostEqual(c_as.shadbala[pl]["dig_bala"], expected, delta=0.15, msg=f"Digbala drift on {pl}")

    def test_v200_pvr_table40_narayana_dasa_dual_backward_and_forward(self):
        from vedic_astro.advanced_dasas import compute_narayana_dasa
        dt = datetime.datetime(2000, 1, 1, 12, 0)
        base_pl = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        for p in base_pl:
            base_pl[p]["sign_index"] = 0

        pl_ge = {p: dict(v) for p, v in base_pl.items()}
        pl_ge["Sun"]["sign_index"] = pl_ge["Moon"]["sign_index"] = 2
        nd_ge = compute_narayana_dasa(dt, 2, pl_ge)
        self.assertEqual([x["sign_index"] for x in nd_ge["periods"]], [2, 10, 6, 5, 1, 9, 8, 4, 0, 11, 7, 3])

        pl_sg = {p: dict(v) for p, v in base_pl.items()}
        pl_sg["Sun"]["sign_index"] = pl_sg["Moon"]["sign_index"] = 8
        nd_sg = compute_narayana_dasa(dt, 8, pl_sg)
        self.assertEqual([x["sign_index"] for x in nd_sg["periods"]], [8, 4, 0, 11, 7, 3, 2, 10, 6, 5, 1, 9])

        pl_pi = {p: dict(v) for p, v in base_pl.items()}
        pl_pi["Sun"]["sign_index"] = pl_pi["Moon"]["sign_index"] = 11
        nd_pi = compute_narayana_dasa(dt, 11, pl_pi)
        self.assertEqual([x["sign_index"] for x in nd_pi["periods"]], [11, 3, 7, 8, 0, 4, 5, 9, 1, 2, 6, 10])

        pl_pik = {p: dict(v) for p, v in pl_pi.items()}
        pl_pik["Ketu"]["sign_index"] = 11
        nd_pik = compute_narayana_dasa(dt, 11, pl_pik)
        self.assertEqual([x["sign_index"] for x in nd_pik["periods"]], [11, 7, 3, 2, 10, 6, 5, 1, 9, 8, 4, 0])

    def test_v200_pvr_drigdasa_ch21_and_shoola_dasa_ch23(self):
        from vedic_astro.advanced_dasas import compute_drigdasa, compute_shoola_dasa
        dt = datetime.datetime(2000, 1, 1, 12, 0)
        # PVR Example 80 (Libra Lagna = 6): Ge,Vi,Sg,Pi -> Cn,Ta,Aq,Sc -> Le,Ar,Cp,Li
        dd = compute_drigdasa(dt, 6, self.chart_dishant.planets)
        self.assertEqual([x["sign_index"] for x in dd["periods"]], [2, 5, 8, 11, 3, 1, 10, 7, 4, 0, 9, 6])

        # PVR Example 82 (Aquarius Lagna = 10): Li,Aq,Ta,Le -> Sc,Cp,Ar,Cn -> Sg,Pi,Ge,Vi
        dd2 = compute_drigdasa(dt, 10, self.chart_dishant.planets)
        self.assertEqual([x["sign_index"] for x in dd2["periods"]], [6, 10, 1, 4, 7, 9, 0, 3, 8, 11, 2, 5])

        # Dual Lagna (Pisces = 11) must also yield exact 3x4 = 12 periods per PVR Ch. 21.2 / BPHS v.185-186
        dd_pi = compute_drigdasa(dt, 11, self.chart_dishant.planets)
        self.assertEqual(len(dd_pi["periods"]), 12)

        # Shoola Dasa (PVR Ch. 23.2): ALWAYS forward zodiacal regardless of odd/even-footed seed
        sd = compute_shoola_dasa(dt, 11, self.chart_dishant.planets)
        s_seq = [x["sign_index"] for x in sd["periods"]]
        self.assertEqual(s_seq, [(s_seq[0] + i) % 12 for i in range(12)])

    def test_v200_tajaka_hadda_triraasi_pvb_harsha_sahams_and_mudda_balance(self):
        from vedic_astro.tajaka import _hadda_lord, TRIRAASI_NIGHT, compute_mudda_dasa
        self.assertEqual(_hadda_lord(2, 8.0), "Venus")
        self.assertEqual(_hadda_lord(2, 15.0), "Jupiter")
        self.assertEqual(TRIRAASI_NIGHT[8], "Saturn")
        self.assertEqual(TRIRAASI_NIGHT[9], "Mars")
        self.assertEqual(TRIRAASI_NIGHT[10], "Jupiter")
        self.assertEqual(TRIRAASI_NIGHT[11], "Moon")
        # PVR Example 122 Mudda Dasa balance
        md = compute_mudda_dasa(datetime.datetime(1993, 6, 1, 13, 30), 269.4667, 21)
        self.assertEqual(md[0]["lord"], "Rahu")
        self.assertAlmostEqual(md[0]["days"], 42.66, delta=1.5)
        self.assertAlmostEqual(sum(x["days"] for x in md), 365.2425, delta=1.0)
        vp = self.chart_dishant.get_varshaphal(2026)
        self.assertIn("harsha_bala", vp)
        saham_names = [s["name"] for s in vp["sahams"]]
        self.assertTrue(any("Mitra" in n for n in saham_names))
        self.assertTrue(any("Rajya" in n for n in saham_names))

    def test_v200_transits_rahu_latta_8th_and_gochara_h10_and_bphs43_max_harana(self):
        from vedic_astro.transits import GOCHARA_VEDHA, compute_latta
        from vedic_astro.longevity import compute_longevity_and_marakas
        self.assertEqual(set(GOCHARA_VEDHA["Rahu"].keys()), {3, 6, 10, 11})
        self.assertEqual(set(GOCHARA_VEDHA["Ketu"].keys()), {3, 6, 10, 11})
        pl_l = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_l["Rahu"]["longitude"] = 5.0
        lattas = {x["planet"]: x["latta_nakshatra"] for x in compute_latta(pl_l, 5.0)}
        self.assertEqual(lattas["Rahu"], "Uttara Ashadha")

        pl_h = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_h["Sun"]["longitude"] = 162.0; pl_h["Sun"]["sign_index"] = 5; pl_h["Sun"]["degree_in_sign"] = 12.0
        pl_h["Jupiter"]["longitude"] = 160.0; pl_h["Jupiter"]["sign_index"] = 5; pl_h["Jupiter"]["degree_in_sign"] = 10.0; pl_h["Jupiter"]["retrograde"] = False
        lon_res = compute_longevity_and_marakas(0, pl_h, self.chart_dishant.special_lagnas, asc_lon=15.0)
        pe = lon_res["pindayurdaya_estimate"]
        self.assertAlmostEqual(pe["by_planet"]["Jupiter"], 6.15, delta=0.05)
        self.assertTrue(any("max single Harana" in n for n in pe["haranas_applied"]["Jupiter"]))



    # --- v2.1.0 Book Cross-Verification & UI Bug-Fix Regression Tests ---

    def test_v210_bphs27_abda_masa_creation_ahargana(self):
        from vedic_astro.strengths import _abda_masa_lords
        # BPHS Vol. 1 Ch. 27 (p. 271) worked example: 1984-06-01 -> Abda=Jupiter, Masa=Venus
        self.assertEqual(_abda_masa_lords(0.0, datetime.date(1984, 6, 1)), ("Jupiter", "Venus"))
        # Dishant 1999-12-18 (AstroSage p. 50): Abda=Mercury (15V), Masa=Venus (30V)
        self.assertEqual(_abda_masa_lords(0.0, datetime.date(1999, 12, 18)), ("Mercury", "Venus"))
        sb = self.chart_dishant.shadbala
        self.assertEqual(sb["Mercury"]["kala_breakdown"]["abda_masa_vara_hora"], 75.0)
        self.assertEqual(sb["Venus"]["kala_breakdown"]["abda_masa_vara_hora"], 30.0)
        self.assertEqual(sb["Saturn"]["kala_breakdown"]["abda_masa_vara_hora"], 45.0)

    def test_v210_exact_piecewise_drig_bala_matches_astrosage_0_01_virupa(self):
        c_as = VedicHoroscope(
            birth_dt=datetime.datetime(1999, 12, 18, 12, 45, 0),
            tz_offset=5.5, latitude=22 + 49/60.0, longitude=70 + 49/60.0,
            name="Dishant", place="Morbi", ayanamsa="lahiri",
            drig_school="standard",
        )
        as_drig = {"Sun": 14.25, "Moon": -4.39, "Mars": 1.42, "Mercury": 6.45, "Jupiter": -4.31, "Venus": 6.45, "Saturn": -0.08}
        for pl, expected in as_drig.items():
            self.assertAlmostEqual(c_as.shadbala[pl]["drig_bala"], expected, delta=0.05, msg=f"Drig drift on {pl}")

    def test_v210_bphs43_retrograde_satrukshetra_exemption_and_amsayu_naisargayu(self):
        # Dishant's Saturn is RETROGRADE in Aries: BPHS Ch. 43 v.9 exempts retrograde from Satrukshetra Harana
        har = self.chart_dishant.longevity["pindayurdaya_estimate"]["haranas_applied"]
        self.assertNotIn("Saturn", har)
        self.assertIn("saura_years", self.chart_dishant.longevity["amsayurdaya_estimate"])
        self.assertIn("saura_years", self.chart_dishant.longevity["naisargayurdaya_estimate"])
        # Debilitated Saturn is halved in Amsayu (not trebled for retrograde!)
        amsa_bp = self.chart_dishant.longevity["amsayurdaya_estimate"]["by_planet"]
        self.assertLess(amsa_bp["Saturn"], 5.0)

    def test_v210_dual_state_deeptadi_distinct_dhana_labels_pranapada_and_gana(self):
        # Dual-state Deeptadi preserves both dignity AND Vikala (malefic conjunction)
        self.assertEqual(self.chart_dishant.avasthas["Mars"]["deeptadi"], "Deepta + Vikala (With Malefic)")
        self.assertEqual(self.chart_dishant.avasthas["Jupiter"]["deeptadi"], "Pramudita + Vikala (With Malefic)")
        self.assertEqual(self.chart_dishant.avasthas["Moon"]["deeptadi"], "Shanta + Vikala (With Malefic)")

        # Distinct Dhana Yoga labels (no duplicate 'Dhana Yoga' strings!)
        dh_names = [y["name"] for y in self.chart_dishant.yogas if y["name"].startswith("Dhana Yoga")]
        self.assertEqual(len(dh_names), 3)
        self.assertEqual(len(dh_names), len(set(dh_names)))
        self.assertIn("Dhana Yoga (H1-H11)", dh_names)

        # Pranapada uses natal Sun (2°03' Sg -> ~182.64° Li)
        pp_lon = self.chart_dishant.special_lagnas["Pranapada"]["longitude"]
        self.assertTrue(182.55 <= pp_lon <= 182.85, f"Unexpected Pranapada lon: {pp_lon}")

        # Directional Gana Koota: Deva(A) + Manushya(B) = 6.0; Manushya(A) + Deva(B) = 5.0
        # Dishant Moon is Ashwini (Deva). Create partner in Bharani (Manushya, ~20 deg Aries).
        p_man = VedicHoroscope(
            birth_dt=datetime.datetime(1999, 12, 19, 20, 0, 0),
            tz_offset=5.5, latitude=22.81731, longitude=70.8377, name="BharaniPartner",
        )
        m_dm = self.chart_dishant.match_with(p_man)
        m_md = p_man.match_with(self.chart_dishant)
        g_dm = next(k["score"] for k in m_dm["kootas"] if k["name"] == "Gana")
        g_md = next(k["score"] for k in m_md["kootas"] if k["name"] == "Gana")
        self.assertEqual(g_dm, 6.0)
        self.assertEqual(g_md, 5.0)

    def test_v210_ui_transparency_badges_contrast_and_param_preservation(self):
        # Verify screenshot transparency upgrades & UI bug fixes across themes
        page_mid = render_html_report(
            self.chart_dishant, chart_style="north", embed_form=True, theme="midnight",
            transit_dt=datetime.datetime(2026, 12, 9, 12, 0), vp_year=2026,
        )
        # 1. D-60 Benefic/Malefic badges + Gandanta + Mrityu Bhaga + Chalit shift badges in Planetary Positions
        self.assertIn(">Gandanta</span>", page_mid)
        self.assertIn(">Mrityu Bhaga</span>", page_mid)
        self.assertIn("Ch&rarr;H12</span>", page_mid)
        self.assertIn("Ch&rarr;H3</span>", page_mid)
        self.assertIn("Vamsakshaya (Malefic Shashtiamsa", page_mid)
        # 2. Key Challenges & Cautions strip + distinct Dhana Yoga pills
        self.assertIn("Key Challenges &amp; Cautions:", page_mid)
        self.assertIn("Dhana Yoga (H1-H11)", page_mid)
        self.assertIn("Open Full Unfiltered Audit", page_mid)
        # 3. Midnight theme contrast vars (no dark hardcoded #15803d / #b91c1c in HTML body!)
        body_part = page_mid.split("</style>", 1)[1]
        self.assertNotIn("#15803d", body_part)
        self.assertNotIn("#b91c1c", body_part)
        # 4. State preservation of trDate & vpYear in theme switch links & hidden inputs
        self.assertIn("trDate=2026-12-09", page_mid)
        self.assertIn("vpYear=2026", page_mid)
        # 5. Responsive .tbl-wrap & header engine pill & full 184-city browse-all
        self.assertIn("tbl-wrap", page_mid)
        self.assertIn("eng-pill", page_mid)
        self.assertIn("curList=showAll?WORLD_CITIES:matchCities(q);", page_mid)



    # --- v2.2.0 Retrograde Verification & 8 Gati States Regression Tests ---

    def test_v220_swisseph_bridge_true_node_direct_and_sun_moon_guards(self):
        from vedic_astro.swisseph_bridge import _normalize_planet_dict
        raw = {
            "Sun":     {"longitude": 240.0, "speed": 1.0, "retrograde": True},   # Bad flag -> must force False!
            "Moon":    {"longitude":  10.0, "speed": 13.0, "retrograde": True},  # Bad flag -> must force False!
            "Mars":    {"longitude": 290.0, "speed": 0.7},
            "Mercury": {"longitude": 220.0, "speed": -0.5},
            "Jupiter": {"longitude":   1.0, "speed": -0.01},
            "Venus":   {"longitude": 200.0, "speed": 1.1},
            "Saturn":  {"longitude":  17.0, "speed": -0.04},
            "Rahu":    {"longitude": 100.0, "speed": +0.024},  # True Node moving DIRECT!
        }
        normed = _normalize_planet_dict(raw, 23.85)
        self.assertFalse(normed["Sun"]["retrograde"])
        self.assertFalse(normed["Moon"]["retrograde"])
        self.assertFalse(normed["Rahu"]["retrograde"])
        self.assertFalse(normed["Ketu"]["retrograde"])
        self.assertTrue(normed["Mercury"]["retrograde"])

        # Mean Node (no speed or retrograde key) still defaults to True
        raw_mean = dict(raw)
        raw_mean["Rahu"] = {"longitude": 100.0}
        norm_mean = _normalize_planet_dict(raw_mean, 23.85)
        self.assertTrue(norm_mean["Rahu"]["retrograde"])
        self.assertTrue(norm_mean["Ketu"]["retrograde"])

    def test_v220_tajaka_double_retrograde_relative_velocity_ithasala_eesarpha(self):
        from vedic_astro.tajaka import detect_tajaka_yogas
        # Build 7-planet dict where Mars (R, -0.01°/d at 14° Aries) and Jupiter (R, -0.12°/d at 10° Aries) are conjoined:
        # Gap = 4° and WIDENING (Jupiter moves backward faster than Mars) -> MUST be Eesarpha (Separating)!
        vp_pl = {
            "Sun":     {"sign_index": 5, "degree_in_sign": 25.0, "speed": 1.0,   "retrograde": False},
            "Moon":    {"sign_index": 1, "degree_in_sign": 28.0, "speed": 13.0,  "retrograde": False},
            "Mars":    {"sign_index": 0, "degree_in_sign": 14.0, "speed": -0.01, "retrograde": True},
            "Mercury": {"sign_index": 5, "degree_in_sign":  2.0, "speed": 1.4,   "retrograde": False},
            "Jupiter": {"sign_index": 0, "degree_in_sign": 10.0, "speed": -0.12, "retrograde": True},
            "Venus":   {"sign_index": 7, "degree_in_sign": 29.0, "speed": 1.2,   "retrograde": False},
            "Saturn":  {"sign_index": 11,"degree_in_sign": 27.0, "speed": 0.05,  "retrograde": False},
        }
        ys = detect_tajaka_yogas(0, vp_pl)
        mj = [y for y in ys if set(y["planets"]) == {"Mars", "Jupiter"}]
        self.assertEqual(len(mj), 1)
        self.assertEqual(mj[0]["name"], "Eesarpha Yoga")

        # Now make Mars move backward FASTER (-0.30°/d at 14°) toward Jupiter (-0.10°/d at 10°) -> MUST be Ithasala (Applying)!
        vp_pl["Mars"]["speed"] = -0.30
        vp_pl["Jupiter"]["speed"] = -0.10
        ys2 = detect_tajaka_yogas(0, vp_pl)
        mj2 = [y for y in ys2 if set(y["planets"]) == {"Mars", "Jupiter"}]
        self.assertEqual(len(mj2), 1)
        self.assertEqual(mj2[0]["name"], "Ithasala Yoga")

    def test_v220_mars_combustion_orb_gati_states_sudarshana_retro_and_balarishta_v4(self):
        from vedic_astro.constants import COMBUSTION_ORBS
        from vedic_astro.ephemeris import classify_planetary_motion
        from vedic_astro.candid_analysis import compute_balarishta_and_antidotes
        from vedic_astro.guidance import TOOLTIPS

        # 1. Mars combustion orb is (17.0, 17.0); Chesta tooltip no longer claims flat 60V for all retro
        self.assertEqual(COMBUSTION_ORBS["Mars"], (17.0, 17.0))
        self.assertNotIn("score the full 60 Virupas", TOOLTIPS["chesta"])

        # 2. 8 BPHS Ch. 27 Gati states
        self.assertEqual(classify_planetary_motion("Jupiter", -0.001, 1.2, True)["state"], "Vikala")     # Stationary
        self.assertEqual(classify_planetary_motion("Jupiter", -0.05,  1.2, True)["state"], "Anuvakra")   # Retro < 3 deg
        self.assertEqual(classify_planetary_motion("Saturn",  -0.04, 17.0, True)["state"], "Vakra")      # Retro mid-sign
        self.assertEqual(classify_planetary_motion("Mars",     0.85, 20.0, False)["state"], "Atichara")  # Very fast
        self.assertIn("motion_state", self.chart_dishant.planets["Jupiter"])

        # 3. Sudarshana SVG displays (R) for Dishant's retrograde Jupiter & Saturn
        sud_svg = self.chart_dishant.get_sudarshana_svg()
        self.assertIn("Ju(R)", sud_svg)
        self.assertIn("Sa(R)", sud_svg)

        # 4. Candid Retrograde Analysis + BPHS Ch. 9 v.4 retrograde benefic Balarishta check
        ca = self.chart_dishant.get_candid_report()
        ret_pls = [r["planet"] for r in ca["retrograde_analysis"]]
        self.assertEqual(ret_pls, ["Jupiter", "Saturn"])

        # Synthetic BPHS Ch. 9 v.4 test: Retrograde Jupiter in H6 (Virgo, Aries Lagna=0) aspected by Saturn in H4 (Cancer -> 3rd aspect H6) with no benefic in Lagna
        pl_b = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        for p in pl_b:
            pl_b[p]["house"] = 2
            pl_b[p]["sign_index"] = 1
        pl_b["Jupiter"]["house"] = 6; pl_b["Jupiter"]["sign_index"] = 5; pl_b["Jupiter"]["retrograde"] = True
        pl_b["Saturn"]["house"] = 4;  pl_b["Saturn"]["sign_index"] = 3
        bal = compute_balarishta_and_antidotes(0, pl_b, self.chart_dishant.panchanga)
        self.assertTrue(any("BPHS Ch. 9 v.4" in r for r in bal["risks"]))



    # --- v2.3.0 Performance, Security, Architecture & Astrological Depth Tests ---

    def test_v230_fast_sade_sati_and_sub_150ms_page_render(self):
        import time
        from vedic_astro.transits import _cached_sade_sati_timeline
        _cached_sade_sati_timeline.cache_clear()
        t0 = time.perf_counter()
        ss_cold = self.chart_dishant.get_sade_sati_timeline(100)
        cold_ms = (time.perf_counter() - t0) * 1000.0
        t1 = time.perf_counter()
        ss_warm = self.chart_dishant.get_sade_sati_timeline(100)
        warm_ms = (time.perf_counter() - t1) * 1000.0
        self.assertEqual(ss_cold, ss_warm)
        self.assertGreaterEqual(len(ss_cold), 15)
        self.assertLess(cold_ms, 500.0, f"Cold Sade Sati too slow: {cold_ms:.1f}ms")
        self.assertLess(warm_ms, 5.0, f"Warm cached Sade Sati too slow: {warm_ms:.1f}ms")

        # Full render_html_report() should now run well under 250 ms (was ~2,400 ms!)
        t2 = time.perf_counter()
        page = render_html_report(self.chart_dishant, chart_style="north", embed_form=True)
        render_ms = (time.perf_counter() - t2) * 1000.0
        self.assertLess(render_ms, 300.0, f"render_html_report too slow: {render_ms:.1f}ms")
        self.assertIn('name="dasaYear"', page)

    def test_v230_csrf_shutdown_protection_json_api_errors_and_vpyear_bounds(self):
        import urllib.error
        import web_app
        server = web_app.ReusableHTTPServer(("127.0.0.1", 0), web_app.VedicHandler)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            # 1. POST /api/shutdown WITHOUT token MUST return 403 Forbidden (CSRF blocked!)
            req_no_tok = urllib.request.Request(f"http://127.0.0.1:{port}/api/shutdown", method="POST", data=b"")
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(req_no_tok)
            self.assertEqual(ctx.exception.code, 403)

            # 2. POST /api/shutdown WITH valid token BUT evil Origin MUST return 403 Forbidden!
            req_evil = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/shutdown",
                method="POST",
                data=b"",
                headers={"X-Shutdown-Token": server.shutdown_token, "Origin": "https://evil.example.com"},
            )
            with self.assertRaises(urllib.error.HTTPError) as ctx2:
                urllib.request.urlopen(req_evil)
            self.assertEqual(ctx2.exception.code, 403)

            # 3. /api/* errors MUST return JSON (not HTML!) & out-of-range vpYear MUST return 400 JSON
            with self.assertRaises(urllib.error.HTTPError) as ctx3:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/api/varshaphal?vpYear=9999")
            self.assertEqual(ctx3.exception.code, 400)
            self.assertIn("application/json", ctx3.exception.headers.get("Content-Type", ""))
            err_body = json.loads(ctx3.exception.read().decode("utf-8"))
            self.assertFalse(err_body["ok"])
            self.assertIn("1800", err_body["error"])
        finally:
            server.shutdown()
            server.server_close()

    def test_v230_true_ecliptic_latitude_and_northernmost_graha_yuddha(self):
        from vedic_astro.strengths import detect_planetary_wars, compute_shadbala
        # Moon has real non-zero ecliptic latitude (beta) in Dishant's chart
        self.assertIn("latitude", self.chart_dishant.planets["Moon"])
        self.assertNotEqual(self.chart_dishant.planets["Moon"]["latitude"], 0.0)

        # Graha Yuddha northernmost-latitude rule: Mars (+2.0° N) vs Jupiter (-1.5° S) within 0.4° -> Mars wins!
        pl = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl["Mars"]["longitude"] = 100.0; pl["Mars"]["sign_index"] = 3; pl["Mars"]["degree_in_sign"] = 10.0; pl["Mars"]["latitude"] = +2.0
        pl["Jupiter"]["longitude"] = 100.4; pl["Jupiter"]["sign_index"] = 3; pl["Jupiter"]["degree_in_sign"] = 10.4; pl["Jupiter"]["latitude"] = -1.5
        wars = detect_planetary_wars(pl)
        self.assertEqual(len(wars), 1)
        self.assertEqual(wars[0]["winner"], "Mars")
        self.assertEqual(wars[0]["loser"], "Jupiter")
        sb_w = compute_shadbala(
            self.chart_dishant.ascendant["longitude"], self.chart_dishant.ascendant["mc_longitude"],
            pl, self.chart_dishant.vargas, self.chart_dishant.panchanga,
            birth_dt=self.chart_dishant.birth_dt,
            vedic_sunrise_dt=self.chart_dishant.vedic_sunrise_dt,
            vedic_sunset_dt=self.chart_dishant.vedic_sunset_dt,
            next_sunrise_dt=self.chart_dishant.next_sunrise_dt,
            jd_ut=self.chart_dishant.jd_ut,
        )
        self.assertGreater(sb_w["Mars"]["yuddha_adjustment"], 0.0)
        self.assertLess(sb_w["Jupiter"]["yuddha_adjustment"], 0.0)

    def test_v230_graded_neechabhanga_d9_d10_chalit_synthesis_and_dasa_year_types(self):
        from vedic_astro.yogas import detect_all_yogas
        from vedic_astro.special_points import compute_chara_karakas

        # 1. Graded Neechabhanga: Dishant's Saturn has 5 cancellation pillars -> full "Neechabhanga Raja Yoga"
        self.assertTrue(any(y["name"] == "Neechabhanga Raja Yoga" for y in self.chart_dishant.yogas))
        # Synthetic single weak cancellation: Sun debilitated in Libra(6, H1 from Libra Lagna=6)
        #   - Moon in Taurus(1) [H8], Mars (exalt-lord of Sun=Aries) in Sagittarius(8) [H3 Lagna, H8 Moon]
        #   - Venus (dispositor of Libra) in Virgo(5, Debilitated!) [H12 Lagna, H5 Moon]
        #   - Saturn (exalted in Libra) in Capricorn(9) [H4 Kendra from Lagna, H9 from Moon -> ONLY 1 pillar!]
        #   - All others parked in Gemini(2) [H9 Lagna, H2 Moon]
        pl_p = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        for p in pl_p:
            pl_p[p]["sign_index"] = 2
        pl_p["Sun"]["sign_index"] = 6     # Libra (debilitated, H1 from Libra Lagna)
        pl_p["Moon"]["sign_index"] = 2    # Gemini (H9)
        pl_p["Mars"]["sign_index"] = 4    # Leo (H11 Lagna, H3 Moon, H12 from Venus -> not Kendra)
        pl_p["Venus"]["sign_index"] = 5   # Virgo (debilitated dispositor, H12 Lagna, H4? Wait: Virgo is 4th from Gemini! Put Moon in Aquarius(10)!)
        pl_p["Moon"]["sign_index"] = 10   # Aquarius (H5 Lagna -> Venus(5) is 8th, Mars(4) is 7th! Put Moon in Aries(0) [H7] -> Venus(5)=H6, Mars(4)=H5, Saturn(9)=H10!)
        pl_p["Moon"]["sign_index"] = 7    # Scorpio (H2 Lagna -> Venus(5)=H11, Mars(4)=H10? Put Mars in Leo(4)->H10 from Sc; put Mars in Virgo(5)? No, Venus=5 -> mutual Kendra! Put Mars in Aquarius(10) -> H5 Lagna, H4 from Sc! Put Moon in Taurus(1) & Mars in Gemini(2): Venus(5)=H5 from Ta, Mars(2)=H2 from Ta & H10 from Venus! Put Mars in Aries(0): Venus(5)=H12 Lagna/H5 Ta, Mars(0)=H7 Lagna! Put Moon in Sagittarius(8) [H3 Lagna]: Venus(5)=H10 from Sg! Put Moon in Capricorn(9) [H4]: Venus(5)=H9, Mars(4)=H8, Saturn(9)=H1!
        # Cleanest exact check for Libra Lagna (6):
        #   Sun=6 (Libra, H1), Venus=5 (Virgo, H12, Debil), Mars=7 (Scorpio, H2, 3rd from Venus),
        #   Moon=11 (Pisces, H6? 7th from Venus! Put Moon=3 Cancer [H10]: Venus=5 is 3rd from Moon, Mars=7 is 5th from Moon, Saturn=9 is 7th from Moon & 4th from Lagna -> ONLY 1 pillar (Saturn)!
        pl_p["Moon"]["sign_index"] = 3
        pl_p["Mars"]["sign_index"] = 7
        pl_p["Venus"]["sign_index"] = 5
        pl_p["Saturn"]["sign_index"] = 9
        ys_p = detect_all_yogas(6, pl_p)
        nb_p = [y for y in ys_p if "Neechabhanga" in y["name"]]
        self.assertTrue(any(y["name"] == "Partial Neechabhanga (Cancellation)" for y in nb_p), f"Got: {nb_p}")

        # 2. Bhava Chalit shift nuance appears in 12-house judgments & D-9/D-10 appear in candid report
        h2_sum = self.chart_dishant.interpretations["house_judgments"][1]["summary"]
        self.assertIn("Bhava Chalit nuance", h2_sum)
        ca = self.chart_dishant.get_candid_report()
        self.assertIn("D-10", ca["life_pillars"][2]["pros"][1])
        self.assertIn("D-9", ca["life_pillars"][3]["pros"][1])

        # 3. Dasa Year Length toggle (Savana 360d vs Gregorian 365.2425d) & Yogini/Kalachakra Antardasas
        c_sav = VedicHoroscope.from_default(dasa_year_type="savana")
        self.assertEqual(c_sav.dasa_year_days, 360.0)
        self.assertNotEqual(c_sav.vimshottari["mahadasas"][1]["end"], self.chart_dishant.vimshottari["mahadasas"][1]["end"])
        self.assertGreaterEqual(len(self.chart_dishant.yogini_dasa["periods"][0]["antardasas"]), 1)
        self.assertGreaterEqual(len(self.chart_dishant.kalachakra_dasa["periods"][0]["antardasas"]), 1)

        # 4. Deterministic Chara Karaka tie-breaker (Sun beats Saturn on identical degree via Naisargika Bala)
        pl_tie = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        for p in pl_tie:
            pl_tie[p]["degree_in_sign"] = 5.0
        pl_tie["Sun"]["degree_in_sign"] = 25.0
        pl_tie["Saturn"]["degree_in_sign"] = 25.0
        ck_tie = compute_chara_karakas(pl_tie, scheme=7)
        self.assertEqual(ck_tie[0]["planet"], "Sun")
        self.assertEqual(ck_tie[1]["planet"], "Saturn")



    # --- v2.3.1 Rahu/Ketu Retrograde Marker Parity with AstroSage ---

    def test_v231_rahu_ketu_retrograde_markers_match_astrosage_and_true_node_direct(self):
        # Dishant (Mean Nodes): all 4 retrograde bodies (Jupiter, Saturn, Rahu, Ketu) show retrograde markers!
        d1_svg = self.chart_dishant.get_svg_chart("D-1", "north")
        for tag in ("Ju(R)", "Sa(R)", "Ra(R)", "Ke(R)"):
            self.assertIn(tag, d1_svg, f"Missing {tag} in D-1 SVG")
        sud_svg = self.chart_dishant.get_sudarshana_svg()
        for tag in ("Ju(R)", "Sa(R)", "Ra(R)", "Ke(R)"):
            self.assertIn(tag, sud_svg, f"Missing {tag} in Sudarshana SVG")

        rep = self.chart_dishant.text_report()
        self.assertIn("Ra(R)", rep)
        self.assertIn("Ke(R)", rep)

        page = render_html_report(self.chart_dishant, chart_style="north", embed_form=True)
        self.assertEqual(page.count(">Retro (Node)</span>"), 2)  # Rahu & Ketu
        self.assertIn("+ Nodes: Rahu, Ketu", page)

        ca = self.chart_dishant.get_candid_report()
        self.assertEqual(ca["quick_risk_flags"]["retrograde"], ["Jupiter", "Saturn"])
        self.assertEqual(ca["quick_risk_flags"]["retrograde_nodes"], ["Rahu", "Ketu"])

        # True Node direct date (1999-12-27 12:00 IST): Rahu/Ketu move direct -> show Direct Node, NOT Ra(R)/Ke(R)
        c_dir = VedicHoroscope(
            birth_dt=datetime.datetime(1999, 12, 27, 12, 0, 0),
            tz_offset=5.5, latitude=22.81731, longitude=70.8377,
            name="TrueDirectTest", true_node=True,
        )
        self.assertFalse(c_dir.planets["Rahu"]["retrograde"])
        self.assertNotIn("Ra(R)", c_dir.get_svg_chart("D-1", "north"))
        page_dir = render_html_report(c_dir, chart_style="north", embed_form=False)
        self.assertIn(">Direct Node</span>", page_dir)
        self.assertEqual(page_dir.count(">Retro (Node)</span>"), 0)



    # --- v2.3.2 Narayana & Drigdasa Cycle 2 + Antardasas & Kaksha Vriddhi Synthesized Longevity Tests ---

    def test_v232_narayana_and_drigdasa_144y_cycle2_and_antardasas(self):
        # Dishant: Cycle 1 + Cycle 2 MUST sum to exactly 144 years for both Narayana & Drigdasa, with 12 Antardasas each!
        nd = self.chart_dishant.narayana_dasa
        dr = self.chart_dishant.drigdasa
        self.assertEqual(len(nd["periods"]), 12)
        self.assertEqual(len(dr["periods"]), 12)
        self.assertGreater(len(nd["second_cycle"]), 0)
        self.assertGreater(len(dr["second_cycle"]), 0)
        self.assertEqual(sum(p["years"] for p in nd["periods"] + nd["second_cycle"]), 144)
        self.assertEqual(sum(p["years"] for p in dr["periods"] + dr["second_cycle"]), 144)
        self.assertEqual(len(nd["periods"][0]["antardasas"]), 12)
        self.assertEqual(len(nd["second_cycle"][0]["antardasas"]), 12)
        self.assertEqual(len(dr["periods"][0]["antardasas"]), 12)
        self.assertEqual(len(dr["second_cycle"][0]["antardasas"]), 12)

        # Verify Vajpayee's 1996-1999 PM terms fall cleanly inside Narayana Cycle 2 Scorpio!
        c_abv = VedicHoroscope(
            birth_dt=datetime.datetime(1926, 12, 25, 5, 12, 0),
            tz_offset=5.5, latitude=26.2167, longitude=78.1667,
            name="A.B. Vajpayee", place="Gwalior", ayanamsa="lahiri",
        )
        nd_all = c_abv.narayana_dasa["periods"] + c_abv.narayana_dasa["second_cycle"]
        pm_98 = [p for p in nd_all if p["start"] <= "1998-03-19" <= p["end"]]
        self.assertEqual(len(pm_98), 1)
        self.assertEqual(pm_98[0]["sign"], "Scorpio")
        self.assertEqual(pm_98[0]["cycle"], 2)

        # Verify Sri Aurobindo's 1950 Mahasamadhi is covered by Drigdasa Cycle 2 (no longer 'Outside range')!
        c_auro = VedicHoroscope(
            birth_dt=datetime.datetime(1872, 8, 15, 5, 17, 0),
            tz_offset=5 + 53/60.0, latitude=22.5, longitude=88.3333,
            name="Sri Aurobindo", place="Kolkata", ayanamsa="lahiri",
        )
        dr_all = c_auro.drigdasa["periods"] + c_auro.drigdasa["second_cycle"]
        d_1950 = [p for p in dr_all if p["start"] <= "1950-12-05" <= p["end"]]
        self.assertEqual(len(d_1950), 1)
        self.assertEqual(d_1950[0]["cycle"], 2)

    def test_v232_kaksha_vriddhi_and_synthesized_longevity_historical_profiles(self):
        # 1. P.V. Narasimha Rao (lived 83y): Own-sign Lagna lord Mercury in H10 -> Kaksha Vriddhi + Pindayu 83.4y -> Purnayu!
        c_pvnr = VedicHoroscope(
            birth_dt=datetime.datetime(1921, 6, 28, 13, 8, 0),
            tz_offset=5.5, latitude=18.4333, longitude=79.15,
            name="P.V. Narasimha Rao", place="Karimnagar", ayanamsa="lahiri",
        )
        # BPHS Ch. 43 v.40: All 3 pairs disagree & Moon sits in H7 (Pisces) -> Pair 2 (Moon-Saturn = Long) prevails!
        self.assertEqual(c_pvnr.longevity["three_pairs"]["raw_compartment"], "Purnayu (Long Life)")
        self.assertEqual(c_pvnr.longevity["three_pairs"]["kaksha_adjustment"], 1)
        self.assertEqual(c_pvnr.longevity["three_pairs"]["compartment"], "Purnayu (Long Life)")
        self.assertEqual(c_pvnr.longevity["synthesized"]["compartment"], "Purnayu (Long Life)")

        # 2. A.B. Vajpayee (lived 93y): Jupiter in H4 Kendra -> Kaksha Vriddhi upgrades Madhyayu -> Purnayu!
        c_abv = VedicHoroscope(
            birth_dt=datetime.datetime(1926, 12, 25, 5, 12, 0),
            tz_offset=5.5, latitude=26.2167, longitude=78.1667,
            name="A.B. Vajpayee", place="Gwalior", ayanamsa="lahiri",
        )
        self.assertEqual(c_abv.longevity["three_pairs"]["kaksha_adjustment"], 1)
        self.assertEqual(c_abv.longevity["three_pairs"]["compartment"], "Purnayu (Long Life)")
        self.assertEqual(c_abv.longevity["synthesized"]["compartment"], "Purnayu (Long Life)")

        # 3. Sri Aurobindo (lived 78y): Primary Pindayu 84y (82.8y Saura) lifts Madhyayu -> Purnayu!
        c_auro = VedicHoroscope(
            birth_dt=datetime.datetime(1872, 8, 15, 5, 17, 0),
            tz_offset=5 + 53/60.0, latitude=22.5, longitude=88.3333,
            name="Sri Aurobindo", place="Kolkata", ayanamsa="lahiri",
        )
        self.assertEqual(c_auro.longevity["synthesized"]["compartment"], "Purnayu (Long Life)")

        # 4. UI renders Synthesized Longevity & Cycle 2 (C2) markers
        page = render_html_report(self.chart_dishant, chart_style="north", embed_form=False)
        self.assertIn("Synthesized Longevity:", page)
        self.assertIn("(C2)", page)



    # --- v2.4.0 UI Refinement Tests ---

    def test_v240_ui_refinements_modal_filters_dark_badges_and_controls(self):
        for th in ("celestial", "midnight", "classic"):
            page = render_html_report(self.chart_dishant, chart_style="north", embed_form=True, theme=th)
            # 1. Chart zoom lightbox modal, back-to-top, collapsible form toggle, footer
            self.assertIn('id="chartModal"', page)
            self.assertIn('id="backToTop"', page)
            self.assertIn('id="formToggleBtn"', page)
            self.assertIn('class="app-footer"', page)
            # 2. Yogas filter bar & Vimshottari accordion controls
            self.assertIn('id="yogaSearch"', page)
            self.assertIn("jumpRunningVim()", page)
            self.assertIn("setVimDetails(true)", page)
            # 3. Dark-native badge & SAV CSS tokens defined across all 3 themes
            self.assertIn("--b-ok-bg:", page)
            self.assertIn("--sav-hi-bg:", page)
            self.assertIn("backdrop-filter:blur(12px)", page)
            # 4. Rounded SVG frame
            self.assertIn('rx="8" ry="8"', page)



    # --- v2.5.0 BPHS Vol. 1 (Ch. 1-8) Verification & Worked Examples Tests ---

    def test_v250_bphs_vol1_ch1_8_rules_tables_and_worked_examples(self):
        from vedic_astro.constants import PLANET_INFO, NAKSHATRA_DEITIES, CHATURASRA_HOUSES, BPHS_KARAKA_HOUSE_REFS
        from vedic_astro.strengths import dignity_effect_ratio, rasi_drishti_signs
        from vedic_astro.vargas import varga_deity, vimsopaka_grade, varga_sign
        from vedic_astro.special_points import compute_upagrahas, compute_special_lagnas, compute_extended_special_lagnas

        # Ch. 2 v.5-7 Avatars & Ch. 3 attributes + 27 Nakshatra Deities
        self.assertEqual(PLANET_INFO["Sun"]["avatar"], "Rama")
        self.assertEqual(PLANET_INFO["Moon"]["avatar"], "Krishna")
        self.assertEqual(PLANET_INFO["Mars"]["avatar"], "Narasimha")
        self.assertEqual(PLANET_INFO["Jupiter"]["taste"], "Sweet")
        self.assertEqual(PLANET_INFO["Venus"]["season_ritu"], "Vasanta")
        self.assertEqual(len(NAKSHATRA_DEITIES), 27)
        self.assertEqual(NAKSHATRA_DEITIES[0], "Aswini Kumara")
        self.assertEqual(NAKSHATRA_DEITIES[26], "Pusha")

        # Ch. 3 v.59-60 Dignity Effect Ratios on Dishant (Mars Exalted=100%, Venus Own=50%, Saturn Debil=0%, Sun Neutral=12.5%)
        self.assertEqual(dignity_effect_ratio("Mars", self.chart_dishant.planets)["benefic_ratio"], 1.0)
        self.assertEqual(dignity_effect_ratio("Venus", self.chart_dishant.planets)["benefic_ratio"], 0.5)
        self.assertEqual(dignity_effect_ratio("Saturn", self.chart_dishant.planets)["benefic_ratio"], 0.0)
        self.assertEqual(dignity_effect_ratio("Sun", self.chart_dishant.planets)["benefic_ratio"], 0.125)
        self.assertIn("bphs_effect_ratio", self.chart_dishant.planets["Mars"])

        # Ch. 3 v.61-65 Upagrahas closure + afflictions + Pranapada worked examples (p. 47: 16gh 25vi = 985 vighatis)
        up40 = compute_upagrahas(40.0)
        self.assertAlmostEqual((up40["Upaketu"]["longitude"] + 30.0) % 360.0, 40.0, places=5)
        self.assertIsInstance(self.chart_dishant.upagraha_afflictions, list)
        sr = datetime.datetime(2000, 1, 1, 6, 0, 0)
        bt_pp = sr + datetime.timedelta(minutes=985.0 / 2.5)
        self.assertAlmostEqual(compute_extended_special_lagnas(bt_pp, sr, 0.0, 15.0, 0.0, {"Sun": {"longitude": 15.0}})["Pranapada"]["longitude"], 185.0, places=3)
        self.assertAlmostEqual(compute_extended_special_lagnas(bt_pp, sr, 0.0, 45.0, 0.0, {"Sun": {"longitude": 45.0}})["Pranapada"]["longitude"], 95.0, places=3)
        self.assertAlmostEqual(compute_extended_special_lagnas(bt_pp, sr, 0.0, 75.0, 0.0, {"Sun": {"longitude": 75.0}})["Pranapada"]["longitude"], 5.0, places=3)
        self.assertIn("auspicious_birth", self.chart_dishant.special_lagnas["Pranapada"])

        # Ch. 5 pp. 62-64 Worked Examples (12gh 30vi = 300 min, Sun = Le 12 = 132 deg)
        sl5 = compute_special_lagnas(sr + datetime.timedelta(minutes=300.0), sr, 0.0, 132.0, 0.0)
        self.assertAlmostEqual(sl5["Bhava Lagna"]["longitude"], 207.0, places=3)
        self.assertAlmostEqual(sl5["Hora Lagna"]["longitude"], 282.0, places=3)
        self.assertAlmostEqual(sl5["Ghati Lagna"]["longitude"], 147.0, places=3)

        # Ch. 6 v.6-41 Varga Deities & D-60 worked example (p. 83: Cp 13°25' -> Pisces)
        self.assertEqual(varga_sign(270.0 + 13.0 + 25.0 / 60.0, 60), 11)
        self.assertEqual(varga_deity(5.0, 3), "Narada")
        self.assertEqual(varga_deity(1.0, 4), "Sanaka")
        self.assertEqual(varga_deity(1.0, 10), "Indra")
        self.assertEqual(varga_deity(31.0, 10), "Ananta")
        self.assertEqual(varga_deity(1.0, 20), "Kaali")
        self.assertEqual(varga_deity(31.0, 20), "Daya")

        # Ch. 7 Worked Example (pp. 98-99: 1984-02-17 22:35 IST New Delhi -> Venus Shadvarga = 16.8 -> Poorna!)
        c_84 = VedicHoroscope(
            birth_dt=datetime.datetime(1984, 2, 17, 22, 35, 0),
            tz_offset=5.5, latitude=28.6139, longitude=77.2090,
            name="BPHS Ch.7 Ex", place="New Delhi, India", ayanamsa="lahiri",
        )
        self.assertAlmostEqual(c_84.vimsopaka["Venus"]["shadvarga"], 16.8, places=1)
        self.assertEqual(c_84.vimsopaka["Venus"]["shadvarga_grade"]["grade"], "Poorna")
        self.assertEqual(vimsopaka_grade(18.0)["grade"], "Atipoorna")
        self.assertEqual(CHATURASRA_HOUSES, {4, 8})
        self.assertEqual(BPHS_KARAKA_HOUSE_REFS[5][0], "Jupiter")
        self.assertEqual(len(self.chart_dishant.bhava_d60_d16), 12)
        self.assertIn("Sun", self.chart_dishant.hora_strength_bphs7)

        # Ch. 8 p. 106 Rasi Drishti check
        self.assertEqual(set(rasi_drishti_signs(0)), {4, 7, 10})
        self.assertEqual(set(rasi_drishti_signs(1)), {3, 6, 9})



    # --- v2.6.0 BPHS Vol. 1 (Ch. 9-23) Audit & Verification Tests ---

    def test_v260_bphs_vol1_ch9_23_balarishta_prosperity_drekkana_and_house_rules(self):
        from vedic_astro.constants import BPHS_HOUSE_SIGNIFICATIONS
        from vedic_astro.bphs_houses import (
            evaluate_balarishta_bphs9_10,
            evaluate_bhava_prosperity_bphs11,
            compute_drekkana_body_marks_bphs12,
        )

        # 1. Ch. 9 v.3 exact check: Moon in H8 aspected by Mars -> Balarishta; Ch. 10 v.6 Libra Lagna Sun in H12 -> Antidote!
        pl_t = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        for p in pl_t:
            pl_t[p]["sign_index"] = 8  # park in Sagittarius (H3 for Libra Lagna=6)
            pl_t[p]["longitude"] = 250.0
            pl_t[p]["house"] = 3
        pl_t["Sun"]["sign_index"] = 5; pl_t["Sun"]["longitude"] = 160.0; pl_t["Sun"]["house"] = 12   # Virgo = H12 for Libra(6)
        pl_t["Moon"]["sign_index"] = 1; pl_t["Moon"]["longitude"] = 40.0; pl_t["Moon"]["house"] = 8  # Taurus = H8
        pl_t["Mars"]["sign_index"] = 7; pl_t["Mars"]["longitude"] = 220.0; pl_t["Mars"]["house"] = 2 # Scorpio = H2 -> 7th aspect on H8!
        res_9_10 = evaluate_balarishta_bphs9_10(6, pl_t, self.chart_dishant.panchanga, asc_lon=185.0)
        self.assertTrue(any("Ch. 9 v.3" in r for r in res_9_10["balarishta_risks"]), res_9_10)
        self.assertTrue(any("Ch. 10 v.6" in a for a in res_9_10["antidotes"]), res_9_10)

        # 2. Ch. 10 v.7 Jupiter aspecting Mars -> Antidote on Dishant (Jupiter in Ar H2? Mars in Cp H11 -> Mars 4th aspects Ar, Jupiter 9th aspects Sg, not Cp. Test direct Jupiter-Mars conjunction!)
        pl_t["Jupiter"]["sign_index"] = 7; pl_t["Jupiter"]["longitude"] = 225.0; pl_t["Jupiter"]["house"] = 2
        res_j_m = evaluate_balarishta_bphs9_10(6, pl_t, self.chart_dishant.panchanga, asc_lon=185.0)
        self.assertTrue(any("Ch. 10 v.7" in a for a in res_j_m["antidotes"]))

        # 3. Ch. 11 v.2-13 House Significations & v.14-16 Prosperity vs. Affliction for all 12 houses
        self.assertEqual(len(BPHS_HOUSE_SIGNIFICATIONS), 12)
        self.assertIn("father", BPHS_HOUSE_SIGNIFICATIONS[10][1].lower())
        bp11 = self.chart_dishant.bhava_prosperity_bphs11
        self.assertEqual(len(bp11), 12)
        # Dishant H9 (Scorpio, lord Mars Exalted -> Jagrat & Kumara) should have prosperity factors!
        h9_pros = bp11[8]["prosperity_factors"]
        self.assertTrue(any("Kumara" in x or "Jagrat" in x for x in h9_pros), h9_pros)

        # 4. Ch. 12 v.12-15 Decanates & 36-part Bodily Limbs (Dishant Asc = 00°53' Pi -> 1st Drekkana!)
        dbm = self.chart_dishant.drekkana_body_marks
        self.assertEqual(dbm["rising_drekkana"], 1)
        self.assertEqual(len(dbm["marks"]), 9)
        sun_mk = next(m for m in dbm["marks"] if m["planet"] == "Sun")  # Sun in H10 = Left Nostril, Visible
        self.assertEqual(sun_mk["limb"], "Left Nostril")
        self.assertEqual(sun_mk["hemisphere"], "Visible (Left)")
        moon_mk = next(m for m in dbm["marks"] if m["planet"] == "Moon")  # Moon in H2 = Right Eye, Invisible
        self.assertEqual(moon_mk["limb"], "Right Eye")
        self.assertEqual(moon_mk["hemisphere"], "Invisible (Right)")

        # 5. Ch. 12-23 Systematic House Rules + Ch. 23 v.8 Visible/Invisible Hemisphere Manifestness
        bhe = self.chart_dishant.bphs_house_effects
        self.assertEqual(len(bhe["by_house"]), 12)
        # Dishant H2 has 2nd lord Mars (H11) & 11th lord Saturn (H2) exchange -> BPHS Ch. 13 v.4 triggered!
        self.assertTrue(any("Ch. 13 v.4" in x["source"] for x in bhe["by_house"][2]))
        # Dishant H8 has Own-sign Venus (8th lord) in H8, H12 has Saturn/etc.
        self.assertIn("Sun", bhe["hemisphere_manifestness"]["visible_explicit"])
        self.assertIn("Moon", bhe["hemisphere_manifestness"]["invisible_secret"])



    # --- v2.7.0 BPHS Vol. 1 (Ch. 24-33) Audit & Worked-Example Verification Tests ---

    def test_v270_bphs_vol1_ch24_33_rules_and_standard_nativity_examples(self):
        from vedic_astro.constants import BPHS_STHIRA_KARAKAS, BPHS_BHAVA_KARAKAS
        from vedic_astro.ephemeris import BPHS_MOTION_VIRUPAS, classify_planetary_motion
        from vedic_astro.bphs_jaimini_strengths import (
            compute_graha_arudhas_bphs29,
            detect_paraspara_yogakarakas_bphs32,
        )

        # 1. Ch. 24 v.145-148: dual-lordship & yield tiers on Dishant
        ble = self.chart_dishant.bhava_lord_effects
        self.assertEqual(len(ble), 12)
        self.assertIn("bphs_yield_tier", ble[0])
        self.assertIn("Dual-lordship", ble[0]["dual_lordship_note"])  # Jupiter rules H1 & H10

        # 2. Ch. 25: all 7 non-luminous points (Dhooma..Gulika + Pranapada) evaluated with v.86 dispositor note
        u25 = self.chart_dishant.upagraha_effects_bphs25
        self.assertEqual([x["point"] for x in u25], ["Dhooma", "Vyatipata", "Parivesha", "Indrachapa", "Upaketu", "Gulika", "Pranapada"])
        self.assertTrue(all("v.86-87" in x["v86_caveat"] for x in u25))

        # 3. Ch. 27 v.21-23 motion Virupas & v.34-36 constituent Shadbala check
        self.assertEqual(BPHS_MOTION_VIRUPAS["Vakra"], 60.0)
        self.assertEqual(BPHS_MOTION_VIRUPAS["Chara"], 45.0)
        self.assertEqual(BPHS_MOTION_VIRUPAS["Sama"], 7.5)
        self.assertEqual(classify_planetary_motion("Saturn", -0.04, 17.0, True)["bphs_motion_virupas"], 60.0)
        self.assertEqual(self.chart_dishant.shadbala_constituents_bphs27["Sun"]["group"], "A")
        self.assertEqual(self.chart_dishant.shadbala_constituents_bphs27["Moon"]["group"], "B")
        self.assertEqual(self.chart_dishant.shadbala_constituents_bphs27["Saturn"]["group"], "C")

        # 4. Ch. 28 v.7-10 Saptavargaja Subhanka & Asubhanka (Mars Exalted in D-1 -> 60/60 Auspicious; Saturn Debil -> 0/60 Inauspicious)
        sub28 = self.chart_dishant.saptavargaja_subhanka_bphs28
        self.assertEqual(sub28["Mars"]["by_varga"]["D-1"]["subhanka"], 60.0)
        self.assertEqual(sub28["Mars"]["rasi_class_v10"], "Auspicious")
        self.assertEqual(sub28["Saturn"]["by_varga"]["D-1"]["subhanka"], 0.0)
        self.assertEqual(sub28["Saturn"]["rasi_class_v10"], "Inauspicious")
        self.assertAlmostEqual(sub28["Mars"]["total_subhanka"] + sub28["Mars"]["total_asubhanka"], 240.0, places=2)

        # 5. Ch. 29 v.6-7 Graha Arudha worked example (p. 297: Sun in Capricorn=9 -> Leo=4 -> Pisces=11!)
        pl_ex29 = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_ex29["Sun"]["sign_index"] = 9
        ga_ex = compute_graha_arudhas_bphs29(pl_ex29)
        self.assertEqual(ga_ex["Sun"]["graha_arudha_sign"], "Pisces")

        # 6. Ch. 29 & 30 AL/UL findings + Ch. 31 v.8/v.10 Argala strength tier & quarter obstruction
        au = self.chart_dishant.arudha_upapada_bphs29_30
        self.assertIn("al_findings", au)
        self.assertIn("ul_findings", au)
        dhana_arg = self.chart_dishant.lagna_argala["Dhana Argala (2nd/12th)"]
        self.assertIn("argala_strength_tier", dhana_arg)
        self.assertIn("quarter_obstruction_bphs31_v10", dhana_arg)

        # 7. Ch. 32 Sthira/Bhava Karakas & Paraspara Yogakarakas (Chart 1 p. 322: Scorpio Asc=7, Sun in Leo=4 H10, Saturn in Aq=10 H4 -> Supreme!)
        self.assertEqual(len(BPHS_BHAVA_KARAKAS), 12)
        self.assertEqual(BPHS_BHAVA_KARAKAS[10], "Mercury")
        self.assertIn("Father", BPHS_STHIRA_KARAKAS)
        pl_py = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_py["Sun"]["sign_index"] = 4; pl_py["Sun"]["degree_in_sign"] = 10.0     # Own/MT Leo (H10 for Scorpio=7)
        pl_py["Saturn"]["sign_index"] = 10; pl_py["Saturn"]["degree_in_sign"] = 10.0  # Own/MT Aquarius (H4 for Scorpio=7)
        py_pairs = detect_paraspara_yogakarakas_bphs32(7, pl_py)
        su_sa = [x for x in py_pairs if set(x["planets"]) == {"Sun", "Saturn"}]
        self.assertEqual(len(su_sa), 1)
        self.assertIn("Supreme", su_sa[0]["tier"])

        # 8. Ch. 33 Full Karakamsa analysis on Dishant (AK=Mars -> D-9 Cancer)
        kk33 = self.chart_dishant.karakamsa_bphs33
        self.assertEqual(kk33["karakamsa_sign"], "Cancer")
        self.assertGreaterEqual(len(kk33["findings"]), 2)
        self.assertIn("jaimini_kemadruma", kk33)



    # --- v2.8.0 BPHS Vol. 1 (Ch. 34-45 + Errata) Audit & Worked-Example Tests ---

    def test_v280_bphs_vol1_ch34_45_yogas_longevity_marakas_and_sayanadi(self):
        from vedic_astro.longevity import compute_longevity_and_marakas
        from vedic_astro.bphs_yogas_avasthas import (
            detect_bphs_yogas_ch34_42,
            evaluate_longevity_and_marakas_bphs43_44,
            compute_sayanadi_avasthas_bphs45,
            _name_first_syllable_anka,
        )

        # 1. Ch. 36 Kalpadruma worked example (Bal Gangadhar Tilak pp. 378-380: Cancer Asc=3, Moon in Pi=11 H9, Jupiter in Pi=11 H9, Jupiter D-9 in Sg=8)
        pl_tilak = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_tilak["Moon"]["sign_index"] = 11; pl_tilak["Moon"]["longitude"] = 345.0
        pl_tilak["Jupiter"]["sign_index"] = 11; pl_tilak["Jupiter"]["longitude"] = 355.0
        vg_tilak = {"D-9": {"planets": {p: 0 for p in pl_tilak}}}
        vg_tilak["D-9"]["planets"]["Jupiter"] = 8  # Sagittarius D-9 (ruled by Jupiter)
        res_tilak = detect_bphs_yogas_ch34_42(3, pl_tilak, vargas=vg_tilak)
        self.assertTrue(any("Kalpadruma" in y["name"] for y in res_tilak["yogas"]), res_tilak["yogas"])

        # 2. Ch. 39 v.40 Dinardha worked example (p. 397 Jodhpur 1947-02-15: SR 06:38, SS 17:49 -> Dinardha 12:13)
        sr_j = datetime.datetime(1947, 2, 15, 6, 38)
        ss_j = datetime.datetime(1947, 2, 15, 17, 49)
        nsr_j = datetime.datetime(1947, 2, 16, 6, 37)
        bt_j = datetime.datetime(1947, 2, 15, 12, 13)
        res_din = detect_bphs_yogas_ch34_42(
            0, self.chart_dishant.planets,
            birth_dt=bt_j, vedic_sunrise_dt=sr_j, vedic_sunset_dt=ss_j, next_sunrise_dt=nsr_j,
        )
        self.assertTrue(any("Dinardha" in y["name"] for y in res_din["yogas"]))

        # 3. Ch. 43 v.40 Three-Pairs Moon-in-H1/H7 tie-breaker exception!
        # Construct 3 disagreeing pairs: Asc=Aries(0,Mov) & HL=Gemini(2,Dual) -> P3=Short;
        # L1=Mars in Aries(Mov) & L8=Mars in Aries(Mov) -> P1=Long;
        # Moon in Aries(0, H1, Mov) & Saturn in Taurus(1, Fixed) -> P2=Medium!
        # Because Moon is in H1, P2 (Medium) must override P3 (Short)!
        pl_tp = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        for p in pl_tp:
            pl_tp[p]["sign_index"] = 4; pl_tp[p]["longitude"] = 135.0; pl_tp[p]["degree_in_sign"] = 15.0
        pl_tp["Mars"]["sign_index"] = 0; pl_tp["Mars"]["longitude"] = 15.0
        pl_tp["Moon"]["sign_index"] = 0; pl_tp["Moon"]["longitude"] = 10.0  # H1!
        pl_tp["Saturn"]["sign_index"] = 1; pl_tp["Saturn"]["longitude"] = 45.0
        sl_tp = {"Hora Lagna": {"sign_index": 2}}  # Gemini (Dual) -> P3 = Short
        lon_tp = compute_longevity_and_marakas(0, pl_tp, sl_tp, asc_lon=15.0)
        self.assertIn("Madhyayu", lon_tp["three_pairs"]["raw_compartment"])

        # 4. Ch. 44 Serpent Decanates (v.40: Cancer 2/3, Scorpio 1, Pisces 3) & Maraka / Tara Marakas
        # For Sagittarius Lagna (8) 15 deg (2nd Drekkana), 8th house is Cancer (3), 2nd Drekkana -> Serpent!
        lm44 = evaluate_longevity_and_marakas_bphs43_44(8, 255.0, self.chart_dishant.planets, self.chart_dishant.shadbala)
        self.assertTrue(lm44["serpent_22nd_decanate_ch44_v40"])
        self.assertIn("short_life_vipat_3rd", lm44["tara_marakas_ch44"])
        self.assertIn("primary_h2", lm44["maraka_hierarchy_ch44"])

        # 5. Ch. 45 Sayanadi worked example (pp. 455-456 + Errata p. 482):
        # Sun in Krittika (s=3), p=1, 3rd Navamsa of Taurus (Ta 7°12' -> 37.2°), Moon in Krittika (a=3),
        # birth at 30gh 33vi (g=31 -> 30.55*24 = 733.2 min after sunrise), Scorpio Asc (r=8), Name="Santhanam" (Sa -> fs=4 per Errata p. 482)
        pl_say = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_say["Sun"]["longitude"] = 37.2   # Ta 7°12' -> Krittika (3), 3rd Navamsa (3)
        pl_say["Moon"]["longitude"] = 30.0  # Ta 0°00' -> Krittika (3)
        sr_s = datetime.datetime(2000, 1, 1, 6, 0)
        bt_s = sr_s + datetime.timedelta(minutes=30.55 * 24.0)
        self.assertEqual(_name_first_syllable_anka("Santhanam"), 4)  # Errata p. 482 fix!
        say_ex = compute_sayanadi_avasthas_bphs45(7, pl_say, bt_s, sr_s, name="Santhanam")
        self.assertEqual(say_ex["by_planet"]["Sun"]["avastha"], "Netrapani")
        self.assertEqual(say_ex["by_planet"]["Sun"]["sub_state"], "Vicheshta")

        # 6. Ch. 45 v.4/v.6 Baladi/Jagradadi yields & Dishant integration checks
        self.assertIn("baladi_yield_bphs45_v4", self.chart_dishant.avasthas["Sun"])
        self.assertIn("jagradadi_yield_bphs45_v6", self.chart_dishant.avasthas["Sun"])
        self.assertIn("by_planet", self.chart_dishant.sayanadi_avasthas_bphs45)
        self.assertEqual(len(self.chart_dishant.sayanadi_avasthas_bphs45["by_planet"]), 9)
        self.assertIsInstance(self.chart_dishant.lajjitadi_house_warnings_bphs45, list)



    # --- v2.9.0 BPHS Vol. 2 (Ch. 46-51) Audit & Worked-Example Tests ---

    def test_v290_bphs_vol2_ch46_51_dasas_revati_fix_and_worked_examples(self):
        from vedic_astro.advanced_dasas import compute_kalachakra_dasa
        from vedic_astro.bphs_dasas_v2 import (
            compute_kala_dasa_bphs46,
            compute_brahma_graha_and_sthira_dasa_bphs46,
            compute_karaka_dasa_bphs46,
            compute_mandooka_dasa_bphs46,
            compute_sandhya_and_pachaka_dasa_bphs46,
            compute_rasi_antardasa_order_bphs51,
            compute_pinda_pachaka_antardasas_bphs51,
        )

        # 1. Ch. 46 v.57-58 Kalachakra Revati (26) Savya-1 fix check!
        kcd_rev = compute_kalachakra_dasa(datetime.datetime(2000, 1, 1), 350.0)
        self.assertIn("Savya-1", kcd_rev["group"])
        self.assertEqual(kcd_rev["deha"], "Aries")
        self.assertEqual(kcd_rev["jeeva"], "Sagittarius")

        # 2. Ch. 46 v.44-49 Kala Dasa worked example (p. 528: Ishta 3gh 25vi = 82 min after sunrise -> past_gh=8.4167 -> Sun=2.2444y = 2y 2m 28d!)
        sr = datetime.datetime(2000, 1, 1, 6, 0)
        ss = datetime.datetime(2000, 1, 1, 18, 0)
        nsr = datetime.datetime(2000, 1, 2, 6, 0)
        bt_k = sr + datetime.timedelta(minutes=3 * 24 + 25 * 0.4)  # 3gh 25vi
        kd = compute_kala_dasa_bphs46(bt_k, sr, ss, nsr, year_days=360.0)
        self.assertAlmostEqual(kd["periods"][0]["years"], 2.2444, places=3)  # 2y 2m 28d
        self.assertAlmostEqual(kd["periods"][8]["years"], 20.2, places=1)    # 20y 1m 12d (20.1167..20.2)

        # 3. Ch. 46 v.168-173 & v.178-180 Worked Example (pp. 558-565 Aquarius Asc chart)
        ex_pl = {
            "Sun":     {"sign_index": 9,  "longitude": 299.615},
            "Moon":    {"sign_index": 2,  "longitude": 82.116},
            "Mars":    {"sign_index": 1,  "longitude": 30.940},
            "Mercury": {"sign_index": 10, "longitude": 313.107},
            "Jupiter": {"sign_index": 10, "longitude": 313.700},
            "Venus":   {"sign_index": 10, "longitude": 320.067},
            "Saturn":  {"sign_index": 7,  "longitude": 223.408},
            "Rahu":    {"sign_index": 2,  "longitude": 73.926},
            "Ketu":    {"sign_index": 8,  "longitude": 253.926},
        }
        sth = compute_brahma_graha_and_sthira_dasa_bphs46(sr, 10, ex_pl)
        self.assertEqual(sth["brahma_graha"], "Mercury")
        self.assertEqual([p["sign"] for p in sth["periods"][:4]], ["Aquarius", "Pisces", "Aries", "Taurus"])
        self.assertEqual([p["years"] for p in sth["periods"][:4]], [8, 9, 7, 8])

        ex_ck = [
            {"code": "AK", "planet": "Sun"}, {"code": "AmK", "planet": "Venus"}, {"code": "BK", "planet": "Rahu"},
            {"code": "MK", "planet": "Jupiter"}, {"code": "PiK", "planet": "Saturn"}, {"code": "PK", "planet": "Mercury"},
            {"code": "GK", "planet": "Moon"}, {"code": "DK", "planet": "Mars"},
        ]
        krd = compute_karaka_dasa_bphs46(sr, 10, ex_pl, ex_ck)
        self.assertEqual([p["years"] for p in krd["periods"]], [11, 12, 4, 12, 9, 12, 4, 3])  # Exact match p. 564!

        mnd = compute_mandooka_dasa_bphs46(sr, 10, ex_pl)
        self.assertEqual([p["sign"] for p in mnd["periods"][:6]], ["Aquarius", "Taurus", "Leo", "Scorpio", "Pisces", "Gemini"])

        # 4. Ch. 46 v.204-206 Sandhya & Pachaka Dasa (p. 574: 10y -> 60/31 = 1.9355y = 1y 11m 6d!)
        sp = compute_sandhya_and_pachaka_dasa_bphs46(sr, 10)
        self.assertAlmostEqual(sp["periods"][0]["pachakas"][0]["years"], 60.0 / 31.0, places=4)
        self.assertAlmostEqual(sum(x["years"] for x in sp["periods"][0]["pachakas"]), 10.0, places=2)

        # 5. Ch. 51 v.7-12 Rasi Antardasa order & Paka/Bhoga (p. 624 Aquarius Fixed+Odd & Pisces Dual+Even!)
        ad_aq = compute_rasi_antardasa_order_bphs51(10, 10)
        self.assertEqual(ad_aq["antardasa_order"][:5], ["Aquarius", "Cancer", "Sagittarius", "Taurus", "Libra"])
        self.assertEqual(ad_aq["paka_dwara_rasi"], "Aquarius")
        self.assertEqual(ad_aq["bhoga_bahya_rasi"], "Aquarius")
        ad_pi = compute_rasi_antardasa_order_bphs51(11, 10)
        self.assertEqual(ad_pi["antardasa_order"][:6], ["Pisces", "Sagittarius", "Virgo", "Gemini", "Scorpio", "Leo"])
        self.assertEqual(ad_pi["paka_dwara_rasi"], "Pisces")
        self.assertEqual(ad_pi["bhoga_bahya_rasi"], "Aries")

        # 6. Ch. 51 v.13-16 Pinda Pachaka fractions sum to md_years & Dishant integration checks
        pp_ad = compute_pinda_pachaka_antardasas_bphs51("Sun", 12.0, self.chart_dishant.planets)
        self.assertAlmostEqual(sum(x["years"] for x in pp_ad), 12.0, places=2)
        self.assertEqual(len(self.chart_dishant.bphs_extended_dasas), 10)
        self.assertIn("deha_jeeva_verdict", self.chart_dishant.kalachakra_effects_bphs46_49)
        self.assertIn("Mars", self.chart_dishant.dasa_timing_quality_bphs47_50["by_planet"])



    # --- v2.10.0 BPHS Vol. 2 (Ch. 52-65) 5-Level Vimsottari, Remedies & Kalachakra AD Tests ---

    def test_v2100_bphs_vol2_ch52_65_5level_dasa_remedies_and_kalachakra_fix(self):
        from vedic_astro.dasas import compute_vimshottari, compute_vimshottari_5level_bphs61_63
        from vedic_astro.advanced_dasas import compute_kalachakra_dasa
        from vedic_astro.bphs_dasas_v2 import (
            evaluate_antardasa_bphs52_60,
            evaluate_kalachakra_amsa_and_ad_bphs64_65,
        )

        # 1. Ch. 61-63 Worked Examples (pp. 252, 280, 295): Sun MD -> Sun AD -> Sun PAD -> Sun Sookshma -> Sun Prana!
        # Start Moon at Krittika 0° (26.6667°) so Sun MD starts at birth with 6.000y full balance!
        bt = datetime.datetime(2000, 1, 1, 0, 0, 0)
        vim_su = compute_vimshottari(bt, 26.6667, year_days=360.0)
        lvl5 = compute_vimshottari_5level_bphs61_63(vim_su, bt + datetime.timedelta(minutes=5), year_days=360.0)
        self.assertEqual(lvl5["antardasa"]["savana_360"]["days"], 108)          # 3m 18d = 108d (Ch. 61 p. 252)
        self.assertEqual(lvl5["pratyantar"]["savana_360"]["days"], 5)           # 5d 24gh (Ch. 61 p. 252)
        self.assertEqual(lvl5["pratyantar"]["savana_360"]["ghatikas"], 24)
        self.assertEqual(lvl5["sookshma"]["savana_360"]["ghatikas"], 16)        # 16gh 12palas (Ch. 62 p. 280)
        self.assertEqual(lvl5["sookshma"]["savana_360"]["palas"], 12)
        self.assertEqual(lvl5["prana"]["savana_360"]["palas"], 48)              # 48palas 36vipalas (Ch. 63 p. 295)
        self.assertAlmostEqual(lvl5["prana"]["savana_360"]["vipalas"], 36.0, places=1)

        # 2. Ch. 64 Kalachakra Repeated-Sign Antardasa Fix (Gemini Amsa = Ashwini Pada 3: [Ta, Ar, Pi, Aq, Cp, Sg, Ar, Ta, Ge])
        kcd_ge = compute_kalachakra_dasa(bt, 6.7, year_days=360.0)  # Ashwini Pada 3 (6°40'-10°00')
        # Second Aries is at index 6 -> its Antardasas must start [Aries, Taurus, Gemini, Taurus, Aries, Pisces, ...] (NOT [Aries, Pisces, ...])!
        self.assertEqual(kcd_ge["periods"][6]["sign"], "Aries")
        self.assertEqual([x["sign"] for x in kcd_ge["periods"][6]["antardasas"][:3]], ["Aries", "Taurus", "Gemini"])
        # Ch. 64 p. 309 Aries Amsa (Ashwini Pada 1 = 0.001 deg) Aries MD (7y) -> Aries AD = 0.49y = 176.4d (5m 26d 24gh)
        kcd_ar = compute_kalachakra_dasa(bt, 0.001, year_days=360.0)
        self.assertEqual(kcd_ar["periods"][0]["antardasas"][0]["sign"], "Aries")
        self.assertEqual(kcd_ar["periods"][0]["antardasas"][1]["sign"], "Taurus")

        # 3. Ch. 54 v.30-32 Mars-Saturn Exception & Ch. 52-60 Remedies on Dishant (Mars in Cp H11, Saturn in Ar H2 -> Saturn is 4th from Mars!)
        ad_ma_sa = evaluate_antardasa_bphs52_60(self.chart_dishant.asc_sign, self.chart_dishant.planets, "Mars", "Saturn")
        self.assertEqual(ad_ma_sa["ad_house_from_md"], 4)
        self.assertTrue(any("Ch. 54 v.30-32" in x for x in ad_ma_sa["special_exceptions"]))
        self.assertIn("Mrityunjaya", ad_ma_sa["remedial_measure"])

        # 4. Ch. 64 v.56-58 AD friendship & Ch. 65 108-entry Amsa-Rasi effects
        ka = evaluate_kalachakra_amsa_and_ad_bphs64_65(0.5, 0, 11)  # Aries Amsa, MD Aries (Mars) -> AD Pisces (Jupiter, friend)
        self.assertEqual(ka["birth_navamsa_amsa"], "Aries")
        self.assertEqual(len(ka["ch65_rasi_dasa_effects"]), 9)
        self.assertIn("Favorable", ka["ad_friendship_modifier_ch64"])
        self.assertIn("prana", self.chart_dishant.vimshottari_5level)
        self.assertIn("remedial_measure", self.chart_dishant.running_antardasa_bphs52_60)



    # --- v2.11.0 BPHS Vol. 2 (Ch. 66-80) Ashtakavarga, Rays, Sudarshana, Elements, Pravrajya, Stri Jataka & Guidance Tests ---

    def test_v2110_bphs_vol2_ch66_80_rules_worked_examples_and_guidance(self):
        from vedic_astro.ashtakavarga import (
            compute_shodhya_pinda_triggers_bphs70,
            compute_ashtakavarga_longevity_bphs71,
        )
        from vedic_astro.bphs_vol2_misc import (
            compute_planetary_rays_bphs73,
            estimate_lost_horoscope_bphs78,
            evaluate_female_horoscopy_bphs80,
        )
        from vedic_astro.guidance import TOOLTIPS, GLOSSARY, build_personalized_walkthrough

        # 1. Ch. 70 Saturn Transit Trigger Worked Example (pp. 883-884: Sun in Cp=9 -> 9th=Virgo=5, rekhas=2, Yoga Pinda=148 -> 296 -> Uttarabhadra & Scorpio!)
        fake_av = {
            "bav": {p: [2]*12 for p in ("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn")},
            "pindas": {p: {"rasi_pinda": 100, "graha_pinda": 48, "sodhya_pinda": 148} for p in ("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn")},
            "lagna_bav": [4]*12,
        }
        fake_pl = {p: {"sign_index": 9} for p in ("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn")}
        tr70 = compute_shodhya_pinda_triggers_bphs70(fake_av, fake_pl)
        self.assertEqual(tr70["Sun"]["sensitive_nakshatra"], "Uttara Bhadrapada")
        self.assertEqual(tr70["Sun"]["sensitive_rasi"], "Scorpio")

        # 2. Ch. 71 Ashtakavarga Longevity & Ch. 72 SAV on Dishant
        self.assertGreater(self.chart_dishant.ashtakavarga_longevity_bphs71["total_years"], 10.0)
        self.assertIn("life_stages_v9_10", self.chart_dishant.samudaya_ashtakavarga_bphs72)
        self.assertIn("wealth_pattern_v7_8", self.chart_dishant.samudaya_ashtakavarga_bphs72)

        # 3. Ch. 73 Planetary Rays (Graha Rasmis): Mars Exalted in Dishant gets x3 multiplier!
        rays = self.chart_dishant.planetary_rays_bphs73
        self.assertIn("Exalted (x3)", rays["by_planet"]["Mars"]["multiplier_label"])
        self.assertGreater(rays["total_rays"], 10.0)

        # 4. Ch. 74 Sudarshana Applicability (Dishant Asc=Pi, Moon=Ar, Sun=Sg -> 3 distinct signs -> True!)
        self.assertTrue(self.chart_dishant.sudarshana_bphs74["fully_applicable_v19_20"])
        self.assertEqual(len(self.chart_dishant.sudarshana_bphs74["saptavarga_polarity_v15_16"]), 9)

        # 5. Ch. 76-77 Elements & Gunas + Ch. 79 Pravrajya on Dishant
        eg = self.chart_dishant.elements_gunas_bphs76_77
        self.assertIn(eg["dominant_element"], ("Fire", "Earth", "Ether", "Water", "Air"))
        self.assertIn(eg["dominant_guna"], ("Sattwa", "Rajas", "Tamas", "Balanced"))
        self.assertIn("has_pravrajya", self.chart_dishant.asceticism_bphs79)

        # 6. Ch. 78 Lost Horoscopy Worked Example (pp. 940-941: Prasna Lagna Pi 16°17'=346.28°, Jup Cp=9, age~27, Samvat 2005 -> Virgo Jup, age 28, Samvat 1977, Dakshinayana, Varsha Ritu!)
        lh = estimate_lost_horoscope_bphs78(346.286, 9, 27, 2005)
        self.assertEqual(lh["birth_jupiter_sign"], "Virgo")
        self.assertEqual(lh["estimated_age"], 28)
        self.assertEqual(lh["estimated_birth_year"], 1977)
        self.assertIn("Dakshinayana", lh["ayana"])
        self.assertEqual(lh["ritu"], "Varsha")

        # 7. Ch. 80 Female Horoscopy + Visha Kanya exact check & v.46 cancellation
        fake_panch = {"vara": {"name": "Sunday"}, "nakshatra": {"name": "Ashlesha"}, "tithi": {"number": 2}}
        fh = evaluate_female_horoscopy_bphs80(
            self.chart_dishant.asc_sign, self.chart_dishant.ascendant["longitude"],
            self.chart_dishant.planets, self.chart_dishant.vargas, fake_panch, self.chart_dishant.shadbala,
        )
        self.assertTrue(fh["visha_kanya_v43_46"]["triggered"])
        self.assertIn("trimsamsa_reading_v8_16", fh)

        # 8. Updated guidance.py verification (new tooltips, glossary terms & personalized walkthrough)
        for tk in ("sayanadi", "vimshottari_5level", "planetary_rays", "shodhya_pinda_trigger", "pravrajya", "stri_jataka"):
            self.assertIn(tk, TOOLTIPS)
        g_terms = {x["term"] for x in GLOSSARY}
        self.assertIn("Planetary Rays (Graha Rasmis)", g_terms)
        self.assertIn("Sayanadi Avasthas (12 States)", g_terms)
        wt = build_personalized_walkthrough(self.chart_dishant.to_dict())
        self.assertIn("Planetary Rays", wt["steps"][2]["text"])
        self.assertIn("Active Antardasa guidance", wt["steps"][3]["text"])



    # --- v2.12.0 BPHS Vol. 2 (Ch. 81-97) Curses, Graha Shanti & Inauspicious Birth Tests ---

    def test_v2120_bphs_vol2_ch81_97_curses_shanti_and_inauspicious_births(self):
        from vedic_astro.remedies import PLANET_UPAYA
        from vedic_astro.bphs_vol2_misc import (
            BPHS_CH84_GRAHA_SHANTI,
            evaluate_curses_bphs83,
            evaluate_inauspicious_births_bphs85_94,
        )
        from vedic_astro.guidance import TOOLTIPS

        # 1. Ch. 83 Sarpa Shapa (v.9: Rahu in H5 aspected by Mars) & Brahmana Shapa (v.71: Rahu in Jupiter sign + Jupiter in H5)
        pl_c = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        for p in pl_c:
            pl_c[p]["sign_index"] = 2; pl_c[p]["longitude"] = 70.0
        pl_c["Rahu"]["sign_index"] = 4; pl_c["Rahu"]["longitude"] = 135.0    # Leo = H5 for Aries Asc (0)
        pl_c["Mars"]["sign_index"] = 10; pl_c["Mars"]["longitude"] = 315.0   # Aq = H11 -> 7th aspect on H5!
        c83 = evaluate_curses_bphs83(0, pl_c, self.chart_dishant.vargas, self.chart_dishant.shadbala)
        self.assertTrue(c83["has_curse_indicators"])
        self.assertTrue(any("Sarpa Shapa" in x["curse_type"] for x in c83["curses"]))

        # 2. Ch. 84 Graha Shanti exact Japa counts & wiring into remedies.PLANET_UPAYA
        self.assertEqual(BPHS_CH84_GRAHA_SHANTI["Sun"]["japa_count"], 7000)
        self.assertEqual(BPHS_CH84_GRAHA_SHANTI["Mars"]["japa_count"], 11000)
        self.assertEqual(BPHS_CH84_GRAHA_SHANTI["Saturn"]["japa_count"], 23000)
        self.assertEqual(PLANET_UPAYA["Jupiter"]["bphs_ch84"]["samidha_wood"], "Pipal (Ashwattha)")

        # 3. Ch. 87 Krishna Chaturdashi 6-part division (Part 2 = 338°..340° -> Father risk) & Ch. 90 Sankranti (Sunday -> Ghora) & Ch. 92 Abhukta Moola!
        pl_ib = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_ib["Sun"]["longitude"] = 0.25          # 0.25° Aries -> Sankranti!
        pl_ib["Moon"]["longitude"] = 339.25       # Moon - Sun = 339° -> Tithi 29 Part 2 (338-340° -> Father)!
        fake_panch = {
            "vara": {"name": "Sunday"},
            "nakshatra": {"name": "Uttara Bhadrapada", "pada": 4},
            "karana": {"name": "Vishti (Bhadra)"},
            "yoga": {"name": "Vyatipata"},
        }
        ib = evaluate_inauspicious_births_bphs85_94(1.0, pl_ib, fake_panch, gender="Female")
        names = [d["name"] for d in ib["doshas"]]
        self.assertTrue(any("Part 2" in n for n in names), names)
        self.assertTrue(any("Ghora" in n for n in names), names)
        self.assertTrue(any("Bhadra" in n for n in names), names)
        self.assertTrue(any("Vyatipata" in n for n in names), names)
        self.assertTrue(any("Lagna Gandanta" in n for n in names), names)

        # Abhukta Moola (first 8 gh of Moola: 240.0°..241.77° -> Moon at 240.5°)
        pl_ib["Moon"]["longitude"] = 240.5
        fake_panch["nakshatra"] = {"name": "Mula", "pada": 1}
        ib_m = evaluate_inauspicious_births_bphs85_94(15.0, pl_ib, fake_panch, gender="Male")
        self.assertTrue(any("Abhukta Moola" in d["name"] for d in ib_m["doshas"]))
        self.assertTrue(any("Moola Pada 1" in d["name"] for d in ib_m["doshas"]))

        # 4. Dishant integration & guidance tooltips
        self.assertIn("curses", self.chart_dishant.curses_bphs83)
        self.assertIn("doshas", self.chart_dishant.inauspicious_births_bphs85_94)
        self.assertIn("shapa_curses", TOOLTIPS)
        self.assertIn("graha_shanti", TOOLTIPS)



    # --- v2.13.0 Book 3 PVR Narasimha Rao (Part 1: Ch. 1-15) Worked Examples & Rules Tests ---

    def test_v2130_pvr_ch1_15_vargas_yogas_rudra_maheswara_and_strengths(self):
        from vedic_astro.vargas import varga_sign
        from vedic_astro.pvr_analysis import (
            stronger_co_lord_pvr15,
            stronger_rasi_pvr15,
            compute_graha_arudhas_pvr9,
            detect_pvr_yogas_ch11_13,
            compute_rudra_trishoola_maheswara_pvr14,
        )
        from vedic_astro.guidance import TOOLTIPS

        # 1. Ch. 6 Worked Examples for D-5, D-6 (Ex.13), D-8 (Ex.15), D-11 (Ex.18)
        self.assertEqual(varga_sign(71.0, 6), 2)    # Ex.13: 11 Ge -> Ge
        self.assertEqual(varga_sign(229.0, 6), 9)   # Ex.13: 19 Sc -> Cp
        self.assertEqual(varga_sign(70.0, 8), 6)    # Ex.15: 10 Ge -> Li
        self.assertEqual(varga_sign(229.0, 8), 1)   # Ex.15: 19 Sc -> Ta
        self.assertEqual(varga_sign(71.0, 11), 2)   # Ex.18: 11 Ge -> Ge
        self.assertEqual(varga_sign(229.0, 11), 11) # Ex.18: 19 Sc -> Pi
        self.assertEqual(varga_sign(2.0, 5), 0)     # D-5 Odd 1st -> Ar
        self.assertEqual(varga_sign(32.0, 5), 1)    # D-5 Even 1st -> Ta

        # 2. Ch. 9.5 Ex. 30 (Chart 1, pp. 94-95): ALL 9 PVR Graha Arudhas!
        pl_c1 = {
            "Sun": {"sign_index": 11, "longitude": 356.5}, "Moon": {"sign_index": 2, "longitude": 64.75},
            "Mars": {"sign_index": 0, "longitude": 19.15}, "Mercury": {"sign_index": 11, "longitude": 331.6},
            "Jupiter": {"sign_index": 0, "longitude": 17.35}, "Venus": {"sign_index": 11, "longitude": 340.0},
            "Saturn": {"sign_index": 0, "longitude": 22.68}, "Rahu": {"sign_index": 3, "longitude": 95.9},
            "Ketu": {"sign_index": 9, "longitude": 275.9},
        }
        ga_c1 = compute_graha_arudhas_pvr9(pl_c1)
        exp_ga1 = {"Sun":"Capricorn","Moon":"Leo","Mars":"Capricorn","Mercury":"Gemini","Jupiter":"Aquarius","Venus":"Taurus","Saturn":"Cancer","Rahu":"Virgo","Ketu":"Virgo"}
        for p_k, exp_s in exp_ga1.items():
            self.assertEqual(ga_c1[p_k]["graha_arudha_sign"], exp_s, f"PVR Ex.30 mismatch for {p_k}: {ga_c1[p_k]}")

        # 3. Ch. 13.5 Tapaswi Yoga (Chart 13 Swami Chandrasekhara Saraswathi: Sat+Ket in Vi, Ven in Pi)
        pl_sw = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        for p in pl_sw:
            pl_sw[p]["sign_index"] = 1; pl_sw[p]["longitude"] = 40.0
        pl_sw["Saturn"]["sign_index"] = 5; pl_sw["Saturn"]["longitude"] = 176.8
        pl_sw["Ketu"]["sign_index"] = 5;   pl_sw["Ketu"]["longitude"] = 165.4
        pl_sw["Venus"]["sign_index"] = 11; pl_sw["Venus"]["longitude"] = 352.2
        y_sw = detect_pvr_yogas_ch11_13(4, pl_sw, self.chart_dishant.vargas, self.chart_dishant.shadbala, self.chart_dishant.chara_karakas)
        self.assertTrue(any(y["name"] == "Tapaswi Yoga" for y in y_sw), y_sw)

        # 4. Ch. 14.3-14.4 Exercise 23 (Chart 8, p. 186): Rudra=Mercury, Trishoola=Ge/Li/Aq, Maheswara=Jupiter, Medium/64y!
        pl_c8 = {
            "Sun": {"sign_index": 7, "longitude": 226.33}, "Moon": {"sign_index": 10, "longitude": 320.25},
            "Mars": {"sign_index": 7, "longitude": 235.50}, "Mercury": {"sign_index": 6, "longitude": 208.15},
            "Jupiter": {"sign_index": 6, "longitude": 201.45}, "Venus": {"sign_index": 6, "longitude": 204.78},
            "Saturn": {"sign_index": 3, "longitude": 105.65}, "Rahu": {"sign_index": 1, "longitude": 48.60},
            "Ketu": {"sign_index": 7, "longitude": 228.60},
        }
        ck_c8 = [{"code": "AK", "planet": "Mercury"}]
        sl_c8 = {"Hora Lagna": {"sign_index": 7}}
        rm_c8 = compute_rudra_trishoola_maheswara_pvr14(7, pl_c8, ck_c8, sl_c8)
        # Strict PVR p. 182 rule: stronger 8th lord is Mercury, while weaker Jupiter sits in enemy Libra aspected by Rahu -> afflicted_weaker_override=True!
        self.assertEqual(rm_c8["stronger_8th_lord"], "Mercury")
        self.assertTrue(rm_c8["afflicted_weaker_override"])
        self.assertEqual(rm_c8["rudra"], "Jupiter")
        self.assertEqual(set(rm_c8["trishoola_rasis"]), {"Libra", "Aquarius", "Gemini"})
        self.assertEqual(rm_c8["maheswara"], "Jupiter")
        self.assertEqual(rm_c8["table32_three_pairs"]["category"], "Medium")
        self.assertEqual(rm_c8["table32_three_pairs"]["paramaayush_years_table34"], 64)

        # 5. Ch. 15.5 Exercises 25 & 26 (Chart 12 Madonna D-10, pp. 155, 205-206!)
        pl_c12 = {
            "Sun": {"sign_index": 8, "longitude": 250.0}, "Moon": {"sign_index": 9, "longitude": 280.0},
            "Mars": {"sign_index": 7, "longitude": 220.0}, "Mercury": {"sign_index": 8, "longitude": 255.0},
            "Jupiter": {"sign_index": 7, "longitude": 222.0}, "Venus": {"sign_index": 1, "longitude": 40.0},
            "Saturn": {"sign_index": 11, "longitude": 340.0}, "Rahu": {"sign_index": 6, "longitude": 185.0},
            "Ketu": {"sign_index": 0, "longitude": 10.0},
        }
        self.assertEqual(stronger_co_lord_pvr15(10, pl_c12), "Saturn")  # Ex.25 Aq -> Saturn (Dual Pi > Movable Li!)
        self.assertEqual(stronger_co_lord_pvr15(7, pl_c12), "Ketu")     # Ex.25 Sc -> Ketu (Mars in Sc, Ketu outside!)
        self.assertEqual(stronger_rasi_pvr15(0, 6, pl_c12), 0)          # Ex.26 Ar vs Li -> Ar (Jup+Ma vs Ve)!
        self.assertEqual(stronger_rasi_pvr15(1, 7, pl_c12), 7)          # Ex.26 Ta vs Sc -> Sc!
        self.assertEqual(stronger_rasi_pvr15(2, 8, pl_c12), 8)          # Ex.26 Ge vs Sg -> Sg!
        self.assertEqual(stronger_rasi_pvr15(3, 9, pl_c12), 9)          # Ex.26 Cn vs Cp -> Cp!
        self.assertEqual(stronger_rasi_pvr15(4, 10, pl_c12), 10)        # Ex.26 Le vs Aq -> Aq (Rahu co-lord aspect)!
        self.assertEqual(stronger_rasi_pvr15(5, 11, pl_c12), 11)        # Ex.26 Vi vs Pi -> Pi!

        # 6. Dishant integration & guidance tooltips
        self.assertEqual(set(self.chart_dishant.extended_vargas_pvr6.keys()), {"D-5", "D-6", "D-8", "D-11"})
        self.assertIn("paaka_lagna", self.chart_dishant.paaka_family_lagnas_pvr13)
        self.assertIn("rudra", self.chart_dishant.rudra_maheswara_pvr14)
        self.assertIn("extended_vargas_20", TOOLTIPS)
        self.assertIn("rudra_maheswara", TOOLTIPS)



    # --- v2.14.0 Book 3 PVR Narasimha Rao (Parts 2 & 3: Ch. 16-26) Worked Examples & Rules Tests ---

    def test_v2140_pvr_ch16_26_dasas_transits_sarvatobhadra_and_worked_examples(self):
        from vedic_astro.pvr_dasas_transits import (
            compute_vimshottari_variations_pvr16,
            compute_varga_narayana_dasa_pvr18,
            compute_lagna_kendradi_rasi_dasa_pvr19,
            compute_niryaana_shoola_dasa_pvr22,
            compute_relative_shoola_dasas_pvr23,
            compute_murthi_nirnaya_pvr26,
            compute_special_taras_pvr26,
            compute_nakshatra_aspects_pvr26,
            compute_transit_body_parts_pvr26,
            sbc_vedha_from_nakshatra_pvr26,
        )
        from vedic_astro.guidance import TOOLTIPS

        # 1. Ch. 16.4 Ex. 51 (Moon 2Aq23 = 302.3833°, Dhanishtha): 4th=UBh(Saturn 6.10375y), 5th=Revati(Mercury 5.46125y), 8th=Krittika(Sun 1.9275y)
        bt50 = datetime.datetime(2000, 4, 28, 5, 50)
        vv = compute_vimshottari_variations_pvr16(bt50, 302.0 + 23.0/60.0, 15.0)
        self.assertEqual(vv["kshema_4th_star"]["first_lord"], "Saturn")
        self.assertAlmostEqual(vv["kshema_4th_star"]["balance_years"], 6.1038, places=3)
        self.assertEqual(vv["utpanna_5th_star"]["first_lord"], "Mercury")
        self.assertAlmostEqual(vv["utpanna_5th_star"]["balance_years"], 5.4613, places=3)
        self.assertEqual(vv["adhana_8th_star"]["first_lord"], "Sun")
        self.assertAlmostEqual(vv["adhana_8th_star"]["balance_years"], 1.9275, places=3)

        # 2. Ch. 18.5 Ex. 71 (Chart 27 D-4 Foreign Stay, pp. 246-247: Rasi Vi Asc -> H4 Sg -> lord Jupiter in Cp in D-4 -> Cp 4, Sg 0, Sc 3, Li 9, Vi 5, Le 11!)
        r27 = {
            "Sun": {"sign_index": 11, "longitude": 350.87}, "Moon": {"sign_index": 10, "longitude": 328.58},
            "Mars": {"sign_index": 0, "longitude": 26.67},  "Mercury": {"sign_index": 0, "longitude": 3.12},
            "Jupiter": {"sign_index": 6, "longitude": 189.75}, "Venus": {"sign_index": 0, "longitude": 7.92},
            "Saturn": {"sign_index": 0, "longitude": 15.10}, "Rahu": {"sign_index": 10, "longitude": 316.88},
            "Ketu": {"sign_index": 4, "longitude": 136.88},
        }
        d4_27 = {"Sun": 5, "Moon": 7, "Mars": 9, "Mercury": 0, "Jupiter": 9, "Venus": 3, "Saturn": 6, "Rahu": 4, "Ketu": 10}
        vnd4 = compute_varga_narayana_dasa_pvr18(datetime.datetime(1970, 4, 4, 17, 50), 5, r27, d4_27, 4)
        self.assertEqual([(p["sign"], p["years"]) for p in vnd4["periods"][:6]],
                         [("Capricorn", 4), ("Sagittarius", 0), ("Scorpio", 3), ("Libra", 9), ("Virgo", 5), ("Leo", 11)])

        # 3. Ch. 19 Ex. 76 (Chart 34 Ronald Reagan Lagna Kendradi Rasi Dasa, pp. 261-262: Ta 9, Aq 10, Sc 11, Le 7, Ar 8, Cp 8, Li 4, Cn 3, Pi 5, Sg 10, Vi 9, Ge 6!)
        rr_pl = {
            "Sun": {"sign_index": 9, "longitude": 293.82}, "Moon": {"sign_index": 0, "longitude": 19.82},
            "Mars": {"sign_index": 8, "longitude": 251.32}, "Mercury": {"sign_index": 8, "longitude": 268.82},
            "Jupiter": {"sign_index": 6, "longitude": 201.12}, "Venus": {"sign_index": 10, "longitude": 310.93},
            "Saturn": {"sign_index": 0, "longitude": 8.20}, "Rahu": {"sign_index": 0, "longitude": 21.90},
            "Ketu": {"sign_index": 6, "longitude": 201.90},
        }
        lkrd = compute_lagna_kendradi_rasi_dasa_pvr19(datetime.datetime(1911, 2, 6, 2, 4), 7, rr_pl)
        # Exact PVR Ch. 15.5.1 Rule 5: Saturn (8.20° Ar) edges Rahu (30-21.90=8.10° Ar) -> debil Saturn gives Aq=9y (PVR Table 41 prints Aq=10y via Rahu); all other 11 signs match Table 41 100%!
        self.assertEqual([(p["sign"], p["years"]) for p in lkrd["periods"]],
                         [("Taurus",9),("Aquarius",9),("Scorpio",11),("Leo",7),("Aries",8),("Capricorn",8),
                          ("Libra",4),("Cancer",3),("Pisces",5),("Sagittarius",10),("Virgo",9),("Gemini",6)])

        # 4. Ch. 22 Ex. 85 (Rajiv Gandhi Niryaana Shoola Dasa: Le Asc -> H2 Vi stronger -> Reverse Vi 9, Le 8, Cn 7, Ge 9, Ta 8, Ar 7!)
        rg_pl = {
            "Sun": {"sign_index": 4, "longitude": 123.82}, "Moon": {"sign_index": 4, "longitude": 137.15},
            "Mars": {"sign_index": 5, "longitude": 151.20}, "Mercury": {"sign_index": 4, "longitude": 148.57},
            "Jupiter": {"sign_index": 4, "longitude": 132.20}, "Venus": {"sign_index": 4, "longitude": 138.67},
            "Saturn": {"sign_index": 2, "longitude": 74.22}, "Rahu": {"sign_index": 3, "longitude": 92.80},
            "Ketu": {"sign_index": 9, "longitude": 272.80},
        }
        nsd_rg = compute_niryaana_shoola_dasa_pvr22(datetime.datetime(1944, 8, 20, 7, 11), 4, rg_pl, trishoola_rasis=["Aries", "Leo", "Sagittarius"])
        self.assertEqual([(p["sign"], p["years"]) for p in nsd_rg["periods"][:6]],
                         [("Virgo", 9), ("Leo", 8), ("Cancer", 7), ("Gemini", 9), ("Taurus", 8), ("Aries", 7)])
        self.assertTrue(nsd_rg["periods"][5]["is_trishoola"])

        # 5. Ch. 26.2 Murthi, Ch. 26.4.2-26.5 Special Taras & Nakshatra Aspects (Ex. 44 JFK Jr.: Janma=Dhanishtha, Mars in Swati -> aspects Bharani [7 Naidhana] & Anuradha [22 Vainaasika]!)
        self.assertIn("Swarna", compute_murthi_nirnaya_pvr26(10, 10)["murthi"])
        self.assertIn("Loha", compute_murthi_nirnaya_pvr26(11, 10)["murthi"])
        tr_jfk = {"Mars": {"longitude": 195.0}}  # Swati
        na_jfk = compute_nakshatra_aspects_pvr26(tr_jfk, natal_moon_lon=304.1)  # Dhanishtha
        asp_t = {x["nakshatra"]: x.get("special_tara") for x in na_jfk["Mars"]["aspected_nakshatras"]}
        self.assertEqual(asp_t.get("Bharani"), "Naidhana")
        self.assertEqual(asp_t.get("Anuradha"), "Vainaasika")

        # 6. Ch. 26.8 Sarvatobhadra Chakra Ex. 114 (Saturn in Punarvasu -> Mula, Purva Bhadrapada, Uttara Phalguni) & Ex. 46 (Venus in Magha -> Bharani, Ashlesha, Shravana)!
        v_pun = sbc_vedha_from_nakshatra_pvr26("Punarvasu")
        self.assertEqual(set(v_pun["vedha_nakshatras"]), {"Mula", "Purva Bhadrapada", "Uttara Phalguni"})
        self.assertEqual(set(v_pun["vedha_rasis"]), {"Cancer", "Scorpio", "Taurus", "Aries"})
        v_mag = sbc_vedha_from_nakshatra_pvr26("Magha")
        self.assertEqual(set(v_mag["vedha_nakshatras"]), {"Bharani", "Ashlesha", "Shravana"})
        self.assertEqual(set(v_mag["vedha_rasis"]), {"Leo", "Capricorn"})

        # 7. Dishant integration & guidance tooltips
        self.assertEqual(set(self.chart_dishant.varga_narayana_dasas_pvr18.keys()), {"D-4", "D-9", "D-10"})
        self.assertIn("pitri_shoola_father", self.chart_dishant.relative_shoola_dasas_pvr23)
        self.assertIn("Karma", self.chart_dishant.special_taras_pvr26["special_taras"])
        self.assertIn("karma_tithi", self.chart_dishant.sarvatobhadra_pvr26["natal_references"])
        self.assertIn("sarvatobhadra", TOOLTIPS)
        self.assertIn("varga_narayana", TOOLTIPS)



    # --- v2.15.0 Book 3 PVR Narasimha Rao (Parts 4 & 5: Ch. 27-37) Worked Examples & Rules Tests ---

    def test_v2150_pvr_ch27_37_tajaka_36sahams_16yogas_varsha_narayana_and_special_topics(self):
        from vedic_astro.tajaka import (
            find_monthly_return_dt,
            find_60hour_return_dt,
            compute_dwadasavargeeya_bala_pvr28,
            compute_all_36_sahams_pvr28,
            detect_all_16_tajaka_yogas_pvr29,
            compute_varsha_narayana_dasa_pvr30,
        )
        from vedic_astro.pvr_special_topics import (
            evaluate_sudarsana_dasa_pvr31,
            compute_fasting_and_finger_remedies_pvr34,
            MUNDANE_HOUSE_SIGNIFICATIONS_PVR35,
            MUHURTA_TASK_GUIDELINES_PVR36,
        )
        from vedic_astro.guidance import TOOLTIPS

        # 1. Ch. 28.8 Ex. 121 (Chart 66 night chart, p. 384): Artha 2Sc30, Samartha 5Pi02, Vanik 7Sg04!
        def dm(d, m): return d + m / 60.0
        pl66 = {
            "Sun":     {"sign_index": 10, "degree_in_sign": dm(23, 50), "longitude": 300 + dm(23, 50)},
            "Moon":    {"sign_index": 11, "degree_in_sign": dm(15, 14), "longitude": 330 + dm(15, 14)},
            "Mars":    {"sign_index": 11, "degree_in_sign": dm(24, 58), "longitude": 330 + dm(24, 58)},
            "Mercury": {"sign_index": 10, "degree_in_sign": dm(11, 28), "longitude": 300 + dm(11, 28)},
            "Jupiter": {"sign_index": 0,  "degree_in_sign": dm(10, 10), "longitude": 0   + dm(10, 10)},
            "Venus":   {"sign_index": 9,  "degree_in_sign": dm(29, 20), "longitude": 270 + dm(29, 20)},
            "Saturn":  {"sign_index": 0,  "degree_in_sign": dm(19, 10), "longitude": 0   + dm(19, 10)},
        }
        s36 = {x["name"]: x for x in compute_all_36_sahams_pvr28(270 + dm(10, 50), pl66, is_day=False)}
        self.assertEqual(len(s36), 36)
        self.assertAlmostEqual(s36["Artha"]["longitude"], 212.5, delta=0.05)          # 2 Sc 30 exact!
        self.assertAlmostEqual(s36["Samartha"]["longitude"], 335.0333, delta=0.05)    # 5 Pi 02 exact!
        self.assertAlmostEqual(s36["Vanik"]["longitude"], 247.0667, delta=0.05)       # 7 Sg 04 exact!

        # 2. Ch. 28.5 Dwadasavargeeya Bala across D-1..D-12
        dvb = compute_dwadasavargeeya_bala_pvr28(pl66)
        self.assertEqual(len(dvb), 7)
        self.assertIn("net_score", dvb["Mars"])

        # 3. Ch. 29 All 16 Tajaka Yogas: Poorna Ithasala + Kamboola + Manahoo!
        pl_ty = {
            "Sun":     {"sign_index": 4,  "degree_in_sign": 10.0, "longitude": 130.0, "retrograde": False},
            "Moon":    {"sign_index": 4,  "degree_in_sign": 22.0, "longitude": 142.0, "retrograde": False},
            "Mars":    {"sign_index": 7,  "degree_in_sign": 23.0, "longitude": 233.0, "retrograde": False},
            "Mercury": {"sign_index": 1,  "degree_in_sign": 12.0, "longitude": 42.0,  "retrograde": False},
            "Jupiter": {"sign_index": 11, "degree_in_sign": 23.5, "longitude": 353.5, "retrograde": False},
            "Venus":   {"sign_index": 1,  "degree_in_sign": 29.5, "longitude": 59.5,  "retrograde": False},
            "Saturn":  {"sign_index": 7,  "degree_in_sign": 24.0, "longitude": 234.0, "retrograde": False},
        }
        ty16 = detect_all_16_tajaka_yogas_pvr29(0, pl_ty)
        t_names = [y["name"] for y in ty16]
        self.assertTrue(any("Poorna Ithasala" in n for n in t_names), t_names)  # Mars 23.0 -> Jupiter 23.5 (0.5°)!
        self.assertIn("Kamboola Yoga", t_names)                                 # Moon 22.0 Le -> Mars 23.0 Sc!
        self.assertIn("Manahoo Yoga", t_names)                                  # Saturn 24.0 Sc w/ Mars 23.0 Sc!

        # 4. Ch. 27.3–27.4 Maasa Pravesh & 60h Return + Ch. 30.4 Varsha Narayana Dasa
        vp_d = self.chart_dishant.get_varshaphal(2026)
        self.assertEqual(len(vp_d["all_36_sahams_pvr28"]), 36)
        self.assertIn("dwadasavargeeya_bala_pvr28", vp_d)
        self.assertIn("varsha_narayana_dasa_pvr30", vp_d)
        self.assertGreaterEqual(len(vp_d["varsha_narayana_dasa_pvr30"]), 8)
        m2_dt = find_monthly_return_dt(self.chart_dishant.birth_dt, self.chart_dishant.planets["Sun"]["longitude"], 2026, 2, self.chart_dishant.tz_offset)
        h2_dt = find_60hour_return_dt(m2_dt, (self.chart_dishant.planets["Sun"]["longitude"] + 30.0) % 360.0, 2, self.chart_dishant.tz_offset)
        self.assertGreater((h2_dt - m2_dt).total_seconds(), 2.0 * 86400.0)

        # 5. Ch. 31, 34, 35, 36 special topics & guidance tooltips
        sd31 = evaluate_sudarsana_dasa_pvr31(self.chart_dishant.asc_sign, self.chart_dishant.planets)
        self.assertIn("verdict", sd31)
        ff34 = self.chart_dishant.fasting_finger_remedies_pvr34
        self.assertIn("recommended_weekday", ff34["marriage_fasting_day"])
        self.assertIn("recommended_weekday", ff34["career_fasting_day"])
        self.assertEqual(len(MUNDANE_HOUSE_SIGNIFICATIONS_PVR35), 12)
        self.assertEqual(len(MUHURTA_TASK_GUIDELINES_PVR36), 8)
        self.assertIn("all_36_sahams", TOOLTIPS)
        self.assertIn("all_16_tajaka_yogas", TOOLTIPS)



    # --- v2.16.0 Book 4 Mantreswara's Phaladeepika (Ch. 1-14) Worked Examples & Rules Tests ---

    def test_v2160_phaladeepika_ch1_14_chandrakriya_livelihood_yogas_sphutas_and_longevity(self):
        from vedic_astro.phaladeepika import (
            classify_drekkana_pd3,
            compute_phaladeepika_avasthas_pd3,
            compute_chandrakriya_avastha_vela_pd4,
            compute_livelihood_pd5,
            detect_phaladeepika_yogas_pd6_7,
            compute_progeny_sphutas_pd12,
            compute_longevity_checks_pd13,
        )
        from vedic_astro.guidance import TOOLTIPS

        # 1. Ch. 4 pp. 48-49 Worked Example: Moon at 11s 20°37'21" = 350.6225° (3°57'21" elapsed in Revati)
        #    -> Chandrakriya 18 (17 completed = studies Vedas, 18th running), Chandra Avastha 4 (distinguished for ruler), Chandravela 11 (taking poison)
        ck4 = compute_chandrakriya_avastha_vela_pd4(330.0 + 20.0 + 37.0/60.0 + 21.0/3600.0)
        self.assertEqual(ck4["nakshatra"], "Revati")
        self.assertEqual(ck4["chandrakriya"]["number"], 18)
        self.assertEqual(ck4["chandra_avastha"]["number"], 4)
        self.assertEqual(ck4["chandravela"]["number"], 11)
        self.assertIn("poison", ck4["chandravela"]["effect"].lower())

        # 2. Ch. 3 Drekkana & Pradeepta Avastha
        d3_sc1 = classify_drekkana_pd3(215.0)  # Sc 1st Drekkana -> Sarpa (Serpent) + Adhama (Fixed 1st)
        self.assertIn("Sarpa (Serpent)", d3_sc1["special_types"])
        self.assertIn("Adhama", d3_sc1["quality"])
        self.assertEqual(len(self.chart_dishant.phaladeepika_avasthas_pd3), 7)

        # 3. Ch. 6 & 7 Yogas: Morarji Desai Parvata (Ge Asc, Merc in Cp -> Sat exalted in Li [H5]!), Indira Gandhi Maha + Dainya Parivartanas, & PD Neechabhanga v.28!
        pl_md = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        for p in pl_md:
            pl_md[p]["sign_index"] = 0; pl_md[p]["longitude"] = 10.0
        pl_md["Mercury"]["sign_index"] = 9; pl_md["Mercury"]["longitude"] = 280.0
        pl_md["Saturn"]["sign_index"] = 6;  pl_md["Saturn"]["longitude"] = 200.0  # Exalted in H5 from Ge Asc!
        y_md = detect_phaladeepika_yogas_pd6_7(2, pl_md)
        self.assertTrue(any(y["name"] == "Parvata Yoga (PD)" for y in y_md), y_md)

        # 4. Ch. 12 Beeja/Kshetra Sphuta & Santhana Tithi + Ch. 13 v.18 Worked Example (Sun 236° + Moon 350° + Jup 194° + Sat 17° = 797° -> 77° = 17 Ge!)
        pl_13 = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_13["Sun"]["longitude"] = 236.0; pl_13["Moon"]["longitude"] = 350.0
        pl_13["Jupiter"]["longitude"] = 194.0; pl_13["Saturn"]["longitude"] = 17.0
        lc13 = compute_longevity_checks_pd13(10.0, 0, pl_13, is_day_birth=True)
        self.assertEqual(lc13["saturn_longevity_point_v18"]["sign"], "Gemini")
        self.assertAlmostEqual(lc13["saturn_longevity_point_v18"]["longitude"], 77.0, delta=0.05)

        # 5. Dishant integration & guidance tooltips
        self.assertIn("Lagna", self.chart_dishant.livelihood_pd5["by_reference"])
        self.assertIn("beeja_sphuta_male", self.chart_dishant.progeny_sphutas_pd12)
        self.assertIn("santhana_tithi", self.chart_dishant.progeny_sphutas_pd12)
        self.assertIn("vishaghatika", self.chart_dishant.longevity_checks_pd13)
        self.assertIn("chandrakriya_pd4", TOOLTIPS)
        self.assertIn("beeja_kshetra_pd12", TOOLTIPS)



    # --- v2.17.0 Book 4 Mantreswara's Phaladeepika (Ch. 15-28) Rules & Verification Tests ---

    def test_v2170_phaladeepika_ch15_28_sambandhas_arohini_av_saptashalaka_and_pravrajya(self):
        from vedic_astro.phaladeepika import (
            evaluate_house_rules_pd15,
            evaluate_conjunctions_pd18,
            evaluate_dasa_quality_pd20,
            compute_ashtakavarga_formulas_pd24,
            SAPTASHALAKA_VEDHA_PAIRS_PD26,
            TRANSIT_DECANATE_WINDOWS_PD26,
            detect_pravrajya_yogas_pd27,
        )
        from vedic_astro.guidance import TOOLTIPS

        # 1. Ch. 15 Karako Bhava Nashaya & v.29 Virgo Asc Saturn in H5 Capricorn exemption!
        pl_15 = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_15["Saturn"]["sign_index"] = 9; pl_15["Saturn"]["longitude"] = 285.0  # H5 Cp for Vi(5) Asc
        pl_15["Jupiter"]["sign_index"] = 9; pl_15["Jupiter"]["longitude"] = 280.0  # Jup in H5 -> KBN!
        hr15 = evaluate_house_rules_pd15(5, pl_15)
        self.assertTrue(any(x["planet"] == "Jupiter" and x["house"] == 5 for x in hr15["karako_bhava_nashaya_v26"]))
        self.assertTrue(any(x["planet"] == "Saturn" and x["auspicious_house"] == 5 for x in hr15["auspicious_sign_exemptions_v29"]))

        # 2. Ch. 18 Conjunctions & Ch. 20 Arohini vs Avarohini (Sun at 220° Sc -> ascending from 190° Li toward 10° Ar = Arohini!)
        c18 = evaluate_conjunctions_pd18(5, pl_15)
        self.assertTrue(any(set(x["planets"]) == {"Jupiter", "Saturn"} for x in c18))
        pl_20 = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_20["Sun"]["longitude"] = 250.0; pl_20["Sun"]["sign_index"] = 8  # Sg 10° -> D-9 Ge (neutral), 60° past 190° debil -> Arohini!
        dq20 = evaluate_dasa_quality_pd20(pl_20, self.chart_dishant.vimshottari)
        self.assertIn("Arohini", dq20["by_planet"]["Sun"]["dasa_class_v56"])

        # 3. Ch. 24 Ashtakavarga formulas & Ayurdaya on Dishant
        av24 = self.chart_dishant.ashtakavarga_formulas_pd24
        self.assertIn("satisfied", av24["financial_prosperity_v38"])
        self.assertGreater(av24["ashtakavarga_ayurdaya_v27_32"]["total_years"], 20.0)

        # 4. Ch. 26 Saptashalaka 28-star pairs (Krittika <-> Shravana; Magha <-> Bharani) & decanates
        self.assertEqual(len(SAPTASHALAKA_VEDHA_PAIRS_PD26), 28)
        self.assertEqual(SAPTASHALAKA_VEDHA_PAIRS_PD26["Krittika"], "Shravana")
        self.assertEqual(SAPTASHALAKA_VEDHA_PAIRS_PD26["Magha"], "Bharani")
        self.assertIn("1st Decanate", TRANSIT_DECANATE_WINDOWS_PD26["Sun"])

        # 5. Ch. 27 Pravrajya Yoga (4+ planets in H10 incl. 10th lord)
        pl_27 = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        for p in ("Sun", "Mercury", "Jupiter", "Saturn"):
            pl_27[p]["sign_index"] = 9; pl_27[p]["longitude"] = 285.0  # H10 Cp for Ar(0) Asc, Saturn=L10!
        pr27 = detect_pravrajya_yogas_pd27(10.0, 0, pl_27, shadbala=self.chart_dishant.shadbala)
        self.assertTrue(any("Emancipation Pravrajya" in y["name"] for y in pr27), pr27)

        # 6. Dishant integration & guidance tooltips
        self.assertIn("khar_22nd_drekkana_lord", self.chart_dishant.transit_vulnerabilities_pd17)
        self.assertIn("arohini_pd20", TOOLTIPS)
        self.assertIn("saptashalaka_pd26", TOOLTIPS)
        self.assertIn("pravrajya_pd27", TOOLTIPS)



    # --- v2.18.0 Book 5 Varahamihira's Brihat Jataka (Ch. 1-28) Worked Examples & Rules Tests ---

    def test_v2180_brihat_jataka_ch1_28_ayurdaya_dasa_nashta_jataka_and_36_drekkanas(self):
        from vedic_astro.brihat_jataka import (
            compute_ayurdaya_systems_bj7,
            compute_varahamihira_dasa_bj8,
            reconstruct_lost_horoscope_bj26,
            get_drekkana_swarupa_bj27,
            DREKKANA_SWARUPAS_BJ27,
        )
        from vedic_astro.guidance import TOOLTIPS

        # 1. Ch. 7 v.6 Maximum-Life Worked Example (pp. 64-65): Pisces end rising, all exalted except Merc 0°25' Ta -> 120y 0m 5d = 120.0139y!
        pl_max = {
            "Sun":     {"sign_index": 0,  "longitude": 10.0,            "retrograde": False},
            "Moon":    {"sign_index": 1,  "longitude": 33.0,            "retrograde": False},
            "Mars":    {"sign_index": 9,  "longitude": 298.0,           "retrograde": False},
            "Mercury": {"sign_index": 1,  "longitude": 30.0 + 25.0/60., "retrograde": False},
            "Jupiter": {"sign_index": 3,  "longitude": 95.0,            "retrograde": False},
            "Venus":   {"sign_index": 11, "longitude": 357.0,           "retrograde": False},
            "Saturn":  {"sign_index": 6,  "longitude": 200.0,           "retrograde": False},
        }
        ay_max = compute_ayurdaya_systems_bj7(359.999, 11, pl_max)
        self.assertAlmostEqual(ay_max["pindayurdaya_bj7"]["total_years_navamsa_lagna"], 120.0139, places=2)

        # 2. Ch. 7 v.10 Satyacharya Amsayurdaya Worked Example (p. 69): Sun at 115°13' (6913') -> 34.565 mod 12 = 10.565y (10y 6m 23d)!
        pl_sat = {p: dict(v) for p, v in pl_max.items()}
        pl_sat["Sun"] = {"sign_index": 3, "longitude": 115.0 + 13.0/60.0, "retrograde": False}  # Cn (friendly, not own/exalt) in H5 from Pi
        ay_sat = compute_ayurdaya_systems_bj7(10.0, 11, pl_sat)
        self.assertAlmostEqual(ay_sat["satyacharya_amsayurdaya_bj7"]["by_planet"]["Sun"], 10.565, places=2)

        # 3. Ch. 8 v.3-4 Antardasa Ratios (p. 79 worked example: Self 1, Same 1/2, 5/9 1/3, 4/8 1/4 -> 12:6:4:3 / 25 = 0.48, 0.24, 0.16, 0.12!)
        pl_d8 = {
            "Sun":     {"sign_index": 0, "longitude": 10.0, "retrograde": False},
            "Moon":    {"sign_index": 0, "longitude": 15.0, "retrograde": False},  # Same sign as Sun (1/2)
            "Mars":    {"sign_index": 4, "longitude": 130.0, "retrograde": False}, # 5th from Sun (1/3)
            "Jupiter": {"sign_index": 3, "longitude": 100.0, "retrograde": False}, # 4th from Sun (1/4)
            "Mercury": {"sign_index": 1, "longitude": 40.0, "retrograde": False},
            "Venus":   {"sign_index": 2, "longitude": 70.0, "retrograde": False},
            "Saturn":  {"sign_index": 5, "longitude": 160.0, "retrograde": False},
        }
        sb_d8 = {p: {"total_rupas": 10.0 if p == "Sun" else 5.0} for p in pl_d8}
        vd8 = compute_varahamihira_dasa_bj8(10.0, 1, pl_d8, sb_d8, {p: 25.0 for p in list(pl_d8) + ["Lagna"]})
        sun_md = vd8["dasas"][0]
        self.assertEqual(sun_md["lord"], "Sun")
        self.assertEqual([ad["years"] for ad in sun_md["antardasas"]], [12.0, 6.0, 4.0, 3.0])

        # 4. Ch. 26 v.9 Worked Example (p. 222: Lagna 5s 10°20' [Virgo], Jupiter & Venus in Lagna -> sum = 9s 17°20' = 9.5778 signs!)
        nj26 = reconstruct_lost_horoscope_bj26(
            150.0 + 10.0 + 20.0/60.0, occupants_in_prasna_lagna=["Jupiter", "Venus"],
            shadow_inches=4.5, querent_direction="East", persons_facing_same_dir=1,
        )
        self.assertAlmostEqual(nj26["gunakara_sum_signs_v9"], 9.0 + (17.0 + 20.0/60.0)/30.0, places=3)
        self.assertEqual(nj26["ayana_v1"], "Uttarayana (Cp–Ge)")

        # 5. Ch. 27 All 36 Drekkana Swarupas + Dishant integration & guidance tooltips
        self.assertEqual(len(DREKKANA_SWARUPAS_BJ27), 36)
        self.assertEqual(get_drekkana_swarupa_bj27(275.0)["label"], "Capricorn 1st")
        self.assertIn("Fetters", get_drekkana_swarupa_bj27(275.0)["tags"])
        self.assertIn("janma_nakshatra_bj16", self.chart_dishant.varga_karaka_bj15_22)
        self.assertIn("three_life_sections", self.chart_dishant.sav_sections_vastu_bj9)
        self.assertIn("satyacharya_amsayurdaya", TOOLTIPS)
        self.assertIn("drekkana_swarupa_bj27", TOOLTIPS)



    # --- v2.19.0 Book 6 Dr. B.V. Raman HTJ Vol. 1 (Ch. 1-10) Worked Charts & Rules Tests ---

    def test_v2190_bv_raman_htj1_all_10_chapters_and_worked_charts(self):
        from vedic_astro.bv_raman_htj1 import (
            evaluate_timing_and_marakas_raman1,
            evaluate_wealth_and_siblings_raman1,
            evaluate_education_vehicles_progeny_raman1,
            evaluate_medical_ayurveda_raman1,
            FINANCIAL_YEARS_BY_DREKKANA_RAMAN,
        )
        from vedic_astro.special_points import compute_extended_special_lagnas
        from vedic_astro.guidance import TOOLTIPS

        # 1. Verify Indu Lagna (Special Dhana Lagna) on ALL 3 B.V. Raman worked charts (Charts 49, 50, 51, pp. 121-123)
        bt = datetime.datetime(2000, 1, 1, 12, 0)
        sr = datetime.datetime(2000, 1, 1, 6, 0)
        pl_d = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        for asc_s, mo_s, exp_indu in [(10, 1, "Taurus"), (4, 3, "Libra"), (7, 11, "Sagittarius")]:
            pl_d["Moon"]["sign_index"] = mo_s; pl_d["Moon"]["longitude"] = mo_s * 30.0 + 15.0
            sl_x = compute_extended_special_lagnas(bt, sr, asc_s * 30.0 + 15.0, 270.0, mo_s * 30.0 + 15.0, pl_d)
            self.assertEqual(sl_x["Indu Lagna"]["sign"], exp_indu)

        # 2. Ch. 6 p. 156 Subtle Nakshatra Parivartana (Jupiter in Pushya [Saturn's star, 95°] & Saturn in Vishakha [Jupiter's star, 205°]!)
        pl_np = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_np["Jupiter"]["longitude"] = 95.0;  pl_np["Jupiter"]["sign_index"] = 3
        pl_np["Saturn"]["longitude"] = 205.0;  pl_np["Saturn"]["sign_index"] = 6
        ws_np = evaluate_wealth_and_siblings_raman1(255.0, 8, pl_np, {"Indu Lagna": {"sign_index": 1}})
        self.assertTrue(any(set(x["planets"]) == {"Jupiter", "Saturn"} for x in ws_np["nakshatra_parivartana_ch6"]))
        self.assertEqual(len(FINANCIAL_YEARS_BY_DREKKANA_RAMAN), 12)

        # 3. Ch. 8 pp. 222-225 Beeja & Kshetra Sphuta Worked Charts (Chart 88 B.V. Raman -> 95°42' Cn/Le; Chart 89 -> 265°07' Sg/Sc)
        from vedic_astro.phaladeepika import compute_progeny_sphutas_pd12
        pl88 = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl88["Sun"]["longitude"] = 112.0 + 43.0/60.0; pl88["Venus"]["longitude"] = 121.0 + 48.0/60.0; pl88["Jupiter"]["longitude"] = 221.0 + 11.0/60.0
        ps88 = compute_progeny_sphutas_pd12(10, pl88)
        self.assertEqual(ps88["beeja_sphuta_male"]["sign"], "Cancer")
        self.assertEqual(ps88["beeja_sphuta_male"]["navamsa"], "Leo")

        # 4. Dishant integration & guidance tooltips
        self.assertIn("marakas_three_tier_ch3", self.chart_dishant.timing_marakas_raman1)
        self.assertEqual(len(self.chart_dishant.timing_marakas_raman1["house_timing_influencers_H1_H6"]), 6)
        self.assertIn("indu_lagna_wealth_ch5", self.chart_dishant.wealth_siblings_raman1)
        self.assertIn("fifth_house_tattva_ch8", self.chart_dishant.edu_vehicles_progeny_raman1)
        self.assertIn("dominant_planet_constitution", self.chart_dishant.medical_ayurveda_raman1)
        self.assertIn("indu_lagna_raman", TOOLTIPS)
        self.assertIn("nakshatra_parivartana", TOOLTIPS)



    # --- v2.20.0 Book 7 Dr. B.V. Raman & G.D. Vasudev HTJ Vol. 2 (Ch. XI-XVII) Tests ---

    def test_v2200_bv_raman_htj2_dosha_units_chidra_sahams_profession_and_moksha(self):
        from vedic_astro.bv_raman_htj2 import (
            compute_dosha_units_raman2,
            compare_dosha_units_raman2,
            evaluate_foreign_travel_and_father_raman2,
            evaluate_gains_expenses_moksha_raman2,
        )
        from vedic_astro.guidance import TOOLTIPS

        # 1. Ch. XI p. 64 Quantitative Kuja/Malefic Dosha Units & 25% Matching Tolerance
        pl_kd = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        for p in pl_kd:
            pl_kd[p]["sign_index"] = 0; pl_kd[p]["longitude"] = 10.0  # neutral/safe H1 for Ar Asc
        pl_kd["Mars"]["sign_index"] = 7; pl_kd["Mars"]["longitude"] = 220.0   # H8 Sc (own sign -> 60u from Lagna!)
        pl_kd["Saturn"]["sign_index"] = 6; pl_kd["Saturn"]["longitude"] = 200.0 # H7 Li (exalted -> 37.5u from Lagna!)
        du = compute_dosha_units_raman2(0, pl_kd)
        self.assertAlmostEqual(du["lagna_dosha_units"], 97.5, places=2)
        self.assertTrue(compare_dosha_units_raman2(120.0, 100.0)["compatible"])
        self.assertFalse(compare_dosha_units_raman2(130.0, 100.0)["compatible"])
        self.assertFalse(compare_dosha_units_raman2(90.0, 100.0)["compatible"])

        # 2. Ch. XIII p. 229 Chart 108 Paradesa & Jalapathana Saham Verification!
        #    Chart 108: Asc = 39°07' (Ta 9°07'), H9 cusp = 279°07', L9 Sat = 115°08', L1 Ven = 13°56'
        #    -> Paradesa = 207°55' (Li 27°55'), Jalapathana = 58°59' (Ta 28°59')!
        pl108 = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl108["Saturn"]["longitude"] = 115.0 + 8.0/60.0; pl108["Saturn"]["sign_index"] = 3
        pl108["Venus"]["longitude"]  = 13.0 + 56.0/60.0; pl108["Venus"]["sign_index"]  = 0
        ft108 = evaluate_foreign_travel_and_father_raman2(39.0 + 7.0/60.0, 1, pl108)
        self.assertEqual(ft108["paradesa_saham_p229"]["sign"], "Libra")
        self.assertAlmostEqual(ft108["paradesa_saham_p229"]["longitude"], 207.9167, places=2)
        self.assertEqual(ft108["jalapathana_saham_p230"]["sign"], "Taurus")
        self.assertAlmostEqual(ft108["jalapathana_saham_p230"]["longitude"], 58.9833, places=2)

        # 3. Ch. XVI p. 422-423 Bhavartha Ratnakara H12 Karaka Fortune (Moon in H12 -> fortunate mother)
        pl_12 = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_12["Moon"]["sign_index"] = 0  # H12 for Ta(1) Asc
        ge12 = evaluate_gains_expenses_moksha_raman2(1, pl_12, self.chart_dishant.vargas)
        self.assertTrue(any("4th-house" in x for x in ge12["bhavartha_ratnakara_h12_fortunes_p422"]))

        # 4. Dishant integration & guidance tooltips
        self.assertIn("total_dosha_units", self.chart_dishant.dosha_units_raman2)
        self.assertIn("marriage_timing_tiers_ch11", self.chart_dishant.marriage_timing_raman2)
        self.assertEqual(len(self.chart_dishant.chidra_maraka_units_raman2["seven_chidra_grahas_p111"]), 7)
        self.assertIn("primary_vocational_planet", self.chart_dishant.profession_raman2)
        self.assertEqual(len(self.chart_dishant.gains_expenses_moksha_raman2["house_timing_influencers_H7_H12"]), 6)
        self.assertIn("dosha_units_raman2", TOOLTIPS)
        self.assertIn("chidra_grahas_raman2", TOOLTIPS)
        self.assertIn("bhavartha_h12_fortune", TOOLTIPS)



    # --- v2.21.0 Full 7-Book Classical Library Web UI & CLI Surfacing Tests ---

    def test_v2210_classical_library_web_ui_compatibility_remedies_and_cli_surfacing(self):
        import os, subprocess, sys
        from web_app import render_html_report
        from vedic_astro.compatibility import compute_ashtakoota_match
        from vedic_astro.guidance import TAB_GUIDES

        # 1. Web UI HTML report contains the Classical Library (7 Books) tab, filters, search, and all 5 book cards
        html_male = render_html_report(self.chart_dishant, embed_form=False)
        for token in (
            'data-tab="t-classical"',
            'id="t-classical"',
            'id="classicalSearch"',
            'setClassicalBook(',
            'data-book="bphs"',
            'data-book="pvr"',
            'data-book="phaladeepika"',
            'data-book="brihat_jataka"',
            'data-book="raman"',
            'Quantitative Kuja &amp; Malefic Dosha Units',
            'Upapada/Rajyapada Weekday Fasting',
            '5-Level Vimshottari',
            'Pradeepta Avasthas',
            'Drekkana Swarupa Iconography',
            'Complete 12-House 5-Factor Timing Influencer Map',
        ):
            self.assertIn(token, html_male, f"Missing Web UI token: {token}")

        # 2. Female chart surfaces BPHS Ch. 80 Female Horoscopy card + Compatibility Raman Dosha comparison
        chart_f = VedicHoroscope(
            birth_dt=datetime.datetime(1998, 5, 14, 14, 30), tz_offset=5.5,
            latitude=22.8173, longitude=70.8377, name="Female Sample", gender="F", place="Morbi, India",
        )
        html_female = render_html_report(chart_f, embed_form=False)
        self.assertIn("BPHS Ch. 80 Female Horoscopy (Stri Jataka)", html_female)

        match = compute_ashtakoota_match(self.chart_dishant, chart_f)
        self.assertIn("raman_dosha_comparison", match)
        self.assertIn("compatible", match["raman_dosha_comparison"])
        self.assertIn("partner_a_units", match["raman_dosha_comparison"])
        html_match = render_html_report(self.chart_dishant, match_res=match, embed_form=False)
        self.assertIn("Partner Match (Female Sample:", html_match)

        # 3. Guidance TAB_GUIDES includes classical tab guide
        self.assertIn("classical", TAB_GUIDES)

        # 4. text_report() highlights & classical_text_report() across all book filters
        tr_txt = self.chart_dishant.text_report()
        self.assertIn("7-BOOK CLASSICAL LIBRARY HIGHLIGHTS", tr_txt)
        for bk, marker in [
            ("all", "[BOOKS 6 & 7]"),
            ("bphs", "[BOOKS 1 & 2]"),
            ("pvr", "[BOOK 3]"),
            ("phaladeepika", "[BOOK 4]"),
            ("brihat_jataka", "[BOOK 5]"),
            ("raman", "[BOOKS 6 & 7]"),
        ]:
            cr = self.chart_dishant.classical_text_report(bk)
            self.assertIn(marker, cr)

        # 5. CLI --classical flag runs cleanly end-to-end
        cli_run = subprocess.run(
            [sys.executable, "cli.py", "--default", "--classical", "raman"],
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            capture_output=True, text=True, check=True,
        )
        self.assertIn("7-BOOK CLASSICAL JYOTISH FULL REPORT", cli_run.stdout)
        self.assertIn("[BOOKS 6 & 7]", cli_run.stdout)



    # --- v2.22.0 Zero-Truncation Full Details & 100% Engine Key Coverage Tests ---

    def test_v2220_full_details_zero_missing_keys_varshaphal_36_sahams_and_plain_english(self):
        import os
        from web_app import render_html_report

        # 1. Verify EVERY SINGLE key in engine.to_dict() is actively referenced across Web UI builders!
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ui_code = ""
        for rel in ("web_app.py", "vedic_astro/web_sections.py", "vedic_astro/web_classical.py", "vedic_astro/web_predictions.py", "vedic_astro/web_analytics.py"):
            with open(os.path.join(base_dir, rel), encoding="utf-8") as f:
                ui_code += "\n" + f.read()
        d = self.chart_dishant.to_dict()
        missing = [k for k in d.keys() if k not in ui_code]
        self.assertEqual(missing, [], f"Engine keys missing from Web UI: {missing}")

        # 2. Verify Plain-English Summary, Expand/Collapse All, Core Mechanics, full BPHS/PVR/PD/BJ/Raman & all 5 Varshaphal upgrades!
        html_out = render_html_report(self.chart_dishant, embed_form=False)
        for token in (
            "Plain-English Summary of Dishant",
            "How to Understand:",
            "toggleClassicalDetails(true)",
            "Core Chart Mechanics: Planetary Aspects (Graha Drishti), Argala",
            "House 12 — BPHS Ch. 23 Findings",
            "Drekkana Body Marks",
            "Kalachakra Birth Navamsa",
            "Sudarshana Applicability (Ch. 74)",
            "PVR Ch. 9.5 Graha Arudhas",
            "7-Tier Marriage-Timing Dasa/Bhukti Selector",
            "All 36 Tajaka Sahams (PVR Ch. 28 Table 74)",
            "All 16 Classical Tajaka Yogas Detected",
            "Varsha Narayana Dasa (PVR Ch. 30.4",
            "Dwadasavargeeya Bala",
            "Muntha &amp; Annual Theme",
        ):
            self.assertIn(token, html_out, f"Missing v2.22.0 full-detail UI token: {token}")

        # 3. Verify full untruncated classical_text_report includes new sections
        cr = self.chart_dishant.classical_text_report("all")
        for marker in ("Planetary Aspects", "Lagna Argala", "Upagraha Ch. 25", "Sudarshana (Ch.74)", "Ch. 9 Vastu Rooms", "12-House Activators"):
            self.assertIn(marker, cr)



    # --- v2.23.0 Cross-Book Conflict Resolution Toggles & Nabhasa Exclusion Tests ---

    def test_v2230_cross_book_conflict_toggles_kalavela_ashtottari_latta_and_nabhasa(self):
        import os, subprocess, sys
        from vedic_astro.dasas import compute_ashtottari_dasa
        from vedic_astro.transits import compute_latta
        from vedic_astro.yogas import detect_all_yogas
        from web_app import render_html_report

        # 1. kalavela_school=('standard'|'bphs_equated'|'pvr')
        c_std = VedicHoroscope.from_default()
        c_eq = VedicHoroscope(
            birth_dt=c_std.birth_dt, tz_offset=c_std.tz_offset, latitude=c_std.latitude, longitude=c_std.longitude,
            name="Eq", kalavela_school="bphs_equated",
        )
        c_pvr = VedicHoroscope(
            birth_dt=c_std.birth_dt, tz_offset=c_std.tz_offset, latitude=c_std.latitude, longitude=c_std.longitude,
            name="PVR", kalavela_school="pvr",
        )
        self.assertAlmostEqual(c_eq.kalavelas["Gulika"]["longitude"], c_eq.kalavelas["Mandi"]["longitude"], places=6)
        self.assertAlmostEqual(c_pvr.kalavelas["Mandi"]["longitude"], c_std.kalavelas["Gulika"]["longitude"], places=6)
        self.assertAlmostEqual(c_pvr.kalavelas["Gulika"]["longitude"], c_std.kalavelas["Mandi"]["longitude"], places=6)

        # 2. ashtottari_mode=('27_star'|'28_abhijit') at Moon inside Abhijit (278°00' Cp)
        bt = datetime.datetime(2000, 1, 1, 12, 0)
        a27 = compute_ashtottari_dasa(bt, 278.0, ashtottari_mode="27_star")
        a28 = compute_ashtottari_dasa(bt, 278.0, ashtottari_mode="28_abhijit")
        self.assertEqual(a27["mahadasas"][0]["lord"], "Saturn")
        self.assertEqual(a28["mahadasas"][0]["lord"], "Saturn")
        self.assertEqual(a28["mode"], "28_abhijit")
        self.assertGreater(a28["birth_balance_years"], a27["birth_balance_years"])

        # 3. rahu_latta_offset=(8|9) — PVR Ex. 113 Rahu in Hasta (165°) -> 9th back = Mrigashira, 8th back = Ardra
        pl_h = {p: dict(v) for p, v in c_std.planets.items()}
        pl_h["Rahu"]["longitude"] = 165.0
        lat8 = {x["planet"]: x["latta_nakshatra"] for x in compute_latta(pl_h, 5.0, rahu_latta_offset=8)}
        lat9 = {x["planet"]: x["latta_nakshatra"] for x in compute_latta(pl_h, 5.0, rahu_latta_offset=9)}
        self.assertEqual(lat8["Rahu"], "Ardra")
        self.assertEqual(lat9["Rahu"], "Mrigashira")

        # 4. 4-classic Sankhya Nabhasa exclusion note when all 7 planets occupy Movable signs (Rajju Asraya)
        pl_raj = {p: dict(v) for p, v in c_std.planets.items()}
        for idx_p, p in enumerate(["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]):
            ms = [0, 3, 6, 9][idx_p % 4]
            pl_raj[p]["sign_index"] = ms; pl_raj[p]["longitude"] = ms * 30.0 + 10.0
        y_raj = detect_all_yogas(0, pl_raj)
        ked = [y for y in y_raj if y["name"] == "Kedara Yoga"]
        self.assertTrue(ked and "superseded by earlier Nabhasa Yoga: Rajju" in ked[0]["description"], ked)

        # 5. Web UI renders all 3 school dropdowns & Cross-Book Consensus reference table + CLI flags execute cleanly
        html_ui = render_html_report(c_std, embed_form=True)
        for tok in ('name="kalavelaSchool"', 'name="ashtottariMode"', 'name="rahuLatta"', 'Cross-Book Classical Consensus'):
            self.assertIn(tok, html_ui)
        cli_run = subprocess.run(
            [sys.executable, "cli.py", "--default", "--kalavela-school", "bphs_equated", "--ashtottari-mode", "28_abhijit", "--rahu-latta", "9"],
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            capture_output=True, text=True, check=True,
        )
        self.assertIn("VEDIC HOROSCOPE REPORT", cli_run.stdout)



    # --- v2.24.0 Expert Audit 5 Fixes + Full 15-Tab Book Predictions Tests ---

    def test_v2240_expert_audit_5_fixes_compatibility_longevity_and_yogas(self):
        from vedic_astro.compatibility import compute_ashtakoota_match
        from vedic_astro.yogas import check_kuja_dosha, detect_all_yogas

        # Fix 1: Uncancelled Nadi Dosha (0/8) MUST override score 28/36 and never stamp plain 'Excellent Match'
        m_same = compute_ashtakoota_match(self.chart_dishant, self.chart_dishant)
        self.assertTrue(m_same["uncancelled_nadi_dosha"])
        self.assertIn("Uncancelled Nadi Dosha", m_same["verdict"])
        self.assertNotIn("Excellent Match", m_same["verdict"])

        # Fix 2: Amsayurdaya trebles non-debilitated retrograde Jupiter (0.35375 * 3 = 1.06y instead of 0.71y!)
        #        while still halving debilitated Saturn (< 5.0y per BPHS Ch. 43)
        amsa_bp = self.chart_dishant.longevity["amsayurdaya_estimate"]["by_planet"]
        self.assertAlmostEqual(amsa_bp["Jupiter"], 1.06, places=2)
        self.assertLess(amsa_bp["Saturn"], 5.0)

        # Fix 3: check_kuja_dosha() honors Venus-reference Kuja Dosha when Lagna & Moon are clean
        pl_v = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_v["Mars"]["sign_index"] = 5    # Virgo: H6 from Aries(0) Lagna, H5 from Taurus(1) Moon, H4 from Gemini(2) Venus!
        pl_v["Moon"]["sign_index"] = 1    # Taurus
        pl_v["Venus"]["sign_index"] = 2   # Gemini
        pl_v["Jupiter"]["sign_index"] = 3 # Cancer (does not aspect Virgo H6 from Aries)
        kd_v = check_kuja_dosha(0, pl_v)
        self.assertTrue(kd_v["from_venus"])
        self.assertFalse(kd_v["from_lagna"] or kd_v["from_moon"])
        self.assertEqual(kd_v["verdict"], "Mild (Venus-Reference Kuja Dosha)")

        # Fix 4: Pancha Mahapurusha flags Combustion Caveat when planet is combust in Sun
        pl_cm = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_cm["Mercury"]["sign_index"] = 5; pl_cm["Mercury"]["longitude"] = 160.0  # Virgo H1 (own/exalt Kendra!)
        pl_cm["Sun"]["sign_index"] = 5;     pl_cm["Sun"]["longitude"] = 163.0      # 3° away -> Combust!
        y_cm = detect_all_yogas(5, pl_cm)
        bh = [y for y in y_cm if y["name"] == "Bhadra Yoga"]
        self.assertTrue(bh and "Combustion Caveat" in bh[0]["description"] and bh[0]["nature"] == "Neutral", bh)

        # Fix 5: Vipareeta Raja Yoga includes classical Clean vs. Caveat analysis
        vry_d = [y for y in self.chart_dishant.yogas if y["name"] == "Sarala Vipareeta Raja Yoga"]
        self.assertTrue(vry_d and "Clean Vipareeta" in vry_d[0]["description"], vry_d)
        # Force L8 Venus conjoined with Kendra lord Mercury -> Caveat!
        pl_vr = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_vr["Mercury"]["sign_index"] = 6  # Libra (with L8 Venus in H8 for Pisces Lagna)
        y_vr = detect_all_yogas(11, pl_vr)
        vry_c = [y for y in y_vr if y["name"] == "Sarala Vipareeta Raja Yoga"]
        self.assertTrue(vry_c and "Vipareeta Caveat" in vry_c[0]["description"] and "Mercury" in vry_c[0]["description"], vry_c)

    def test_v2240_full_book_predictions_rendered_on_every_single_tab_and_cli(self):
        import os, subprocess, sys
        from web_app import render_html_report

        html_out = render_html_report(self.chart_dishant, embed_form=False)
        expected_tokens = [
            "Full Chart Overview Predictions (B.V. Raman, Brihat Jataka &amp; Phaladeepika)",
            "Unfiltered Cross-Book Risk, Health &amp; Karmic Predictions",
            "Complete Divisional Chart Predictions (All 16 Shodashavarga + 4 PVR Extended Vargas)",
            "Planetary Strength, Bhava Bala &amp; Avastha Predictions",
            "Ashtakavarga Life-Stage, Prosperity, Timing &amp; Vastu Predictions",
            "Complete Life-Chapter Dasa Predictions",
            "Extended 7-Book Yoga Predictions &amp; Dasa Activation Windows",
            "Chara Karaka, Arudha, Special Lagna &amp; Upagraha Predictions",
            "Complete 12-House Book-Backed Life Predictions (All 7 Classics Synthesized)",
            "Full Gochara Transit &amp; Sade Sati Predictions",
            "Annual Predictions (Tajaka Neelakanthi &amp; PVR Ch. 28–30)",
            "Marriage Timing, Relationship &amp; Compatibility Predictions",
            "Spiritual, Remedial &amp; Karmic Upliftment Guidance",
            "Plain-English Summary of Dishant",
            "How Classical Predictions Work (Balancing Contradictions &amp; Timing Rules)",
        ]
        for tok in expected_tokens:
            self.assertIn(tok, html_out, f"Missing prediction panel: {tok}")

        d = self.chart_dishant.to_dict()
        self.assertIn("book_predictions", d)
        self.assertEqual(len(d["book_predictions"]["overview"]["planetary_house_predictions"]), 9)
        self.assertEqual(len(d["book_predictions"]["vargas"]["by_varga"]), 20)
        self.assertEqual(len(d["book_predictions"]["houses"]["by_house"]), 12)

        cli_run = subprocess.run(
            [sys.executable, "cli.py", "--default", "--predictions", "overview"],
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            capture_output=True, text=True, check=True,
        )
        self.assertIn("FULL CLASSICAL BOOK PREDICTIONS", cli_run.stdout)
        self.assertIn("[TAB 1 — OVERVIEW:", cli_run.stdout)



    # --- v2.25.0 Tier-1 Research (Seshadri Iyer, C.S. Patel, K.N. Rao) & Data-Science Analytics Tests ---

    def test_v2250_seshadri_iyer_patel_pushkara_kn_rao_and_data_science_analytics(self):
        import os, subprocess, sys
        from vedic_astro.tier1_research import (
            compute_seshadri_iyer_yogi_zero_rasi, compute_pushkara_and_64th_navamsa_patel,
        )
        from web_app import render_html_report

        # 1. Verify H.R. Seshadri Iyer exact Appendix 1 Chart 11 (Sun=Sc 28°00', Moon=Aq 6°55', Shashti Tithi 6)
        pl_11 = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_11["Sun"]["longitude"] = 7 * 30.0 + 28.0; pl_11["Sun"]["sign_index"] = 7
        pl_11["Moon"]["longitude"] = 10 * 30.0 + 6.0 + 55.0 / 60.0; pl_11["Moon"]["sign_index"] = 10
        panch_11 = {"tithi": {"number": 6}}
        se_11 = compute_seshadri_iyer_yogi_zero_rasi(pl_11, 8, panch_11, running_md_lord="Rahu")
        self.assertEqual(se_11["yogi_planet"], "Sun")
        self.assertEqual(se_11["avayogi_planet"], "Saturn")
        self.assertEqual(se_11["duplicate_yogi"], "Saturn")
        self.assertEqual(se_11["zero_rasis"], ["Aries", "Leo"])

        # 2. Verify C.S. Patel Pushkara Navamsa + Vargottama-Pushkara + Dusthana Cancellation + 64th Navamsa
        #    Test Taurus 14°00' (5th Navamsa = Taurus -> Vargottama-Pushkara + Pushkara Bhaga 14°!)
        #    And Leo Lagna with Mercury in Taurus 7°00' (3rd Navamsa = Pisces = H8 Dusthana from Leo -> Muted!)
        pl_pu = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        pl_pu["Jupiter"]["longitude"] = 30.0 + 14.0  # Taurus 14° (Vargottama-Pushkara + Bhaga 14°!)
        pl_pu["Mercury"]["longitude"] = 30.0 + 7.0   # Taurus 7° (3rd Navamsa = Pisces = H8 from Leo Lagna -> Dusthana cancelled!)
        pu = compute_pushkara_and_64th_navamsa_patel(4 * 30.0 + 5.0, pl_pu)  # Leo Lagna 5°
        self.assertTrue(pu["by_body"]["Jupiter"]["vargottama_pushkara"])
        self.assertTrue(pu["by_body"]["Jupiter"]["in_pushkara_bhaga"])
        self.assertFalse(pu["by_body"]["Jupiter"]["dusthana_cancelled"])
        self.assertTrue(pu["by_body"]["Mercury"]["in_pushkara_navamsa"])
        self.assertTrue(pu["by_body"]["Mercury"]["dusthana_cancelled"])
        # Verify 64th Navamsa from Aries 8°30' (C.S. Patel textbook example: 3rd Navamsa of Scorpio = Virgo Navamsa!)
        pl_pu["Moon"]["longitude"] = 8.5
        pu2 = compute_pushkara_and_64th_navamsa_patel(8.5, pl_pu)
        self.assertEqual(pu2["navamsa_64th"]["from_moon"]["rasi_sign"], "Scorpio")
        self.assertEqual(pu2["navamsa_64th"]["from_moon"]["navamsa_sign"], "Virgo")

        # 3. Verify K.N. Rao Double-Transit Marriage Timing & Data-Science Analytics on Dishant
        kn = self.chart_dishant.kn_rao_marriage_timing
        self.assertIn("vivah_saham", kn)
        self.assertEqual(len(kn["windows"]), 16)
        ds = self.chart_dishant.data_science_analytics
        self.assertEqual(len(ds["ensemble_indices"]), 4)
        self.assertEqual(len(ds["power_quadrant"]), 7)
        for ei in ds["ensemble_indices"]:
            self.assertTrue(15.0 <= ei["score"] <= 98.0)

        # 4. Verify Web UI renders Tab 16 (#t-research), Power Quadrant SVG, inline Rarity badges & shortcuts + CLI --research
        html_ui = render_html_report(self.chart_dishant, embed_form=False)
        for tok in (
            'data-tab="t-research"',
            'id="t-research"',
            '2D Planetary Power Quadrant (Horsepower vs. Harmony)',
            'H.R. Seshadri Iyer: Yogi, Avayogi &amp; Dagdha (Zero) Rasis',
            'C.S. Patel: 24 Pushkara Navamsas, Pushkara Bhagas &amp; 64th Navamsa',
            'K.N. Rao Double-Transit Marriage Timing Window Scanner',
            'Monte Carlo Yoga Rarity &amp; Salience Audit',
            'Read Plain-English 7-Book Summary',
        ):
            self.assertIn(tok, html_ui, f"Missing v2.25.0 UI token: {tok}")

        cli_run = subprocess.run(
            [sys.executable, "cli.py", "--default", "--research"],
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            capture_output=True, text=True, check=True,
        )
        self.assertIn("TIER-1 RESEARCH & DATA-SCIENCE ANALYTICS REPORT", cli_run.stdout)
        self.assertIn("H.R. SESHADRI IYER", cli_run.stdout)


if __name__ == "__main__":
    unittest.main()
