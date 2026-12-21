"""
Zero-Dependency Pure-Python Web Application for Vedic Astrology (Jyotish).
Run with:
    python web_app.py
Then open http://127.0.0.1:8080 in your browser.
"""

import datetime
import html
import json
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler

from vedic_astro import (
    VedicHoroscope, WORLD_CITIES, DEFAULT_CHART,
    find_city, search_cities, SIGNS, PLANETS_9, PLANETS_7,
)
from vedic_astro.vargas import SHODASHAVARGA_KEYS


def _esc(val) -> str:
    return html.escape(str(val))


def render_html_report(chart: VedicHoroscope, chart_style: str = "north", embed_form: bool = False) -> str:
    """Render a complete, self-contained HTML page (used by both Web UI and HTML export)."""
    d = chart.to_dict()
    meta = d["meta"]
    panch = d["panchanga"]
    asc = d["ascendant"]

    svg_d1 = chart.get_svg_chart("D-1", chart_style, size=340)
    svg_d9 = chart.get_svg_chart("D-9", chart_style, size=340)
    svg_d10 = chart.get_svg_chart("D-10", chart_style, size=340)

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
            flags.append('<span class="badge ok">Vargottama</span>')
        planet_rows.append(
            f"<tr><td><b>{pl}</b></td><td>{_esc(pd['formatted'])}</td><td>H{pd['house']}</td>"
            f"<td>{_esc(pd['nakshatra'])} (P{pd['pada']})</td><td>{_esc(pd['dignity'])}</td>"
            f"<td>{_esc(av['baladi'])}</td><td>{_esc(pd['shashtiamsa']['deity'])}</td>"
            f"<td>{' '.join(flags) or '—'}</td></tr>"
        )

    varga_cards = []
    for vk in SHODASHAVARGA_KEYS:
        vc = d["vargas"][vk]
        v_svg = chart.get_svg_chart(vk, chart_style, size=270)
        varga_cards.append(
            f'<div class="varga-card">{v_svg}<div class="muted" style="font-size:12px;margin-top:4px">{_esc(vc["purpose"])}</div></div>'
        )

    shadbala_rows = []
    for pl in PLANETS_7:
        sb = d["shadbala"][pl]
        vim = d["vimsopaka"][pl]
        status = '<span class="badge ok">Strong</span>' if sb["is_strong"] else '<span class="badge warn">Below Min</span>'
        shadbala_rows.append(
            f"<tr><td><b>{pl}</b></td><td>{sb['sthana_bala']}</td><td>{sb['dig_bala']}</td>"
            f"<td>{sb['kala_bala']}</td><td>{sb['chesta_bala']}</td><td>{sb['naisargika_bala']}</td>"
            f"<td>{sb['drig_bala']}</td><td><b>{sb['total_rupas']}</b> / {sb['required_rupas']}</td>"
            f"<td>{sb['strength_ratio']}x {status}</td><td>{vim['shodasavarga']}/20</td></tr>"
        )

    av_hdr = "".join(f"<th>{s[:3]}</th>" for s in SIGNS)
    av_rows = []
    for pl in PLANETS_7:
        vals = d["ashtakavarga"]["bav"][pl]
        cells = "".join(f"<td>{v}</td>" for v in vals)
        pinda = d["ashtakavarga"]["pindas"][pl]["sodhya_pinda"]
        av_rows.append(f"<tr><td><b>{pl}</b></td>{cells}<td><b>{sum(vals)}</b></td><td>{pinda}</td></tr>")
    sav_cells = "".join(f"<td><b>{v}</b></td>" for v in d["ashtakavarga"]["sav_by_sign"])
    av_rows.append(f'<tr class="highlight-row"><td><b>SAV</b></td>{sav_cells}<td><b>{d["ashtakavarga"]["sav_total"]}</b></td><td>—</td></tr>')

    yoga_cards = []
    for y in d["yogas"]:
        cls = "ok" if y["nature"] == "Benefic" else ("danger" if y["nature"] == "Challenging" else "info")
        yoga_cards.append(
            f'<div class="item-card"><div class="item-head"><b>{_esc(y["name"])}</b> '
            f'<span class="badge {cls}">{_esc(y["category"])}</span></div>'
            f'<div class="muted" style="font-size:12px">Planets: {_esc(", ".join(y["planets"]))}</div>'
            f'<p style="margin:6px 0 0">{_esc(y["description"])}</p></div>'
        )
    kd = d["kuja_dosha"]
    kd_canc = f"<br><small>Cancellations: {_esc('; '.join(kd['cancellations']))}</small>" if kd["cancellations"] else ""
    yoga_cards.append(
        f'<div class="item-card"><div class="item-head"><b>Kuja Dosha (Manglik Check)</b> '
        f'<span class="badge info">{_esc(kd["verdict"])}</span></div>'
        f'<p style="margin:6px 0 0">Mars is in House {kd["mars_house_from_lagna"]} from Lagna, '
        f'House {kd["mars_house_from_moon"]} from Moon, House {kd["mars_house_from_venus"]} from Venus.{kd_canc}</p></div>'
    )

    vim_blocks = []
    run_md = d["running_dasa"].get("mahadasa")
    run_ad = d["running_dasa"].get("antardasa")
    for md in d["vimshottari"]["mahadasas"]:
        is_curr = (md["lord"] == run_md)
        open_attr = " open" if is_curr else ""
        curr_tag = ' <span class="badge ok">Running</span>' if is_curr else ""
        ad_rows = []
        for ad in md["antardasas"]:
            ad_cls = ' class="highlight-row"' if (is_curr and ad["lord"] == run_ad) else ""
            ad_rows.append(
                f"<tr{ad_cls}><td>{md['lord']} - <b>{ad['lord']}</b></td><td>{ad['start']}</td><td>{ad['end']}</td><td>{ad['years']:.2f} yrs</td></tr>"
            )
        vim_blocks.append(
            f'<details{open_attr}><summary><b>{md["lord"]} Mahadasa</b> ({md["start"]} to {md["end"]}, {md["full_years"]}y){curr_tag}</summary>'
            f'<table><thead><tr><th>Sub-Period</th><th>Start</th><th>End</th><th>Duration</th></tr></thead><tbody>{"".join(ad_rows)}</tbody></table></details>'
        )

    yogini_rows = "".join(
        f"<tr><td><b>{p['yogini']}</b></td><td>{p['lord']}</td><td>{p['years']}y</td><td>{p['start']}</td><td>{p['end']}</td></tr>"
        for p in d["yogini_dasa"]["periods"][:16]
    )
    chara_rows = "".join(
        f"<tr><td><b>{p['sign']}</b></td><td>{p['lord']}</td><td>{p['years']}y</td><td>{p['start']}</td><td>{p['end']}</td></tr>"
        for p in d["chara_dasa"]["periods"]
    )
    karaka_rows = "".join(
        f"<tr><td><b>{ck['code']}</b></td><td>{ck['name']}</td><td><b>{ck['planet']}</b></td><td>{ck['sign']}</td><td>{ck['advancement_deg']:.2f}&deg;</td><td>{_esc(ck['meaning'])}</td></tr>"
        for ck in d["chara_karakas"]
    )
    arudha_rows = "".join(
        f"<tr><td><b>{code}</b></td><td>House {ap['house']}</td><td>{ap['lord']}</td><td><b>{ap['sign']}</b></td><td>H{ap['house_from_lagna']}</td></tr>"
        for code, ap in d["arudha_padas"].items()
    )
    sl_rows = "".join(
        f"<tr><td><b>{k}</b></td><td>{v['sign']}</td><td>{v['longitude']:.2f}&deg;</td></tr>"
        for k, v in d["special_lagnas"].items()
    )
    up_rows = "".join(
        f"<tr><td><b>{k}</b></td><td>{SIGNS[v['sign_index']]}</td><td>{v['longitude']:.2f}&deg;</td></tr>"
        for k, v in {**d["upagrahas"], **d["kalavelas"]}.items()
    )
    house_cards = "".join(
        f'<div class="item-card"><div class="item-head"><b>House {hj["house"]}: {_esc(hj["bhava_name"])} ({_esc(hj["sign"])})</b> '
        f'<span class="badge info">SAV: {hj["sav_bindus"]}</span></div>'
        f'<div class="muted" style="font-size:12px">{_esc(hj["significations"])}</div>'
        f'<p style="margin:6px 0 0">{_esc(hj["summary"])}</p></div>'
        for hj in d["interpretations"]["house_judgments"]
    )

    form_html = ""
    cities_js_blob = "[]"
    if embed_form:
        bdt = chart.birth_dt
        qs = urllib.parse.urlencode({
            "name": chart.name, "gender": chart.gender,
            "date": bdt.strftime("%Y-%m-%d"), "time": bdt.strftime("%H:%M:%S"),
            "lat": chart.latitude, "lon": chart.longitude,
            "tzName": chart.tz_name, "tzOverride": chart.tz_override,
            "place": chart.place, "ayanamsa": chart.ayanamsa_mode,
        })
        sel_m = " selected" if chart.gender == "M" else ""
        sel_f = " selected" if chart.gender == "F" else ""
        sel_o = " selected" if chart.gender not in ("M", "F") else ""
        sel_lah = " selected" if chart.ayanamsa_mode == "lahiri" else ""
        sel_ram = " selected" if chart.ayanamsa_mode == "raman" else ""
        sel_kp = " selected" if chart.ayanamsa_mode == "kp" else ""
        sel_n = " selected" if chart_style == "north" else ""
        sel_s = " selected" if chart_style == "south" else ""
        cities_js_blob = json.dumps(WORLD_CITIES, ensure_ascii=False).replace("</", "<\\/")

        form_html = (
            '<form method="GET" action="/" class="card form-grid">'
            f'<div><label>Name</label><input name="name" value="{_esc(chart.name)}" required></div>'
            f'<div><label>Gender</label><select name="gender">'
            f'<option value="M"{sel_m}>Male (M)</option>'
            f'<option value="F"{sel_f}>Female (F)</option>'
            f'<option value="O"{sel_o}>Other (O)</option></select></div>'
            f'<div><label>Birth Date</label><input type="date" name="date" value="{bdt.strftime("%Y-%m-%d")}" required></div>'
            f'<div><label>Birth Time (24h)</label><input type="time" step="1" name="time" value="{bdt.strftime("%H:%M:%S")}" required></div>'
            f'<div class="city-wrap"><label>Birth Place (Search {len(WORLD_CITIES)} Cities &amp; Aliases)</label>'
            f'<input id="placeIn" name="place" autocomplete="off" value="{_esc(chart.place)}" placeholder="Search Morbi, Ahmedabad, Bombay..." required>'
            '<div id="cityDropdown" class="city-dd"></div></div>'
            f'<div><label>Latitude (+N/-S)</label><input id="latIn" name="lat" type="number" step="0.00001" value="{chart.latitude}" required></div>'
            f'<div><label>Longitude (+E/-W)</label><input id="lonIn" name="lon" type="number" step="0.00001" value="{chart.longitude}" required></div>'
            f'<div><label>Timezone (IANA)</label><input id="tzNameIn" name="tzName" value="{_esc(chart.tz_name or "Asia/Kolkata")}" placeholder="Asia/Kolkata"></div>'
            f'<div><label>UTC Override (opt)</label><input id="tzOvIn" name="tzOverride" value="{_esc(chart.tz_override)}" placeholder="e.g. 5.5 or -4"></div>'
            f'<div><label>Ayanamsa</label><select name="ayanamsa">'
            f'<option value="lahiri"{sel_lah}>Lahiri (Chitrapaksha)</option>'
            f'<option value="raman"{sel_ram}>B.V. Raman</option>'
            f'<option value="kp"{sel_kp}>Krishnamurti (KP)</option></select></div>'
            f'<div><label>Chart Style</label><select name="style">'
            f'<option value="north"{sel_n}>North Indian (Diamond)</option>'
            f'<option value="south"{sel_s}>South Indian (Square)</option></select></div>'
            f'<div style="display:flex;align-items:flex-end;gap:8px">'
            f'<button type="submit" class="btn">Calculate Chart</button>'
            f'<a class="btn secondary" href="/api/chart?{qs}" target="_blank">JSON</a></div>'
            '</form>'
        )

    lon_tp = d["longevity"]["three_pairs"]
    func = d["interpretations"]["functional_nature"]
    tz_disp = f"{meta['tz_name']} (UTC{meta['tz_offset']:+.2f})" if meta.get("tz_name") else f"UTC{meta['tz_offset']:+.2f}"

    css = (
        ":root{--bg:#faf7f2;--card:#ffffff;--ink:#1e293b;--muted:#64748b;--accent:#b45309;--border:#e7e0d4;}"
        "*{box-sizing:border-box;}"
        "body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--ink);line-height:1.5;}"
        "header{background:linear-gradient(135deg,#78350f,#b45309);color:#fff;padding:20px 24px;}"
        "header h1{margin:0;font-size:22px;} header p{margin:4px 0 0;opacity:0.9;font-size:13px;}"
        ".container{max-width:1240px;margin:0 auto;padding:20px;}"
        ".card{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:18px;margin-bottom:18px;box-shadow:0 1px 3px rgba(0,0,0,0.04);}"
        ".form-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(175px,1fr));gap:12px;}"
        ".city-wrap{position:relative;grid-column:span 2;}"
        "@media(max-width:600px){.city-wrap{grid-column:span 1;}}"
        ".city-dd{position:absolute;top:100%;left:0;right:0;z-index:50;background:#fff;border:1px solid #cbd5e1;border-radius:6px;max-height:240px;overflow-y:auto;box-shadow:0 8px 20px rgba(0,0,0,0.12);display:none;}"
        ".city-item{padding:7px 10px;cursor:pointer;font-size:13px;border-bottom:1px solid #f1f5f9;}"
        ".city-item:hover{background:#fef3c7;}"
        ".city-sub{font-size:11px;color:var(--muted);}"
        "label{display:block;font-size:11px;font-weight:700;text-transform:uppercase;color:var(--muted);margin-bottom:4px;}"
        "input,select{width:100%;padding:8px 10px;border:1px solid #cbd5e1;border-radius:6px;font-size:13px;}"
        ".btn{background:var(--accent);color:#fff;border:none;border-radius:6px;padding:9px 14px;font-weight:600;font-size:13px;cursor:pointer;text-decoration:none;display:inline-block;}"
        ".btn.secondary{background:#475569;}"
        ".tabs{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px;border-bottom:2px solid var(--border);padding-bottom:8px;}"
        ".tab-btn{background:#fff;border:1px solid var(--border);border-radius:6px;padding:7px 13px;font-size:13px;font-weight:600;color:var(--ink);cursor:pointer;}"
        ".tab-btn.active{background:var(--accent);color:#fff;border-color:var(--accent);}"
        ".tab-pane{display:none;} .tab-pane.active{display:block;}"
        ".charts-row{display:flex;flex-wrap:wrap;gap:18px;justify-content:center;margin-bottom:16px;}"
        ".varga-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(285px,1fr));gap:14px;}"
        ".varga-card{background:#fff;border:1px solid var(--border);border-radius:8px;padding:10px;text-align:center;}"
        ".summary-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(215px,1fr));gap:12px;margin-bottom:14px;}"
        ".stat{background:#fffbeb;border:1px solid #fde68a;border-radius:8px;padding:10px 12px;}"
        ".stat .k{font-size:11px;color:#92400e;text-transform:uppercase;font-weight:700;}"
        ".stat .v{font-size:15px;font-weight:700;margin-top:2px;}"
        "table{width:100%;border-collapse:collapse;font-size:13px;margin-top:8px;}"
        "th,td{border-bottom:1px solid var(--border);padding:8px 9px;text-align:left;}"
        "th{background:#faf5ec;font-size:11px;text-transform:uppercase;color:#78350f;}"
        ".highlight-row{background:#fef3c7;}"
        ".badge{display:inline-block;padding:2px 7px;border-radius:12px;font-size:11px;font-weight:600;}"
        ".badge.ok{background:#dcfce7;color:#166534;} .badge.warn{background:#fef3c7;color:#92400e;}"
        ".badge.danger{background:#fee2e2;color:#991b1b;} .badge.info{background:#e0e7ff;color:#3730a3;}"
        ".item-card{border:1px solid var(--border);border-radius:8px;padding:12px 14px;margin-bottom:10px;background:#fff;}"
        ".item-head{display:flex;justify-content:space-between;align-items:center;gap:8px;}"
        ".muted{color:var(--muted);}"
        "details{border:1px solid var(--border);border-radius:8px;padding:8px 12px;margin-bottom:8px;background:#fff;}"
        "summary{cursor:pointer;font-size:14px;}"
        ".two-col{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px;}"
    )

    js = (
        f"const WORLD_CITIES={cities_js_blob};"
        "function openTab(evt,id){"
        "document.querySelectorAll('.tab-pane').forEach(el=>el.classList.remove('active'));"
        "document.querySelectorAll('.tab-btn').forEach(el=>el.classList.remove('active'));"
        "document.getElementById(id).classList.add('active');"
        "evt.currentTarget.classList.add('active');}"
        "(function(){"
        "const inp=document.getElementById('placeIn'),dd=document.getElementById('cityDropdown');"
        "if(!inp||!dd)return;"
        "function renderDD(q){"
        "const s=(q||'').trim().toLowerCase();"
        "let list=!s?WORLD_CITIES.slice(0,25):WORLD_CITIES.filter(c=>c.name.toLowerCase().includes(s)||(c.aliases&&c.aliases.some(a=>a.toLowerCase().includes(s)))).slice(0,25);"
        "if(!list.length){dd.style.display='none';return;}"
        "dd.innerHTML=list.map((c,i)=>{const al=c.aliases?(' &bull; '+c.aliases.join(', ')):'';"
        "return '<div class=\"city-item\" data-idx=\"'+WORLD_CITIES.indexOf(c)+'\"><div><b>'+c.name+'</b></div><div class=\"city-sub\">'+c.lat+', '+c.lon+' &bull; '+c.tzName+al+'</div></div>';}).join('');"
        "dd.style.display='block';"
        "dd.querySelectorAll('.city-item').forEach(el=>el.addEventListener('mousedown',function(e){"
        "e.preventDefault();const c=WORLD_CITIES[parseInt(this.dataset.idx,10)];"
        "inp.value=c.name;document.getElementById('latIn').value=c.lat;"
        "document.getElementById('lonIn').value=c.lon;document.getElementById('tzNameIn').value=c.tzName;"
        "document.getElementById('tzOvIn').value='';dd.style.display='none';}));}"
        "inp.addEventListener('focus',()=>renderDD(inp.value));"
        "inp.addEventListener('input',()=>renderDD(inp.value));"
        "inp.addEventListener('blur',()=>setTimeout(()=>{dd.style.display='none';},150));"
        "})();"
    )

    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/>'
        '<meta name="viewport" content="width=device-width, initial-scale=1"/>'
        f'<title>Vedic Astrology (Jyotish) — {_esc(chart.name)}</title>'
        f'<style>{css}</style></head><body>'
        '<header><h1>Vedic Astrology (Jyotish) — Classical Parasari Engine</h1>'
        '<p>Built from scratch in Pure Python &bull; BPHS, Phaladeepika, Brihat Jataka, B.V. Raman &amp; P.V.R. Narasimha Rao</p></header>'
        f'<div class="container">{form_html}'
        '<div class="summary-grid">'
        f'<div class="stat"><div class="k">Native &amp; Birth</div><div class="v">{_esc(meta["name"])} ({_esc(meta["gender"])})</div><div class="muted" style="font-size:12px">{_esc(meta["birth_datetime"])} &bull; {_esc(meta["place"])}<br>{_esc(tz_disp)}</div></div>'
        f'<div class="stat"><div class="k">Lagna (Ascendant)</div><div class="v">{_esc(asc["formatted"])}</div><div class="muted" style="font-size:12px">{_esc(asc["nakshatra"])} Pada {asc["pada"]}</div></div>'
        f'<div class="stat"><div class="k">Janma Rasi &amp; Nakshatra</div><div class="v">{_esc(d["planets"]["Moon"]["sign"])}</div><div class="muted" style="font-size:12px">{_esc(panch["nakshatra"]["name"])} Pada {panch["nakshatra"]["pada"]}</div></div>'
        f'<div class="stat"><div class="k">Running Vimshottari</div><div class="v">{_esc(d["running_dasa"]["mahadasa"])} / {_esc(d["running_dasa"]["antardasa"])}</div><div class="muted" style="font-size:12px">Ayanamsa: {_esc(meta["ayanamsa_dms"])}</div></div>'
        f'<div class="stat"><div class="k">Panchanga</div><div class="v">{_esc(panch["tithi"]["name"])}</div><div class="muted" style="font-size:12px">{_esc(panch["vara"]["name"])} &bull; Yoga: {_esc(panch["yoga"]["name"])}</div></div>'
        '</div>'
        '<div class="tabs">'
        '<button class="tab-btn active" onclick="openTab(event,\'t-overview\')">Charts &amp; Planets</button>'
        '<button class="tab-btn" onclick="openTab(event,\'t-vargas\')">16 Divisional Charts</button>'
        '<button class="tab-btn" onclick="openTab(event,\'t-strength\')">Shadbala &amp; Strengths</button>'
        '<button class="tab-btn" onclick="openTab(event,\'t-ashtaka\')">Ashtakavarga (SAV)</button>'
        '<button class="tab-btn" onclick="openTab(event,\'t-dasas\')">Dasas (Vimshottari/Yogini/Chara)</button>'
        f'<button class="tab-btn" onclick="openTab(event,\'t-yogas\')">Yogas &amp; Doshas ({len(d["yogas"])})</button>'
        '<button class="tab-btn" onclick="openTab(event,\'t-special\')">Special Points &amp; Arudhas</button>'
        '<button class="tab-btn" onclick="openTab(event,\'t-interp\')">Interpretations</button>'
        '</div>'
        f'<div id="t-overview" class="tab-pane active"><div class="card"><div class="charts-row">{svg_d1}{svg_d9}{svg_d10}</div>'
        '<h3>Planetary Positions (Sidereal / Nirayana)</h3><div style="overflow-x:auto"><table>'
        '<thead><tr><th>Planet</th><th>Longitude</th><th>House</th><th>Nakshatra</th><th>Dignity</th><th>Baladi Avastha</th><th>D-60 Deity</th><th>Flags</th></tr></thead>'
        f'<tbody>{"".join(planet_rows)}</tbody></table></div></div></div>'
        f'<div id="t-vargas" class="tab-pane"><div class="card"><h3>Complete Shodashavarga (16 Divisional Charts — BPHS Ch. 6)</h3><div class="varga-grid">{"".join(varga_cards)}</div></div></div>'
        '<div id="t-strength" class="tab-pane"><div class="card"><h3>Shadbala (Six-Fold Strength in Virupas &amp; Rupas) &amp; Vimsopaka Bala</h3><div style="overflow-x:auto"><table>'
        '<thead><tr><th>Planet</th><th>Sthana</th><th>Dig</th><th>Kala</th><th>Chesta</th><th>Naisargika</th><th>Drig</th><th>Total Rupas</th><th>Ratio</th><th>Vimsopaka (16)</th></tr></thead>'
        f'<tbody>{"".join(shadbala_rows)}</tbody></table></div></div></div>'
        f'<div id="t-ashtaka" class="tab-pane"><div class="card"><h3>Bhinna Ashtakavarga (BAV), Sarvashtakavarga (SAV = {d["ashtakavarga"]["sav_total"]}) &amp; Sodhya Pinda</h3><div style="overflow-x:auto"><table>'
        f'<thead><tr><th>Planet</th>{av_hdr}<th>Total</th><th>Sodhya Pinda</th></tr></thead><tbody>{"".join(av_rows)}</tbody></table></div></div></div>'
        f'<div id="t-dasas" class="tab-pane"><div class="card"><h3>Running Period Analysis</h3><p>{_esc(d["interpretations"]["dasa_reading"])}</p>'
        f'<h3>Vimshottari Mahadasa &amp; Antardasa (120 Years)</h3><p class="muted">Birth Balance: <b>{_esc(d["vimshottari"]["birth_balance_lord"])}</b> ({d["vimshottari"]["birth_balance_years"]:.2f} years)</p>{"".join(vim_blocks)}</div>'
        f'<div class="two-col"><div class="card"><h3>Yogini Dasa (36-Year Cycle)</h3><table><thead><tr><th>Yogini</th><th>Lord</th><th>Yrs</th><th>Start</th><th>End</th></tr></thead><tbody>{yogini_rows}</tbody></table></div>'
        f'<div class="card"><h3>Chara Dasa ({_esc(d["chara_dasa"]["direction"])})</h3><table><thead><tr><th>Sign</th><th>Lord</th><th>Yrs</th><th>Start</th><th>End</th></tr></thead><tbody>{chara_rows}</tbody></table></div></div></div>'
        f'<div id="t-yogas" class="tab-pane"><div class="card"><h3>Classical Yogas &amp; Doshas Detected</h3>{"".join(yoga_cards)}</div></div>'
        f'<div id="t-special" class="tab-pane"><div class="card"><h3>Chara Karakas (8-Karaka Parasari Scheme)</h3><table><thead><tr><th>Code</th><th>Karaka</th><th>Planet</th><th>Sign</th><th>Advancement</th><th>Signification</th></tr></thead><tbody>{karaka_rows}</tbody></table></div>'
        f'<div class="two-col"><div class="card"><h3>Arudha Padas (AL, UL, A2-A11)</h3><table><thead><tr><th>Pada</th><th>Source</th><th>Lord</th><th>Sign</th><th>House</th></tr></thead><tbody>{arudha_rows}</tbody></table></div>'
        f'<div class="card"><h3>Special Lagnas</h3><table><thead><tr><th>Point</th><th>Sign</th><th>Longitude</th></tr></thead><tbody>{sl_rows}</tbody></table>'
        f'<h3 style="margin-top:16px">Upagrahas &amp; Kalavelas (Gulika / Mandi)</h3><table><thead><tr><th>Point</th><th>Sign</th><th>Longitude</th></tr></thead><tbody>{up_rows}</tbody></table></div></div></div>'
        f'<div id="t-interp" class="tab-pane"><div class="card"><h3>Ascendant, Functional Nature &amp; Longevity</h3>'
        f'<p><b>{_esc(d["interpretations"]["ascendant_profile"])}</b></p>'
        f'<p><b>Functional Benefics:</b> {_esc(", ".join(func["benefics"])) or "None"} &bull; <b>Yogakaraka:</b> {_esc(", ".join(func["yogakaraka"])) or "None"} &bull; <b>Functional Malefics:</b> {_esc(", ".join(func["malefics"])) or "None"} &bull; <b>Marakas:</b> {_esc(", ".join(d["longevity"]["marakas"]["all_marakas"]))}</p>'
        f'<p><b>Three-Pairs Longevity Indication:</b> {_esc(lon_tp["compartment"])} ({_esc(lon_tp["range"])}) &bull; <b>Pindayurdaya Estimate:</b> {d["longevity"]["pindayurdaya_estimate"]["total_years"]} yrs</p></div>'
        f'<div class="card"><h3>Systematic 12-House Judgment</h3>{house_cards}</div></div>'
        f'</div><script>{js}</script></body></html>'
    )


def _build_chart_from_params(params: dict):
    dc = DEFAULT_CHART
    name = params.get("name", [dc["name"]])[0] or dc["name"]
    gender = params.get("gender", [dc["gender"]])[0] or dc["gender"]
    date_s = params.get("date", [dc["dob"]])[0] or dc["dob"]
    time_s = params.get("time", [dc["tob"]])[0] or dc["tob"]
    if len(time_s) == 5:
        time_s += ":00"
    bdt = datetime.datetime.strptime(f"{date_s} {time_s}", "%Y-%m-%d %H:%M:%S")

    place = params.get("place", [dc["place"]])[0] or dc["place"]
    matched = find_city(place) if ("lat" not in params or "lon" not in params) else None

    lat = float(params.get("lat", [str(matched["lat"] if matched else dc["lat"])])[0])
    lon = float(params.get("lon", [str(matched["lon"] if matched else dc["lon"])])[0])
    tz_name = params.get("tzName", [matched["tzName"] if matched else dc["tzName"]])[0]
    tz_override = params.get("tzOverride", params.get("tz", [dc["tzOverride"]]))[0]
    ayanamsa = params.get("ayanamsa", ["lahiri"])[0]
    style = params.get("style", ["north"])[0]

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
    )
    return chart, style


class VedicHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        try:
            if parsed.path == "/api/cities":
                q = params.get("q", [""])[0]
                payload = json.dumps(search_cities(q, limit=50), ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(payload)
                return

            chart, style = _build_chart_from_params(params)
            if parsed.path == "/api/chart":
                payload = chart.to_json().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(payload)
            else:
                page = render_html_report(chart, chart_style=style, embed_form=True).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(page)
        except Exception as exc:
            err = f"<h2>Error calculating chart</h2><pre>{html.escape(str(exc))}</pre>".encode("utf-8")
            self.send_response(400)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(err)

    def log_message(self, fmt, *args):
        print(f"[WebApp] {self.address_string()} - {fmt % args}")


def run_server(host: str = "127.0.0.1", port: int = 8080):
    server = HTTPServer((host, port), VedicHandler)
    print(f"Vedic Astrology Web App running at http://{host}:{port}")
    print(f"Default Chart: {DEFAULT_CHART['name']} ({DEFAULT_CHART['dob']} {DEFAULT_CHART['tob']}, {DEFAULT_CHART['place']})")
    print(f"Loaded {len(WORLD_CITIES)} world cities ([0]={WORLD_CITIES[0]['name']}, [1]={WORLD_CITIES[1]['name']}).")
    print("Press Ctrl+C to stop.")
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
    args = ap.parse_args()
    run_server(args.host, args.port)
