"""
Unit & Astronomical Verification Test Suite for the Pure-Python Vedic Astrology App.
"""

import datetime
import json
import unittest

from vedic_astro import (
    VedicHoroscope, WORLD_CITIES, DEFAULT_CHART,
    find_city, resolve_tz_offset, PLANETS_7,
)
from vedic_astro.vargas import SHODASHAVARGA_KEYS, varga_sign
from web_app import render_html_report, _build_chart_from_params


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

    def test_world_cities_order_and_aliases(self):
        # Preserve [0]=Morbi, [1]=Ahmedabad!
        self.assertEqual(WORLD_CITIES[0]["name"], "Morbi, Gujarat, India")
        self.assertAlmostEqual(WORLD_CITIES[0]["lat"], 22.81731, places=5)
        self.assertAlmostEqual(WORLD_CITIES[0]["lon"], 70.8377, places=4)
        self.assertEqual(WORLD_CITIES[1]["name"], "Ahmedabad, Gujarat, India")
        self.assertGreaterEqual(len(WORLD_CITIES), 175)

        # Alias & flexible lookup
        self.assertEqual(find_city("Morbi, India")["name"], "Morbi, Gujarat, India")
        self.assertEqual(find_city("Bombay")["name"], "Mumbai, Maharashtra, India")
        self.assertEqual(find_city("Karol Bagh")["name"], "New Delhi, India")
        self.assertEqual(find_city("Baroda")["name"], "Vadodara, Gujarat, India")
        self.assertEqual(find_city("Kashi")["name"], "Varanasi, Uttar Pradesh, India")

    def test_dst_aware_timezone_resolution(self):
        self.assertAlmostEqual(resolve_tz_offset("Asia/Kolkata", datetime.datetime(1999, 12, 18, 12, 45)), 5.5)
        self.assertAlmostEqual(resolve_tz_offset("Asia/Kathmandu", datetime.datetime(2000, 1, 1, 12, 0)), 5.75)
        # Override always wins
        self.assertAlmostEqual(resolve_tz_offset("Asia/Kolkata", datetime.datetime(1999, 12, 18, 12, 45), "+06:00"), 6.0)
        self.assertAlmostEqual(resolve_tz_offset("America/New_York", datetime.datetime(2000, 1, 15, 12, 0), "-4.5"), -4.5)

    def test_default_chart_dishant(self):
        chart = VedicHoroscope.from_default()
        self.assertEqual(chart.name, "Dishant")
        self.assertEqual(chart.gender, "M")
        self.assertEqual(chart.place, "Morbi, India")
        self.assertAlmostEqual(chart.latitude, 22.81731, places=5)
        self.assertAlmostEqual(chart.longitude, 70.8377, places=4)
        self.assertEqual(chart.tz_name, "Asia/Kolkata")
        self.assertAlmostEqual(chart.tz_offset, 5.5)
        self.assertEqual(chart.ashtakavarga["sav_total"], 337)

        # Verify web app empty query string loads Dishant default chart
        w_chart, w_style = _build_chart_from_params({})
        self.assertEqual(w_chart.name, "Dishant")
        self.assertEqual(w_chart.gender, "M")
        self.assertEqual(w_style, "north")
        html_page = render_html_report(w_chart, chart_style=w_style, embed_form=True)
        self.assertIn("Dishant", html_page)
        self.assertIn("Morbi, Gujarat, India", html_page)

    def test_ephemeris_accuracy_pvr_chart_1(self):
        self.assertEqual(self.chart_pvr1.ascendant["sign"], "Virgo")
        self.assertEqual(self.chart_pvr1.planets["Sun"]["sign"], "Pisces")
        self.assertEqual(self.chart_pvr1.planets["Moon"]["sign"], "Gemini")
        self.assertEqual(self.chart_pvr1.planets["Mars"]["sign"], "Aries")
        self.assertEqual(self.chart_pvr1.planets["Mercury"]["sign"], "Pisces")
        self.assertEqual(self.chart_pvr1.planets["Jupiter"]["sign"], "Aries")
        self.assertEqual(self.chart_pvr1.planets["Venus"]["sign"], "Pisces")
        self.assertEqual(self.chart_pvr1.planets["Saturn"]["sign"], "Aries")
        self.assertEqual(self.chart_pvr1.planets["Rahu"]["sign"], "Cancer")

    def test_ephemeris_accuracy_1963_chart(self):
        self.assertEqual(self.chart_rath.ascendant["sign"], "Pisces")
        self.assertEqual(self.chart_rath.planets["Sun"]["sign"], "Cancer")
        self.assertEqual(self.chart_rath.planets["Moon"]["sign"], "Aquarius")
        self.assertEqual(self.chart_rath.planets["Jupiter"]["sign"], "Pisces")
        self.assertEqual(self.chart_rath.planets["Saturn"]["sign"], "Capricorn")
        self.assertTrue(self.chart_rath.planets["Saturn"]["retrograde"])

    def test_all_16_vargas_present(self):
        for vk in SHODASHAVARGA_KEYS:
            self.assertIn(vk, self.chart_pvr1.vargas)
            self.assertEqual(len(self.chart_pvr1.vargas[vk]["planets"]), 9)
        self.assertEqual(varga_sign(0.5, 9), 0)
        self.assertEqual(varga_sign(359.5, 9), 11)

    def test_ashtakavarga_invariant_337(self):
        for chart in (self.chart_pvr1, self.chart_rath):
            av = chart.ashtakavarga
            self.assertEqual(av["sav_total"], 337)
            self.assertEqual(sum(av["bav"]["Sun"]), 48)
            self.assertEqual(sum(av["bav"]["Moon"]), 49)
            self.assertEqual(sum(av["bav"]["Mars"]), 39)
            self.assertEqual(sum(av["bav"]["Mercury"]), 54)
            self.assertEqual(sum(av["bav"]["Jupiter"]), 56)
            self.assertEqual(sum(av["bav"]["Venus"]), 52)
            self.assertEqual(sum(av["bav"]["Saturn"]), 39)

    def test_vimshottari_120_year_cycle(self):
        mds = self.chart_pvr1.vimshottari["mahadasas"]
        self.assertEqual(len(mds), 9)
        self.assertEqual(sum(m["full_years"] for m in mds), 120)
        self.assertGreater(self.chart_pvr1.vimshottari["birth_balance_years"], 0.0)

    def test_shadbala_and_yogas(self):
        for p in PLANETS_7:
            sb = self.chart_rath.shadbala[p]
            self.assertGreater(sb["total_rupas"], 1.0)
        yoga_names = [y["name"] for y in self.chart_rath.yogas]
        self.assertIn("Hamsa Yoga", yoga_names)

    def test_exports_svg_json_html_text(self):
        svg_n = self.chart_pvr1.get_svg_chart("D-1", "north")
        svg_s = self.chart_pvr1.get_svg_chart("D-9", "south")
        self.assertIn("<svg", svg_n)
        self.assertIn("<svg", svg_s)

        js = self.chart_pvr1.to_json()
        parsed = json.loads(js)
        self.assertEqual(parsed["ashtakavarga"]["sav_total"], 337)

        html_doc = render_html_report(self.chart_pvr1, embed_form=True)
        self.assertIn("<!DOCTYPE html>", html_doc)
        self.assertIn("Vedic Astrology", html_doc)

        txt = self.chart_pvr1.text_report()
        self.assertIn("SARVASHTAKAVARGA", txt)


if __name__ == "__main__":
    unittest.main()
