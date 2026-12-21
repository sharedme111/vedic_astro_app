"""
Zero-Dependency Pure-Python Web Application for Vedic Astrology (Jyotish).
Run with:
    python web_app.py
    python web_app.py --port 8080 --open
Then open http://127.0.0.1:8080 in your browser.
"""

import datetime
import html
import json
import urllib.parse
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler

from vedic_astro import (
    VedicHoroscope, WORLD_CITIES, DEFAULT_CHART,
    find_city, search_cities, SIGNS, PLANETS_9, PLANETS_7,
)
from vedic_astro.vargas import SHODASHAVARGA_KEYS


class ReusableHTTPServer(HTTPServer):
    allow_reuse_address = True


def _esc(val) -> str:
    return html.escape(str(val), quote=True)


def _dignity_badge(dig: str) -> str:
    dl = dig.lower()
    if "exalted" in dl:
        cls = "ok"
    elif "moolatrikona" in dl or "own sign" in dl:
        cls = "teal"
    elif "great friend" in dl or "friend" in dl:
        cls = "info"
    elif "debilitated" in dl or "great enemy" in dl:
        cls = "danger"
    elif "enemy" in dl:
        cls = "warn"
    else:
        cls = "neutral"
    return f'<span class="badge {cls}">{_esc(dig)}</span>'


def _sav_cell_class(val: int) -> str:
    if val >= 30:
        return "sav-high"
    if val <= 24:
        return "sav-low"
    return "sav-mid"


def render_html_report(chart: VedicHoroscope, chart_style: str = "north", embed_form: bool = False) -> str:
    """Render a complete, refined, self-contained HTML page (used by both Web UI and HTML export)."""
    d = chart.to_dict()
    meta = d["meta"]
    panch = d["panchanga"]
    asc = d["ascendant"]

    # Primary SVGs (D-1, D-9, D-10)
    svg_d1 = chart.get_svg_chart("D-1", chart_style, size=340)
    svg_d9 = chart.get_svg_chart("D-9", chart_style, size=340)
    svg_d10 = chart.get_svg_chart("D-10", chart_style, size=340)

    # Planetary rows
    planet_rows = []
    for pl in PLANETS_9:
        pd = d["planets"][pl]
        av = d["avasthas"][pl]
        vim = d["vimsopaka"][pl]
        flags = []
        if pd["retrograde"] and pl not in ("Rahu", "Ketu"):
            flags.append('<span class="badge warn">Retro</span>')
        if pd["combustion"]["combust"]:
            flags.append('<span class="badge danger">Combust</span>')
        if vim["vargottama"]:
            flags.append('<span class="badge indigo">Vargottama</span>')
        flags_html = " ".join(flags) if flags else '<span class="muted">—</span>'
        planet_rows.append(
            f"<tr>"
            f"<td><b>{pl}</b></td>"
            f"<td class='mono'>{_esc(pd['formatted'])}</td>"
            f"<td><span class='house-pill'>H{pd['house']}</span></td>"
            f"<td>{_esc(pd['nakshatra'])} <span class='muted'>P{pd['pada']}</span></td>"
            f"<td>{_dignity_badge(pd['dignity'])}</td>"
            f"<td>{_esc(av['baladi'])}</td>"
            f"<td>{_esc(av['deeptadi'])}</td>"
            f"<td>{_esc(pd['shashtiamsa']['deity'])}</td>"
            f"<td>{flags_html}</td>"
            f"</tr>"
        )

    # All 16 Vargas grid
    varga_cards = []
    for vk in SHODASHAVARGA_KEYS:
        vc = d["vargas"][vk]
        v_svg = chart.get_svg_chart(vk, chart_style, size=270)
        varga_cards.append(
            f'<div class="varga-card" data-varga="{_esc(vk.lower())} {_esc(vc["name"].lower())}">'
            f'{v_svg}'
            f'<div class="varga-cap"><b>{_esc(vk)} {_esc(vc["name"])}</b> &bull; Lagna: {_esc(vc["asc_sign_name"])}</div>'
            f'<div class="muted" style="font-size:11.5px;margin-top:2px">{_esc(vc["purpose"])}</div>'
            f'</div>'
        )

    # Shadbala rows with visual progress bars
    shadbala_rows = []
    for pl in PLANETS_7:
        sb = d["shadbala"][pl]
        vim = d["vimsopaka"][pl]
        pct = max(8, min(100, int(round(sb["strength_ratio"] * 75))))
        bar_cls = "bar-ok" if sb["is_strong"] else "bar-warn"
        status = '<span class="badge ok">Strong</span>' if sb["is_strong"] else '<span class="badge warn">Below Min</span>'
        shadbala_rows.append(
            f"<tr><td><b>{pl}</b></td><td>{sb['sthana_bala']}</td><td>{sb['dig_bala']}</td>"
            f"<td>{sb['kala_bala']}</td><td>{sb['chesta_bala']}</td><td>{sb['naisargika_bala']}</td>"
            f"<td>{sb['drig_bala']}</td><td class='mono'><b>{sb['total_rupas']:.2f}</b> / {sb['required_rupas']:.1f}</td>"
            f"<td><div class='bar-wrap'><div class='bar-fill {bar_cls}' style='width:{pct}%'></div></div>"
            f"<div style='font-size:11px;margin-top:3px'>{sb['strength_ratio']:.2f}x {status}</div></td>"
            f"<td class='mono'>{vim['shodasavarga']:.2f}/20</td></tr>"
        )

    # Ashtakavarga table + SAV heatmap
    av_hdr = "".join(f"<th>{s[:3]}</th>" for s in SIGNS)
    av_rows = []
    for pl in PLANETS_7:
        vals = d["ashtakavarga"]["bav"][pl]
        cells = "".join(
            f"<td class='{'bav-hi' if v >= 5 else ('bav-lo' if v <= 2 else '')}'>{v}</td>"
            for v in vals
        )
        pinda = d["ashtakavarga"]["pindas"][pl]["sodhya_pinda"]
        av_rows.append(f"<tr><td><b>{pl}</b></td>{cells}<td><b>{sum(vals)}</b></td><td class='mono'>{pinda}</td></tr>")
    sav_cells = "".join(
        f"<td class='{_sav_cell_class(v)}'><b>{v}</b></td>"
        for v in d["ashtakavarga"]["sav_by_sign"]
    )
    av_rows.append(
        f'<tr class="sav-row"><td><b>SAV</b></td>{sav_cells}<td><b>{d["ashtakavarga"]["sav_total"]}</b></td><td>—</td></tr>'
    )
    sav_house_chips = "".join(
        f'<div class="sav-chip {_sav_cell_class(pts)}"><div class="k">H{h}</div><div class="v">{pts}</div></div>'
        for h, pts in d["ashtakavarga"]["sav_by_house"].items()
    )

    # Yogas list
    yoga_cards = []
    for y in d["yogas"]:
        cls = "ok" if y["nature"] == "Benefic" else ("danger" if y["nature"] == "Challenging" else "info")
        yoga_cards.append(
            f'<div class="item-card"><div class="item-head"><b>{_esc(y["name"])}</b> '
            f'<span class="badge {cls}">{_esc(y["category"])}</span></div>'
            f'<div class="muted" style="font-size:12px;margin-top:2px">Planets: {_esc(", ".join(y["planets"]))}</div>'
            f'<p style="margin:6px 0 0;font-size:13.5px">{_esc(y["description"])}</p></div>'
        )
    kd = d["kuja_dosha"]
    kd_cls = "ok" if "No " in kd["verdict"] else ("warn" if "Cancelled" in kd["verdict"] else "danger")
    kd_canc = f"<div class='muted' style='font-size:12px;margin-top:4px'>Cancellations: {_esc('; '.join(kd['cancellations']))}</div>" if kd["cancellations"] else ""
    yoga_cards.append(
        f'<div class="item-card"><div class="item-head"><b>Kuja Dosha (Manglik Check)</b> '
        f'<span class="badge {kd_cls}">{_esc(kd["verdict"])}</span></div>'
        f'<p style="margin:6px 0 0;font-size:13.5px">Mars is in House {kd["mars_house_from_lagna"]} from Lagna, '
        f'House {kd["mars_house_from_moon"]} from Moon, House {kd["mars_house_from_venus"]} from Venus.</p>{kd_canc}</div>'
    )

    # Quick top-yogas strip for Overview tab
    top_yogas_pills = "".join(
        f'<span class="badge ok" style="margin:2px 4px 2px 0">{_esc(y["name"])}</span>'
        for y in d["yogas"] if y["nature"] == "Benefic"
    ) or '<span class="muted">See Yogas tab</span>'

    # Vimshottari Dasa accordion
    vim_blocks = []
    run_md = d["running_dasa"].get("mahadasa")
    run_ad = d["running_dasa"].get("antardasa")
    for md in d["vimshottari"]["mahadasas"]:
        is_curr = (md["lord"] == run_md) and (not md.get("is_remainder"))
        if md["lord"] == run_md and md["start"] <= d["running_dasa"]["date"] <= md["end"]:
            is_curr = True
        open_attr = " open" if is_curr else ""
        curr_tag = ' <span class="badge ok">Running</span>' if is_curr else ""
        rem_tag = ' <span class="badge neutral">Remainder</span>' if md.get("is_remainder") else ""
        ad_rows = []
        for ad in md["antardasas"]:
            ad_cls = ' class="highlight-row"' if (is_curr and ad["lord"] == run_ad) else ""
            ad_rows.append(
                f"<tr{ad_cls}><td>{md['lord']} &rarr; <b>{ad['lord']}</b></td><td class='mono'>{ad['start']}</td>"
                f"<td class='mono'>{ad['end']}</td><td class='mono'>{ad['years']:.2f} yrs</td></tr>"
            )
        vim_blocks.append(
            f'<details{open_attr}><summary><b>{md["lord"]} Mahadasa</b> '
            f'<span class="mono muted">({md["start"]} to {md["end"]}, {md.get("effective_years", md["full_years"]):.2f}y)</span>'
            f'{curr_tag}{rem_tag}</summary>'
            f'<table><thead><tr><th>Sub-Period</th><th>Start</th><th>End</th><th>Duration</th></tr></thead>'
            f'<tbody>{"".join(ad_rows)}</tbody></table></details>'
        )

    yogini_rows = "".join(
        f"<tr><td><b>{p['yogini']}</b></td><td>{p['lord']}</td><td class='mono'>{p['years']}y</td>"
        f"<td class='mono'>{p['start']}</td><td class='mono'>{p['end']}</td></tr>"
        for p in d["yogini_dasa"]["periods"][:16]
    )
    chara_rows = "".join(
        f"<tr><td><b>{p['sign']}</b></td><td>{p['lord']}</td><td class='mono'>{p['years']}y</td>"
        f"<td class='mono'>{p['start']}</td><td class='mono'>{p['end']}</td></tr>"
        for p in d["chara_dasa"]["periods"]
    )
    karaka_rows = "".join(
        f"<tr><td><span class='badge indigo'>{ck['code']}</span></td><td>{ck['name']}</td>"
        f"<td><b>{ck['planet']}</b></td><td>{ck['sign']}</td><td class='mono'>{ck['advancement_deg']:.2f}&deg;</td>"
        f"<td>{_esc(ck['meaning'])}</td></tr>"
        for ck in d["chara_karakas"]
    )
    arudha_rows = "".join(
        f"<tr><td><b>{code}</b></td><td>House {ap['house']}</td><td>{ap['lord']}</td>"
        f"<td><b>{ap['sign']}</b></td><td><span class='house-pill'>H{ap['house_from_lagna']}</span></td></tr>"
        for code, ap in d["arudha_padas"].items()
    )
    sl_rows = "".join(
        f"<tr><td><b>{k}</b></td><td>{v['sign']}</td><td class='mono'>{v['longitude']:.2f}&deg;</td></tr>"
        for k, v in d["special_lagnas"].items()
    )
    up_rows = "".join(
        f"<tr><td><b>{k}</b></td><td>{SIGNS[v['sign_index']]}</td><td class='mono'>{v['longitude']:.2f}&deg;</td></tr>"
        for k, v in {**d["upagrahas"], **d["kalavelas"]}.items()
    )
    house_cards = "".join(
        f'<div class="item-card"><div class="item-head"><b>House {hj["house"]}: {_esc(hj["bhava_name"])} ({_esc(hj["sign"])})</b> '
        f'<span class="badge {_sav_cell_class(hj["sav_bindus"])}">SAV {hj["sav_bindus"]}</span></div>'
        f'<div class="muted" style="font-size:12px;margin-top:2px">{_esc(hj["significations"])}</div>'
        f'<p style="margin:6px 0 0;font-size:13.5px">{_esc(hj["summary"])}</p></div>'
        for hj in d["interpretations"]["house_judgments"]
    )

    # Interactive Birth Form & Header Quick Actions
    form_html = ""
    header_actions = ""
    cities_js_blob = "[]"
    if embed_form:
        bdt = chart.birth_dt
        base_params = {
            "name": chart.name,
            "gender": chart.gender,
            "date": bdt.strftime("%Y-%m-%d"),
            "time": bdt.strftime("%H:%M:%S"),
            "lat": chart.latitude,
            "lon": chart.longitude,
            "tzName": chart.tz_name,
            "tzOverride": chart.tz_override,
            "place": chart.place,
            "ayanamsa": chart.ayanamsa_mode,
            "trueNode": "1" if chart.true_node else "0",
            "style": chart_style,
        }
        qs = urllib.parse.urlencode(base_params)
        alt_style = "south" if chart_style == "north" else "north"
        alt_qs = urllib.parse.urlencode({**base_params, "style": alt_style})

        header_actions = (
            '<div class="hdr-actions">'
            '<a class="hdr-btn primary" href="/">Dishant (Default)</a>'
            f'<a class="hdr-btn" href="/?{alt_qs}">Switch to {alt_style.title()} Chart</a>'
            f'<a class="hdr-btn" href="/export/html?{qs}">Download HTML</a>'
            f'<a class="hdr-btn" href="/api/chart?{qs}" target="_blank">JSON API</a>'
            '<button type="button" class="hdr-btn" onclick="window.print()">Print</button>'
            '</div>'
        )

        # Native select options for ALL 184 cities (always accessible even without typing!)
        matched_cur = find_city(chart.place)
        matched_cur_name = matched_cur["name"] if matched_cur else ""
        city_select_opts = [f'<option value="">-- Browse All {len(WORLD_CITIES)} World Cities --</option>']
        for idx, c in enumerate(WORLD_CITIES):
            sel = " selected" if c["name"] == matched_cur_name else ""
            al_txt = f" ({', '.join(c['aliases'])})" if c.get("aliases") else ""
            city_select_opts.append(f'<option value="{idx}"{sel}>{_esc(c["name"])}{_esc(al_txt)}</option>')

        # Quick city pills (preserving [0]=Morbi, [1]=Ahmedabad first)
        quick_indices = [0, 1, 2, 3, 4, 108, 134]
        quick_pills = "".join(
            f'<button type="button" class="city-pill" onclick="selectCityByIdx({i})">{_esc(WORLD_CITIES[i]["name"].split(",")[0])}</button>'
            for i in quick_indices if i < len(WORLD_CITIES)
        )

        sel_m = " selected" if chart.gender == "M" else ""
        sel_f = " selected" if chart.gender == "F" else ""
        sel_o = " selected" if chart.gender not in ("M", "F") else ""
        sel_lah = " selected" if chart.ayanamsa_mode == "lahiri" else ""
        sel_ram = " selected" if chart.ayanamsa_mode == "raman" else ""
        sel_kp = " selected" if chart.ayanamsa_mode == "kp" else ""
        sel_fb = " selected" if chart.ayanamsa_mode == "fagan_bradley" else ""
        sel_n = " selected" if chart_style == "north" else ""
        sel_s = " selected" if chart_style == "south" else ""
        sel_mean = " selected" if not chart.true_node else ""
        sel_true = " selected" if chart.true_node else ""
        cities_js_blob = json.dumps(WORLD_CITIES, ensure_ascii=False).replace("</", "<\\/")

        form_html = (
            '<form id="birthForm" method="GET" action="/" class="card birth-form">'
            '<div class="form-top">'
            '<div><label>Name</label><input id="nameIn" name="name" value="' + _esc(chart.name) + '" required></div>'
            '<div><label>Gender</label><select name="gender">'
            f'<option value="M"{sel_m}>Male (M)</option>'
            f'<option value="F"{sel_f}>Female (F)</option>'
            f'<option value="O"{sel_o}>Other (O)</option></select></div>'
            f'<div><label>Birth Date</label><input type="date" name="date" value="{bdt.strftime("%Y-%m-%d")}" required></div>'
            f'<div><label>Birth Time (24h)</label><input type="time" step="1" name="time" value="{bdt.strftime("%H:%M:%S")}" required></div>'
            '<div class="city-wrap">'
            f'<label>Birth Place <span class="muted" style="font-weight:500">({len(WORLD_CITIES)} cities + aliases)</span></label>'
            '<div class="city-input-row">'
            f'<input id="placeIn" name="place" autocomplete="off" value="{_esc(chart.place)}" placeholder="Type Morbi, Ahmedabad, Bombay, New York..." required>'
            '<button type="button" id="cityClearBtn" class="icon-btn" title="Clear &amp; show all cities">&times;</button>'
            '<button type="button" id="cityToggleBtn" class="icon-btn" title="Browse all cities">&#9662;</button>'
            '</div>'
            '<div id="cityDropdown" class="city-dd"></div>'
            '</div>'
            '<div style="display:flex;align-items:flex-end">'
            '<button type="submit" class="btn full-btn">Calculate Chart</button>'
            '</div>'
            '</div>'
            '<div class="city-bar">'
            '<div class="city-select-box">'
            f'<select id="cityQuickSelect" aria-label="Browse all world cities">{"".join(city_select_opts)}</select>'
            '</div>'
            f'<div class="quick-pills"><span class="muted" style="font-size:11px;font-weight:700;text-transform:uppercase">Quick Pick:</span> {quick_pills}</div>'
            '</div>'
            '<details class="adv-settings">'
            f'<summary>Coordinates, Timezone &amp; Calculation Settings <span class="mono muted">({chart.latitude:.5f}, {chart.longitude:.5f} &bull; {_esc(chart.tz_name or "Custom")} &bull; {chart.ayanamsa_mode.title()})</span></summary>'
            '<div class="form-adv">'
            f'<div><label>Latitude (+N/-S)</label><input id="latIn" name="lat" type="number" step="0.00001" min="-90" max="90" value="{chart.latitude}" required></div>'
            f'<div><label>Longitude (+E/-W)</label><input id="lonIn" name="lon" type="number" step="0.00001" min="-180" max="180" value="{chart.longitude}" required></div>'
            f'<div><label>IANA Timezone</label><input id="tzNameIn" name="tzName" value="{_esc(chart.tz_name or "Asia/Kolkata")}" placeholder="Asia/Kolkata"></div>'
            f'<div><label>UTC Override (optional)</label><input id="tzOvIn" name="tzOverride" value="{_esc(chart.tz_override)}" placeholder="e.g. 5.5 or -4"></div>'
            f'<div><label>Ayanamsa</label><select name="ayanamsa">'
            f'<option value="lahiri"{sel_lah}>Lahiri (Chitrapaksha)</option>'
            f'<option value="raman"{sel_ram}>B.V. Raman</option>'
            f'<option value="kp"{sel_kp}>Krishnamurti (KP)</option>'
            f'<option value="fagan_bradley"{sel_fb}>Fagan-Bradley</option></select></div>'
            f'<div><label>Lunar Nodes</label><select name="trueNode">'
            f'<option value="0"{sel_mean}>Mean Nodes (Parasari)</option>'
            f'<option value="1"{sel_true}>True Nodes</option></select></div>'
            f'<div><label>Chart Style</label><select name="style">'
            f'<option value="north"{sel_n}>North Indian (Diamond)</option>'
            f'<option value="south"{sel_s}>South Indian (Square)</option></select></div>'
            '</div></details>'
            '</form>'
        )

    lon_tp = d["longevity"]["three_pairs"]
    func = d["interpretations"]["functional_nature"]
    tz_disp = f"{meta['tz_name']} (UTC{meta['tz_offset']:+.2f})" if meta.get("tz_name") else f"UTC{meta['tz_offset']:+.2f}"

    css = (
        ":root{--bg:#f7f3ec;--card:#ffffff;--ink:#1e293b;--muted:#64748b;--accent:#b45309;--accent-dark:#78350f;--accent-soft:#fffbeb;--border:#e6dfd3;}"
        "*{box-sizing:border-box;}"
        "body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--ink);line-height:1.5;}"
        "header{background:linear-gradient(135deg,#5c2408 0%,#9a3412 52%,#b45309 100%);color:#fff;padding:16px 24px;box-shadow:0 2px 10px rgba(0,0,0,0.12);}"
        ".hdr-inner{max-width:1280px;margin:0 auto;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;}"
        "header h1{margin:0;font-size:20px;letter-spacing:0.2px;display:flex;align-items:center;gap:8px;}"
        "header p{margin:3px 0 0;opacity:0.88;font-size:12.5px;}"
        ".hdr-actions{display:flex;flex-wrap:wrap;gap:8px;}"
        ".hdr-btn{background:rgba(255,255,255,0.14);color:#fff;border:1px solid rgba(255,255,255,0.28);border-radius:7px;padding:7px 12px;font-size:12.5px;font-weight:600;text-decoration:none;cursor:pointer;transition:background 0.15s;}"
        ".hdr-btn:hover{background:rgba(255,255,255,0.24);}"
        ".hdr-btn.primary{background:#fef3c7;color:#78350f;border-color:#fde68a;}"
        ".hdr-btn.primary:hover{background:#fde68a;}"
        ".container{max-width:1280px;margin:0 auto;padding:18px 20px 40px;}"
        ".card{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:18px;margin-bottom:16px;box-shadow:0 1px 4px rgba(15,23,42,0.04);}"
        ".birth-form{padding:14px 16px;}"
        ".form-top{display:grid;grid-template-columns:1.1fr 0.7fr 1fr 1fr 2fr 0.9fr;gap:10px;align-items:end;}"
        "@media(max-width:1020px){.form-top{grid-template-columns:repeat(3,1fr);} .city-wrap{grid-column:span 2;}}"
        "@media(max-width:640px){.form-top{grid-template-columns:1fr 1fr;} .city-wrap{grid-column:span 2;}}"
        ".city-wrap{position:relative;}"
        ".city-input-row{display:flex;gap:0;}"
        ".city-input-row input{border-top-right-radius:0;border-bottom-right-radius:0;border-right:none;}"
        ".icon-btn{background:#faf5ec;border:1px solid #cbd5e1;color:#475569;padding:0 9px;cursor:pointer;font-size:14px;font-weight:700;}"
        ".icon-btn:last-child{border-top-right-radius:7px;border-bottom-right-radius:7px;border-left:none;}"
        ".icon-btn:hover{background:#fef3c7;color:#78350f;}"
        ".city-dd{position:absolute;top:100%;left:0;right:0;z-index:80;background:#fff;border:1px solid #b45309;border-radius:8px;max-height:280px;overflow-y:auto;box-shadow:0 12px 28px rgba(15,23,42,0.16);display:none;margin-top:3px;}"
        ".city-item{padding:8px 11px;cursor:pointer;font-size:13px;border-bottom:1px solid #f1f5f9;}"
        ".city-item:hover,.city-item.active{background:#fef3c7;}"
        ".city-sub{font-size:11px;color:var(--muted);}"
        ".city-bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:10px;padding-top:10px;border-top:1px dashed var(--border);}"
        ".city-select-box{min-width:250px;flex:0 1 320px;}"
        ".city-select-box select{padding:6px 8px;font-size:12.5px;background:#fffdf7;}"
        ".quick-pills{display:flex;flex-wrap:wrap;gap:6px;align-items:center;flex:1;}"
        ".city-pill{background:#faf5ec;border:1px solid #e2d5bf;color:#78350f;border-radius:999px;padding:4px 10px;font-size:12px;font-weight:600;cursor:pointer;}"
        ".city-pill:hover{background:#fef3c7;border-color:#b45309;}"
        ".adv-settings{margin-top:10px;border:none;padding:0;background:transparent;}"
        ".adv-settings summary{font-size:12.5px;font-weight:600;color:#78350f;cursor:pointer;user-select:none;}"
        ".form-adv{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:10px;margin-top:10px;padding-top:10px;border-top:1px solid #f1ece4;}"
        "label{display:block;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:0.3px;color:var(--muted);margin-bottom:4px;}"
        "input,select{width:100%;padding:8px 10px;border:1px solid #cbd5e1;border-radius:7px;font-size:13px;background:#fff;color:var(--ink);}"
        "input:focus,select:focus{outline:none;border-color:#b45309;box-shadow:0 0 0 2px rgba(180,83,9,0.15);}"
        ".btn{background:var(--accent);color:#fff;border:none;border-radius:7px;padding:9px 14px;font-weight:700;font-size:13px;cursor:pointer;text-decoration:none;display:inline-block;text-align:center;}"
        ".btn:hover{background:#92400e;}"
        ".full-btn{width:100%;}"
        ".summary-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-bottom:14px;}"
        "@media(max-width:960px){.summary-grid{grid-template-columns:repeat(auto-fill,minmax(200px,1fr));}}"
        ".stat{background:linear-gradient(180deg,#fffdf7,#fff7e6);border:1px solid #f3d9a4;border-radius:10px;padding:11px 13px;}"
        ".stat .k{font-size:10.5px;color:#92400e;text-transform:uppercase;letter-spacing:0.4px;font-weight:700;}"
        ".stat .v{font-size:15.5px;font-weight:800;margin-top:2px;color:#1e293b;}"
        ".stat .s{font-size:11.5px;color:var(--muted);margin-top:2px;}"
        ".tabs{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px;background:#fff;padding:8px;border:1px solid var(--border);border-radius:10px;}"
        ".tab-btn{background:transparent;border:1px solid transparent;border-radius:7px;padding:7px 13px;font-size:13px;font-weight:600;color:#475569;cursor:pointer;}"
        ".tab-btn:hover{background:#faf5ec;color:#78350f;}"
        ".tab-btn.active{background:var(--accent);color:#fff;}"
        ".tab-pane{display:none;} .tab-pane.active{display:block;}"
        ".charts-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-bottom:18px;}"
        "@media(max-width:900px){.charts-grid{grid-template-columns:1fr;}}"
        ".chart-box{background:#fffdf9;border:1px solid #eadbc3;border-radius:10px;padding:12px;text-align:center;}"
        ".varga-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(265px,1fr));gap:14px;}"
        ".varga-card{background:#fffdf9;border:1px solid var(--border);border-radius:10px;padding:10px;text-align:center;}"
        ".varga-cap{font-size:12.5px;margin-top:6px;color:#78350f;}"
        "h3{margin:0 0 10px;font-size:15.5px;color:#78350f;}"
        ".mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:12.5px;}"
        "table{width:100%;border-collapse:collapse;font-size:13px;margin-top:4px;}"
        "th,td{border-bottom:1px solid var(--border);padding:8px 9px;text-align:left;vertical-align:middle;}"
        "th{background:#faf5ec;font-size:11px;text-transform:uppercase;letter-spacing:0.3px;color:#78350f;}"
        "tbody tr:hover{background:#fffdf7;}"
        ".highlight-row{background:#fef3c7 !important;}"
        ".house-pill{display:inline-block;background:#f1f5f9;color:#334155;font-weight:700;font-size:11.5px;padding:2px 7px;border-radius:6px;}"
        ".badge{display:inline-block;padding:2px 8px;border-radius:999px;font-size:11px;font-weight:700;white-space:nowrap;}"
        ".badge.ok{background:#dcfce7;color:#166534;}"
        ".badge.teal{background:#ccfbf1;color:#115e59;}"
        ".badge.warn{background:#fef3c7;color:#92400e;}"
        ".badge.danger{background:#fee2e2;color:#991b1b;}"
        ".badge.info{background:#dbeafe;color:#1e40af;}"
        ".badge.indigo{background:#e0e7ff;color:#3730a3;}"
        ".badge.neutral{background:#f1f5f9;color:#475569;}"
        ".bar-wrap{width:110px;height:7px;background:#e2e8f0;border-radius:999px;overflow:hidden;}"
        ".bar-fill{height:100%;border-radius:999px;}"
        ".bar-ok{background:#16a34a;} .bar-warn{background:#d97706;}"
        ".bav-hi{background:#ecfdf5;font-weight:700;color:#166534;} .bav-lo{color:#94a3b8;}"
        ".sav-row td{border-top:2px solid #b45309;background:#fffbeb;}"
        ".sav-high{background:#dcfce7 !important;color:#166534 !important;}"
        ".sav-mid{background:#fef9c3 !important;color:#854d0e !important;}"
        ".sav-low{background:#fee2e2 !important;color:#991b1b !important;}"
        ".sav-chips{display:grid;grid-template-columns:repeat(12,1fr);gap:6px;margin-bottom:14px;}"
        "@media(max-width:760px){.sav-chips{grid-template-columns:repeat(6,1fr);}}"
        ".sav-chip{border-radius:8px;padding:7px 4px;text-align:center;border:1px solid rgba(0,0,0,0.06);}"
        ".sav-chip .k{font-size:10px;font-weight:700;opacity:0.8;} .sav-chip .v{font-size:15px;font-weight:800;}"
        ".item-card{border:1px solid var(--border);border-radius:9px;padding:12px 14px;margin-bottom:10px;background:#fff;}"
        ".item-head{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;}"
        ".muted{color:var(--muted);}"
        "details{border:1px solid var(--border);border-radius:8px;padding:9px 12px;margin-bottom:8px;background:#fff;}"
        "summary{cursor:pointer;font-size:13.5px;}"
        ".two-col{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px;}"
        ".dasa-banner{background:linear-gradient(90deg,#fffbeb,#fef3c7);border:1px solid #f59e0b;border-radius:10px;padding:13px 16px;margin-bottom:16px;}"
        ".yogas-strip{display:flex;flex-wrap:wrap;align-items:center;gap:4px;margin-top:14px;padding-top:12px;border-top:1px solid var(--border);}"
        "@media print{.birth-form,.hdr-actions,.tabs{display:none !important;} .tab-pane{display:block !important;}}"
    )

    js = (
        f"const WORLD_CITIES={cities_js_blob};"
        "function escHtml(s){return String(s).replace(/[&<>\"']/g,function(m){return({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',\"'\":'&#39;'}[m]);});}"
        "function openTab(evt,id){"
        "document.querySelectorAll('.tab-pane').forEach(function(el){el.classList.remove('active');});"
        "document.querySelectorAll('.tab-btn').forEach(function(el){el.classList.remove('active');});"
        "var pane=document.getElementById(id);if(pane)pane.classList.add('active');"
        "if(evt&&evt.currentTarget)evt.currentTarget.classList.add('active');}"
        "function filterVargas(q){"
        "var s=(q||'').trim().toLowerCase();"
        "document.querySelectorAll('.varga-card').forEach(function(el){"
        "el.style.display=(!s||el.dataset.varga.indexOf(s)!==-1)?'':'none';});}"
        "var selectCityByIdx=function(){};"
        "(function(){"
        "var inp=document.getElementById('placeIn'),dd=document.getElementById('cityDropdown'),form=document.getElementById('birthForm');"
        "var latIn=document.getElementById('latIn'),lonIn=document.getElementById('lonIn'),tzNameIn=document.getElementById('tzNameIn'),tzOvIn=document.getElementById('tzOvIn');"
        "var qSel=document.getElementById('cityQuickSelect'),clrBtn=document.getElementById('cityClearBtn'),togBtn=document.getElementById('cityToggleBtn');"
        "if(!inp||!dd)return;"
        "var cityDirty=false,coordsEdited=false,ddOpen=false,activeIdx=-1,curList=[];"
        "function matchCities(q){"
        "var tokens=(q||'').toLowerCase().split(/[\\s,]+/).filter(Boolean);"
        "if(!tokens.length)return WORLD_CITIES.slice(0,40);"
        "return WORLD_CITIES.filter(function(c){"
        "var hay=(c.name+' '+(c.aliases?c.aliases.join(' '):'')).toLowerCase();"
        "return tokens.every(function(t){return hay.indexOf(t)!==-1;});}).slice(0,40);}"
        "function pickCity(c,idx){"
        "inp.value=c.name;latIn.value=c.lat;lonIn.value=c.lon;tzNameIn.value=c.tzName;tzOvIn.value='';"
        "if(qSel&&typeof idx==='number')qSel.value=String(idx);"
        "cityDirty=false;coordsEdited=false;closeDD();}"
        "selectCityByIdx=function(idx){var c=WORLD_CITIES[idx];if(c)pickCity(c,idx);};"
        "function closeDD(){dd.style.display='none';ddOpen=false;activeIdx=-1;}"
        "function renderDD(q,showAll){"
        "curList=showAll?WORLD_CITIES.slice(0,60):matchCities(q);"
        "if(!curList.length){dd.innerHTML='<div class=\"city-item muted\">No matching city — enter custom Lat/Lon below.</div>';dd.style.display='block';ddOpen=true;return;}"
        "dd.innerHTML=curList.map(function(c,pos){"
        "var wi=WORLD_CITIES.indexOf(c);"
        "var al=c.aliases?(' &bull; '+escHtml(c.aliases.join(', '))):'';"
        "return '<div class=\"city-item\" data-wi=\"'+wi+'\" data-pos=\"'+pos+'\"><div><b>'+escHtml(c.name)+'</b></div><div class=\"city-sub\">'+c.lat+', '+c.lon+' &bull; '+escHtml(c.tzName)+al+'</div></div>';"
        "}).join('');"
        "dd.style.display='block';ddOpen=true;activeIdx=-1;"
        "dd.querySelectorAll('.city-item[data-wi]').forEach(function(el){"
        "el.addEventListener('mousedown',function(e){e.preventDefault();var wi=parseInt(this.dataset.wi,10);pickCity(WORLD_CITIES[wi],wi);});});}"
        "if(qSel){qSel.addEventListener('change',function(){if(this.value!==''){var wi=parseInt(this.value,10);pickCity(WORLD_CITIES[wi],wi);}});}"
        "if(clrBtn){clrBtn.addEventListener('click',function(){inp.value='';cityDirty=true;coordsEdited=false;inp.focus();renderDD('',true);});}"
        "if(togBtn){togBtn.addEventListener('click',function(){if(ddOpen){closeDD();}else{inp.focus();renderDD('',true);}});}"
        "latIn.addEventListener('input',function(){coordsEdited=true;});"
        "lonIn.addEventListener('input',function(){coordsEdited=true;});"
        "inp.addEventListener('focus',function(){renderDD(inp.value,false);});"
        "inp.addEventListener('input',function(){cityDirty=true;coordsEdited=false;renderDD(inp.value,false);});"
        "inp.addEventListener('keydown',function(e){"
        "if(!ddOpen||!curList.length)return;"
        "var items=dd.querySelectorAll('.city-item[data-wi]');"
        "if(e.key==='ArrowDown'){e.preventDefault();activeIdx=(activeIdx+1)%items.length;items.forEach(function(el,i){el.classList.toggle('active',i===activeIdx);});items[activeIdx].scrollIntoView({block:'nearest'});}"
        "else if(e.key==='ArrowUp'){e.preventDefault();activeIdx=(activeIdx<=0?items.length-1:activeIdx-1);items.forEach(function(el,i){el.classList.toggle('active',i===activeIdx);});items[activeIdx].scrollIntoView({block:'nearest'});}"
        "else if(e.key==='Enter'&&activeIdx>=0){e.preventDefault();var wi=parseInt(items[activeIdx].dataset.wi,10);pickCity(WORLD_CITIES[wi],wi);}"
        "else if(e.key==='Escape'){closeDD();}});"
        "inp.addEventListener('blur',function(){setTimeout(closeDD,180);});"
        "if(form){form.addEventListener('submit',function(){if(cityDirty&&!coordsEdited){var m=matchCities(inp.value);if(m.length){var wi=WORLD_CITIES.indexOf(m[0]);pickCity(m[0],wi);}}});}"
        "})();"
    )

    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/>'
        '<meta name="viewport" content="width=device-width, initial-scale=1"/>'
        f'<title>Vedic Astrology (Jyotish) — {_esc(chart.name)}</title>'
        f'<style>{css}</style></head><body>'
        '<header><div class="hdr-inner">'
        '<div><h1>Vedic Astrology (Jyotish) Workstation</h1>'
        f'<p>Active Chart: <b>{_esc(meta["name"])} ({_esc(meta["gender"])})</b> &bull; {_esc(meta["birth_datetime"])} &bull; {_esc(meta["place"])} &bull; {_esc(tz_disp)}</p></div>'
        f'{header_actions}'
        '</div></header>'
        f'<div class="container">{form_html}'
        '<div class="summary-grid">'
        f'<div class="stat"><div class="k">Native &amp; Birth</div><div class="v">{_esc(meta["name"])} ({_esc(meta["gender"])})</div><div class="s">{_esc(meta["birth_datetime"])} &bull; {_esc(meta["place"])}</div></div>'
        f'<div class="stat"><div class="k">Lagna (Ascendant)</div><div class="v">{_esc(asc["formatted"])}</div><div class="s">{_esc(asc["sign"])} &bull; {_esc(asc["nakshatra"])} P{asc["pada"]}</div></div>'
        f'<div class="stat"><div class="k">Janma Rasi &amp; Star</div><div class="v">{_esc(d["planets"]["Moon"]["sign"])}</div><div class="s">{_esc(panch["nakshatra"]["name"])} Pada {panch["nakshatra"]["pada"]} (Lord: {_esc(panch["nakshatra"]["lord"])})</div></div>'
        f'<div class="stat"><div class="k">Running Vimshottari</div><div class="v">{_esc(d["running_dasa"]["mahadasa"])} / {_esc(d["running_dasa"]["antardasa"])}</div><div class="s">Ayanamsa: {_esc(meta["ayanamsa_dms"])} ({_esc(meta["ayanamsa_mode"].title())})</div></div>'
        f'<div class="stat"><div class="k">Panchanga</div><div class="v">{_esc(panch["tithi"]["name"])}</div><div class="s">{_esc(panch["vara"]["name"])} &bull; {_esc(panch["yoga"]["name"])} &bull; SR {panch["sunrise"]}</div></div>'
        '</div>'
        '<div class="tabs">'
        '<button type="button" class="tab-btn active" onclick="openTab(event,\'t-overview\')">Charts &amp; Planets</button>'
        '<button type="button" class="tab-btn" onclick="openTab(event,\'t-vargas\')">16 Divisional Charts</button>'
        '<button type="button" class="tab-btn" onclick="openTab(event,\'t-strength\')">Shadbala &amp; Strengths</button>'
        '<button type="button" class="tab-btn" onclick="openTab(event,\'t-ashtaka\')">Ashtakavarga (SAV)</button>'
        '<button type="button" class="tab-btn" onclick="openTab(event,\'t-dasas\')">Dasas (Vimshottari/Yogini/Chara)</button>'
        f'<button type="button" class="tab-btn" onclick="openTab(event,\'t-yogas\')">Yogas &amp; Doshas ({len(d["yogas"])})</button>'
        '<button type="button" class="tab-btn" onclick="openTab(event,\'t-special\')">Special Points &amp; Arudhas</button>'
        '<button type="button" class="tab-btn" onclick="openTab(event,\'t-interp\')">12-House Judgment</button>'
        '</div>'
        f'<div id="t-overview" class="tab-pane active"><div class="card">'
        f'<div class="charts-grid"><div class="chart-box">{svg_d1}</div><div class="chart-box">{svg_d9}</div><div class="chart-box">{svg_d10}</div></div>'
        '<h3>Planetary Positions (Sidereal / Nirayana)</h3><div style="overflow-x:auto"><table>'
        '<thead><tr><th>Planet</th><th>Longitude</th><th>House</th><th>Nakshatra</th><th>Dignity</th><th>Baladi</th><th>Deeptadi</th><th>D-60 Deity</th><th>Flags</th></tr></thead>'
        f'<tbody>{"".join(planet_rows)}</tbody></table></div>'
        f'<div class="yogas-strip"><b style="font-size:12px;color:#78350f;margin-right:6px">Key Yogas:</b> {top_yogas_pills}</div>'
        '</div></div>'
        '<div id="t-vargas" class="tab-pane"><div class="card">'
        '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:12px">'
        '<h3 style="margin:0">Complete Shodashavarga (16 Divisional Charts — BPHS Ch. 6)</h3>'
        '<input type="search" placeholder="Filter varga (e.g. D-9, Navamsa, D-10, D-60)..." oninput="filterVargas(this.value)" style="max-width:290px">'
        f'</div><div class="varga-grid">{"".join(varga_cards)}</div></div></div>'
        '<div id="t-strength" class="tab-pane"><div class="card"><h3>Shadbala (Six-Fold Strength in Virupas &amp; Rupas) &amp; Vimsopaka Bala</h3><div style="overflow-x:auto"><table>'
        '<thead><tr><th>Planet</th><th>Sthana</th><th>Dig</th><th>Kala</th><th>Chesta</th><th>Naisargika</th><th>Drig</th><th>Total Rupas</th><th>Strength Ratio</th><th>Vimsopaka (16)</th></tr></thead>'
        f'<tbody>{"".join(shadbala_rows)}</tbody></table></div></div></div>'
        f'<div id="t-ashtaka" class="tab-pane"><div class="card"><h3>Sarvashtakavarga by House (SAV Total = {d["ashtakavarga"]["sav_total"]})</h3>'
        f'<div class="sav-chips">{sav_house_chips}</div>'
        '<h3>Bhinna Ashtakavarga (BAV), SAV by Sign &amp; Sodhya Pinda</h3><div style="overflow-x:auto"><table>'
        f'<thead><tr><th>Planet</th>{av_hdr}<th>Total</th><th>Sodhya Pinda</th></tr></thead><tbody>{"".join(av_rows)}</tbody></table></div></div></div>'
        f'<div id="t-dasas" class="tab-pane"><div class="card">'
        f'<div class="dasa-banner"><h3 style="margin-bottom:4px">Running Period Analysis</h3><p style="margin:0;font-size:13.5px">{_esc(d["interpretations"]["dasa_reading"])}</p></div>'
        f'<h3>Vimshottari Mahadasa &amp; Antardasa (120 Years)</h3><p class="muted" style="margin-top:0">Birth Balance: <b>{_esc(d["vimshottari"]["birth_balance_lord"])}</b> ({d["vimshottari"]["birth_balance_years"]:.2f} years) &bull; Span: {d["vimshottari"]["span_start"]} to {d["vimshottari"]["span_end"]}</p>{"".join(vim_blocks)}</div>'
        f'<div class="two-col"><div class="card"><h3>Yogini Dasa (36-Year Cycle)</h3><table><thead><tr><th>Yogini</th><th>Lord</th><th>Yrs</th><th>Start</th><th>End</th></tr></thead><tbody>{yogini_rows}</tbody></table></div>'
        f'<div class="card"><h3>Chara Dasa ({_esc(d["chara_dasa"]["direction"])})</h3><table><thead><tr><th>Sign</th><th>Lord</th><th>Yrs</th><th>Start</th><th>End</th></tr></thead><tbody>{chara_rows}</tbody></table></div></div></div>'
        f'<div id="t-yogas" class="tab-pane"><div class="card"><h3>Classical Yogas &amp; Doshas Detected ({len(d["yogas"])})</h3>{"".join(yoga_cards)}</div></div>'
        f'<div id="t-special" class="tab-pane"><div class="card"><h3>Chara Karakas (8-Karaka Parasari Scheme)</h3><div style="overflow-x:auto"><table><thead><tr><th>Code</th><th>Karaka</th><th>Planet</th><th>Sign</th><th>Advancement</th><th>Signification</th></tr></thead><tbody>{karaka_rows}</tbody></table></div></div>'
        f'<div class="two-col"><div class="card"><h3>Arudha Padas (AL, UL, A2-A11)</h3><table><thead><tr><th>Pada</th><th>Source</th><th>Lord</th><th>Sign</th><th>House</th></tr></thead><tbody>{arudha_rows}</tbody></table></div>'
        f'<div class="card"><h3>Special Lagnas</h3><table><thead><tr><th>Point</th><th>Sign</th><th>Longitude</th></tr></thead><tbody>{sl_rows}</tbody></table>'
        f'<h3 style="margin-top:18px">Upagrahas &amp; Kalavelas (Gulika / Mandi)</h3><table><thead><tr><th>Point</th><th>Sign</th><th>Longitude</th></tr></thead><tbody>{up_rows}</tbody></table></div></div></div>'
        f'<div id="t-interp" class="tab-pane"><div class="card"><h3>Ascendant, Functional Nature &amp; Longevity</h3>'
        f'<p style="margin-top:0"><b>{_esc(d["interpretations"]["ascendant_profile"])}</b></p>'
        f'<p style="font-size:13.5px"><b>Functional Benefics:</b> {_esc(", ".join(func["benefics"])) or "None"} &bull; <b>Yogakaraka:</b> {_esc(", ".join(func["yogakaraka"])) or "None"} &bull; <b>Functional Malefics:</b> {_esc(", ".join(func["malefics"])) or "None"} &bull; <b>Marakas:</b> {_esc(", ".join(d["longevity"]["marakas"]["all_marakas"]))}</p>'
        f'<p style="font-size:13.5px;margin-bottom:0"><b>Three-Pairs Longevity:</b> {_esc(lon_tp["compartment"])} ({_esc(lon_tp["range"])}) &bull; <b>Pindayurdaya Estimate:</b> {d["longevity"]["pindayurdaya_estimate"]["total_years"]} yrs</p></div>'
        f'<div class="card"><h3>Systematic 12-House Judgment</h3><div class="two-col">{house_cards}</div></div></div>'
        f'</div><script>{js}</script></body></html>'
    )


def _build_chart_from_params(params: dict):
    dc = DEFAULT_CHART
    name = (params.get("name", [dc["name"]])[0] or dc["name"]).strip()
    gender = (params.get("gender", [dc["gender"]])[0] or dc["gender"]).strip().upper()
    date_s = (params.get("date", [dc["dob"]])[0] or dc["dob"]).strip()
    time_s = (params.get("time", [dc["tob"]])[0] or dc["tob"]).strip()
    if time_s.count(":") == 1:
        time_s += ":00"
    bdt = datetime.datetime.strptime(f"{date_s} {time_s}", "%Y-%m-%d %H:%M:%S")

    place = (params.get("place", [dc["place"]])[0] or dc["place"]).strip()
    matched = find_city(place) if ("lat" not in params or "lon" not in params) else None

    lat = float(params.get("lat", [str(matched["lat"] if matched else dc["lat"])])[0])
    lon = float(params.get("lon", [str(matched["lon"] if matched else dc["lon"])])[0])
    tz_name = (params.get("tzName", [matched["tzName"] if matched else dc["tzName"]])[0] or "").strip()
    if "tzOverride" in params:
        tz_override = (params["tzOverride"][0] or "").strip()
    elif "tz" in params:
        tz_override = (params["tz"][0] or "").strip()
    else:
        tz_override = dc["tzOverride"]
    ayanamsa = (params.get("ayanamsa", ["lahiri"])[0] or "lahiri").strip()
    true_node = (params.get("trueNode", ["0"])[0] or "0").strip().lower() in ("1", "true", "yes")
    style = (params.get("style", ["north"])[0] or "north").strip()

    chart = VedicHoroscope(
        birth_dt=bdt,
        tz_offset=None,
        latitude=lat,
        longitude=lon,
        name=name,
        gender=gender,
        place=place,
        tz_name=tz_name,
        tz_override=tz_override,
        ayanamsa=ayanamsa,
        true_node=true_node,
    )
    return chart, style


class VedicHandler(BaseHTTPRequestHandler):
    def _send_nocache(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        params = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
        params = {k: v for k, v in params.items() if k == "tzOverride" or (v and v[0].strip() != "")}
        try:
            if parsed.path == "/api/cities":
                q = params.get("q", [""])[0]
                payload = json.dumps(search_cities(q, limit=len(WORLD_CITIES)), ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_nocache()
                self.end_headers()
                self.wfile.write(payload)
                return

            chart, style = _build_chart_from_params(params)
            if parsed.path == "/api/chart":
                payload = chart.to_json().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_nocache()
                self.end_headers()
                self.wfile.write(payload)
            elif parsed.path == "/export/html":
                page = render_html_report(chart, chart_style=style, embed_form=False).encode("utf-8")
                safe_fn = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in chart.name).strip("_") or "horoscope"
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Disposition", f'attachment; filename="{safe_fn}_jyotish_report.html"')
                self._send_nocache()
                self.end_headers()
                self.wfile.write(page)
            else:
                page = render_html_report(chart, chart_style=style, embed_form=True).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self._send_nocache()
                self.end_headers()
                self.wfile.write(page)
        except Exception as exc:
            err = (
                "<!DOCTYPE html><html><body style='font-family:system-ui;padding:24px'>"
                "<h2>Error calculating chart</h2>"
                f"<pre style='background:#fee2e2;padding:12px;border-radius:8px'>{html.escape(str(exc))}</pre>"
                "<p><a href='/'>Return to Dishant (Default Chart)</a></p></body></html>"
            ).encode("utf-8")
            self.send_response(400)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self._send_nocache()
            self.end_headers()
            self.wfile.write(err)

    def log_message(self, fmt, *args):
        print(f"[WebApp] {self.address_string()} - {fmt % args}")


def run_server(host: str = "127.0.0.1", port: int = 8080, open_browser: bool = False):
    server = ReusableHTTPServer((host, port), VedicHandler)
    url = f"http://{host}:{port}"
    print(f"Vedic Astrology Web App running at {url}")
    print(f"Default Chart: {DEFAULT_CHART['name']} ({DEFAULT_CHART['gender']}, {DEFAULT_CHART['dob']} {DEFAULT_CHART['tob']}, {DEFAULT_CHART['place']})")
    print(f"Loaded {len(WORLD_CITIES)} world cities ([0]={WORLD_CITIES[0]['name']}, [1]={WORLD_CITIES[1]['name']}).")
    print("Press Ctrl+C to stop.")
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Run the pure-Python Vedic Astrology Web UI")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--open", action="store_true", help="Automatically open the UI in your default browser")
    args = ap.parse_args()
    run_server(args.host, args.port, open_browser=args.open)
