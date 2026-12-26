"""
Command-Line Interface for the Vedic Astrology (Jyotish) Python App.
Examples:
    python cli.py --default
    python cli.py --name "Dishant" --gender M --date 1999-12-18 --time 12:45:00 --city "Morbi, India"
    python cli.py --date 1984-02-17 --time 22:35:00 --city "Karol Bagh" --html report.html --json chart.json
    python cli.py --list-cities
"""

import argparse
import datetime
import json
from vedic_astro import VedicHoroscope, WORLD_CITIES, DEFAULT_CHART, find_city, search_cities, get_swisseph_status
from vedic_astro.ephemeris import parse_birth_datetime
from web_app import render_html_report


def main():
    parser = argparse.ArgumentParser(description="Pure-Python Vedic Astrology (Jyotish) Horoscope Calculator")
    parser.add_argument("--default", action="store_true", help="Compute the built-in default chart (Dishant, Morbi, India)")
    parser.add_argument("--name", default=None, help=f"Name of the native (default: {DEFAULT_CHART['name']})")
    parser.add_argument("--gender", default=None, choices=["M", "F", "O"], help="Gender (M/F/O)")
    parser.add_argument("--date", help="Birth date in YYYY-MM-DD format")
    parser.add_argument("--time", default=None, help="Birth time in HH:MM or HH:MM:SS (24-hour local)")
    parser.add_argument("--city", help="City name or alias from WORLD_CITIES (e.g. 'Morbi, India', 'Bombay', 'Delhi')")
    parser.add_argument("--lat", type=float, help="Latitude in decimal degrees (+N / -S)")
    parser.add_argument("--lon", type=float, help="Longitude in decimal degrees (+E / -W)")
    parser.add_argument("--tz-name", dest="tz_name", default="", help="IANA timezone name (e.g. Asia/Kolkata, America/New_York)")
    parser.add_argument("--tz", "--tz-override", dest="tz_override", default="", help="Manual UTC offset override in hours (e.g. 5.5, -4)")
    parser.add_argument("--place", default="", help="Custom place label")
    parser.add_argument("--ayanamsa", default="lahiri", choices=["lahiri", "raman", "kp", "fagan_bradley"])
    parser.add_argument("--true-node", action="store_true", help="Use True Rahu/Ketu instead of Mean Nodes")
    parser.add_argument("--ephemeris", default="auto", choices=["auto", "swisseph_wasm", "builtin"], help="Ephemeris backend (auto prefers swisseph-wasm if installed)")
    parser.add_argument("--ephemeris-status", action="store_true", help="Print swisseph-wasm availability and setup instructions")
    parser.add_argument("--external-ephemeris", dest="ext_ephem", default=None, metavar="JSON_FILE", help="Load precomputed swisseph-wasm JSON output from file")
    parser.add_argument("--av-school", default="parasara", choices=["parasara", "phaladeepika"], help="Ashtakavarga BAV school")
    parser.add_argument("--chara-mode", default="parasara", choices=["parasara", "knrao"], help="Chara Dasa calculation mode")
    parser.add_argument("--drig-school", default="bphs", choices=["bphs", "standard"], help="Shadbala Drig Bala convention")
    parser.add_argument("--bhava-system", default="sripati", choices=["sripati", "equal"], help="Bhava Chalit cusp system")
    parser.add_argument("--dasa-year", default="gregorian", choices=["gregorian", "sidereal", "savana"], help="Dasa year length (365.2425 / 365.2564 / 360 days)")
    parser.add_argument("--kalavela-school", default="standard", choices=["standard", "bphs_equated", "pvr"], help="Gulika/Mandi calculation school (standard / bphs_equated / pvr)")
    parser.add_argument("--ashtottari-mode", default="27_star", choices=["27_star", "28_abhijit"], help="Ashtottari Dasa nakshatra scheme (27_star / 28_abhijit)")
    parser.add_argument("--rahu-latta", type=int, default=8, choices=[8, 9], help="Rahu backward Latta offset (8=Phaladeepika / 9=PVR)")
    parser.add_argument("--transits", action="store_true", help="Also print today's Gochara transits & Sade Sati status")
    parser.add_argument("--varshaphal", type=int, default=None, metavar="YEAR", help="Also print Tajaka Varshaphal summary for YEAR")
    parser.add_argument("--style", default="north", choices=["north", "south"], help="SVG chart style for HTML export")
    parser.add_argument("--theme", default="celestial", choices=["celestial", "midnight", "classic"], help="Visual theme for HTML export")
    parser.add_argument("--guide", action="store_true", help="Print a plain-English 4-step beginner walkthrough before the report")
    parser.add_argument("--candid", action="store_true", help="Print the unfiltered, zero-sugarcoating classical astrologer audit")
    parser.add_argument("--classical", nargs="?", const="all", default=None, choices=["all", "bphs", "pvr", "phaladeepika", "brihat_jataka", "raman"], help="Print the detailed 7-book classical library report (all or specific book)")
    parser.add_argument("--predictions", nargs="?", const="all", default=None, choices=["all", "overview", "vargas", "strength", "ashtaka", "dasas", "yogas", "special", "houses", "transits", "varshaphal", "compat", "remedies"], help="Print full book-backed predictions for all or a specific tab")
    parser.add_argument("--research", action="store_true", help="Print Tier-1 Research (Seshadri Iyer, C.S. Patel, K.N. Rao) & Data-Science Analytics report")
    parser.add_argument("--json", dest="json_out", help="Export full horoscope JSON to file")
    parser.add_argument("--html", dest="html_out", help="Export standalone HTML report with SVG charts to file")
    parser.add_argument("--list-cities", nargs="?", const="", metavar="QUERY", help="List built-in WORLD_CITIES (optionally filtered by QUERY)")
    args = parser.parse_args()

    if args.ephemeris_status:
        print(json.dumps(get_swisseph_status(), indent=2))
        return

    ext_ephem = None
    if args.ext_ephem:
        with open(args.ext_ephem, encoding='utf-8') as ef:
            ext_ephem = json.load(ef)

    if args.list_cities is not None:
        matches = search_cities(args.list_cities, limit=len(WORLD_CITIES))
        print(f"WORLD_CITIES ({len(matches)} match(es)):")
        for idx, c in enumerate(matches):
            al = f"  [aliases: {', '.join(c['aliases'])}]" if c.get("aliases") else ""
            print(f"  [{idx:>3}] {c['name']:<36} Lat={c['lat']:+9.5f} Lon={c['lon']:+10.5f} {c['tzName']}{al}")
        return

    if args.default:
        chart = VedicHoroscope.from_default(
            ayanamsa=args.ayanamsa, true_node=args.true_node,
            ashtakavarga_school=args.av_school, chara_mode=args.chara_mode,
            drig_school=args.drig_school, bhava_system=args.bhava_system,
            ephemeris_backend=args.ephemeris, external_ephemeris=ext_ephem, dasa_year_type=args.dasa_year,
        )
    else:
        dc = DEFAULT_CHART
        if not args.date:
            print("=== Vedic Astrology Interactive Mode (press Enter for default) ===")
            args.name = input(f"Name [{dc['name']}]: ").strip() or dc["name"]
            args.gender = (input(f"Gender (M/F/O) [{dc['gender']}]: ").strip() or dc["gender"]).upper()
            args.date = input(f"Birth Date (YYYY-MM-DD) [{dc['dob']}]: ").strip() or dc["dob"]
            args.time = input(f"Birth Time (HH:MM:SS, 24h) [{dc['tob']}]: ").strip() or dc["tob"]
            city_in = input(f"Birth Place [{dc['place']}]: ").strip() or dc["place"]
            matched = find_city(city_in)
            if matched:
                args.place = city_in
                args.lat = matched["lat"]
                args.lon = matched["lon"]
                args.tz_name = matched["tzName"]
            else:
                args.place = city_in
                args.lat = float(input("Latitude (+N/-S): "))
                args.lon = float(input("Longitude (+E/-W): "))
                args.tz_override = input("UTC Offset in hours (e.g. 5.5): ").strip()

        name = args.name or dc["name"]
        gender = args.gender or dc["gender"]
        time_raw = args.time or dc["tob"]
        birth_dt = parse_birth_datetime(args.date, time_raw)

        if args.city:
            matched = find_city(args.city)
            if not matched:
                raise SystemExit(f"Unknown city '{args.city}'. Run with --list-cities to search {len(WORLD_CITIES)} cities.")
            lat = args.lat if args.lat is not None else matched["lat"]
            lon = args.lon if args.lon is not None else matched["lon"]
            tz_name = args.tz_name or matched["tzName"]
            place = args.place or matched["name"]
        else:
            if args.lat is None or args.lon is None:
                raise SystemExit("Please specify --default, --city, or --lat and --lon.")
            lat, lon = args.lat, args.lon
            tz_name = args.tz_name or ""
            place = args.place or f"{lat:.4f}, {lon:.4f}"

        chart = VedicHoroscope(
            birth_dt=birth_dt,
            tz_offset=None,
            latitude=lat,
            longitude=lon,
            name=name,
            gender=gender,
            place=place,
            tz_name=tz_name,
            tz_override=args.tz_override,
            ayanamsa=args.ayanamsa,
            true_node=args.true_node,
            ashtakavarga_school=args.av_school,
            chara_mode=args.chara_mode,
            drig_school=args.drig_school,
            bhava_system=args.bhava_system,
            ephemeris_backend=args.ephemeris,
            external_ephemeris=ext_ephem,
            dasa_year_type=args.dasa_year,
            kalavela_school=args.kalavela_school,
            ashtottari_mode=args.ashtottari_mode,
            rahu_latta_offset=args.rahu_latta,
        )

    if args.guide:
        g = chart.get_guidance()
        print('\n=== ' + g['headline'].upper() + ' ===')
        for st in g['steps']:
            print(f"  Step {st['step']} [{st['badge']}] {st['title']}:\n    {st['text']}")
        print()
    print(chart.text_report())
    if args.candid:
        ca = chart.get_candid_report()
        print('\n=== ' + ca['headline'].upper() + ' ===')
        print('  Badhaka   :', ca['badhaka']['summary'])
        print('  Gandanta  :', ', '.join(f"{g['body']}({g['degree']}° {g['sign']})" for g in ca['gandanta']) or 'None')
        print('  MrityuBhag:', ', '.join(f"{m['body']}({m['degree']}° {m['sign']})" for m in ca['mrityu_bhaga']) or 'None')
        print('  22nd Drek :', ca['crisis_triggers']['khara_22nd_drekkana']['sign'], '(Lord:', ca['crisis_triggers']['khara_22nd_drekkana']['lord'] + ')')
        print('  Balarishta:', ca['balarishta']['verdict'])
        if ca.get('retrograde_analysis'):
            print('  Retrograde:', ', '.join(f"{r['planet']}({r['motion_state']}, {r['speed_deg_day']:+.4f}°/d, CB={r['chesta_bala']:.1f}V)" for r in ca['retrograde_analysis']))
        for pil in ca['life_pillars']:
            print(f"\n  [{pil['pillar']}]")
            for pr in pil['pros']: print(f'    + {pr}')
            for co in pil['cons']: print(f'    ! {co}')
    if args.transits:
        tr = chart.get_transits()
        print(f"\n--- GOCHARA TRANSITS ({tr['date']}) | {tr['sade_sati_status']} ---")
        for row in tr['planets']:
            print(f"  {row['planet']:<8} {row['formatted']:<15} H{row['house_from_moon']:>2}(Mo) BAV={str(row['bav_bindus']):>4} Kaksha={row['kaksha_lord']:<9} -> {row['verdict']}")
    if args.research:
        print()
        print(chart.research_text_report())
    if args.predictions:
        _tr_p = chart.get_transits()
        _vp_p = chart.get_varshaphal(args.varshaphal if args.varshaphal is not None else datetime.date.today().year)
        print()
        print(chart.predictions_text_report(args.predictions, transit_dict=_tr_p, varshaphal_dict=_vp_p))
    if args.classical:
        print()
        print(chart.classical_text_report(args.classical))
    if args.varshaphal is not None:
        vp = chart.get_varshaphal(args.varshaphal)
        print(f"\n--- TAJAKA VARSHAPHAL ({vp['target_year']}) ---")
        print(f"  Solar Return: {vp['solar_return_datetime']} | Varsha Lagna: {vp['varsha_lagna']['formatted']} | Muntha: {vp['muntha']['sign']} (H{vp['muntha']['house']}) | Varsheshwara: {vp['varsheshwara']}")
        me = vp.get("muntha_effect_pvr28", ("Neutral", ""))
        print(f"  Muntha Theme: [{me[0]}] {me[1]}")
        ty16 = vp.get("all_16_tajaka_yogas_pvr29") or vp.get("tajaka_yogas", [])
        print("  Tajaka Yogas: " + (", ".join(f"{y['name']}({'/'.join(y['planets'])})" for y in ty16) or "None"))
        vnd = vp.get("varsha_narayana_dasa_pvr30", [])
        if vnd:
            print("  Varsha ND   : " + ", ".join(f"{x['sign']}({x['days']}d: {x['start']}->{x['end']})" for x in vnd))

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            f.write(chart.to_json())
        print(f"Saved JSON report to: {args.json_out}")

    if args.html_out:
        with open(args.html_out, "w", encoding="utf-8") as f:
            f.write(render_html_report(chart, chart_style=args.style, theme=args.theme, embed_form=False))
        print(f"Saved HTML report to: {args.html_out}")


if __name__ == "__main__":
    main()
