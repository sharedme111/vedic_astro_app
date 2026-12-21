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

    def test_fix04_vikala_combust_avastha_reachable(self):
        pl = {p: dict(v) for p, v in self.chart_dishant.planets.items()}
        # Place Venus 2 deg from Sun in Libra (Own Sign) -> must report Vikala because combust!
        pl["Sun"]["longitude"] = 200.0
        pl["Sun"]["sign_index"] = 6
        pl["Sun"]["degree_in_sign"] = 20.0
        pl["Venus"]["longitude"] = 202.0
        pl["Venus"]["sign_index"] = 6
        pl["Venus"]["degree_in_sign"] = 22.0
        av = compute_avasthas(pl)
        self.assertTrue(av["Venus"]["combust"])
        self.assertIn("Vikala", av["Venus"]["deeptadi"])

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
        pl["Saturn"]["sign_index"] = 2   # Gemini, solo, deg = 10
        pl["Saturn"]["degree_in_sign"] = 10.0
        pl["Rahu"]["sign_index"] = 4     # Leo, solo, deg = 5 => backward adv = 25 > 10 -> Rahu wins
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


if __name__ == "__main__":
    unittest.main()
