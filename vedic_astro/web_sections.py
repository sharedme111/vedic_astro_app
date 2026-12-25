"""
Modular HTML Section Builders for v1.7.0 Web UI Tabs & Panels:
  - Bhava Chalit, Bhava Bala, Ishta/Kashta Phala, Vaiseshikamsa & Lajjitadi Avasthas
  - Pratyantar Dasha accordion, Advanced Dasas (Narayana, Kalachakra, Sudasa, Drigdasa, Shoola, Conditional) & Sudarshana Chakra SVG
  - Transits (Gochara, Vedha, Kaksha, Tara Bala, Latta) & 100-Yr Sade Sati Timeline
  - Varshaphal (Tajaka Solar Return, Muntha, Varsheshwara, Panchavargeeya Bala, 10 Sahams, Tajaka Yogas, Mudda & Patyayini Dasas)
  - Compatibility (Interactive 36-pt Ashtakoota Matcher + Avakhada & Tara Chakra)
  - Remedies (Upaya, Ishta Devata), 144 Bhava-Lord Effects, Daily Muhurta & Birth-Time Rectification Sensitivity
"""

import datetime
import html
from .constants import SIGNS, PLANETS_7, PLANETS_9
from .charts import render_north_indian_svg, render_south_indian_svg


def _esc(v) -> str:
    return html.escape(str(v), quote=True)


def build_strengths_extras_html(d: dict, tip_fn) -> str:
    """Ishta/Kashta Phala, Bhava Chalit + Bhava Bala, Vaiseshikamsa, and Lajjitadi Avasthas."""
    # 1. Ishta / Kashta Phala
    ik_rows = []
    for p in PLANETS_7:
        ik = d["ishta_kashta"][p]
        cls = "ok" if ik["net"] >= 5 else ("danger" if ik["net"] <= -5 else "neutral")
        ik_rows.append(
            f"<tr><td><b>{p}</b></td><td class='mono'>{ik['ishta']:.2f}</td>"
            f"<td class='mono'>{ik['kashta']:.2f}</td><td class='mono'><b>{ik['net']:+.2f}</b></td>"
            f"<td><span class='badge {cls}'>{_esc(ik['tendency'])}</span></td></tr>"
        )

    # 2. Bhava Bala (12 Houses)
    bb_rows = []
    for b in d["bhava_bala"]:
        rk_cls = "ok" if b["rank"] <= 4 else ("warn" if b["rank"] >= 10 else "info")
        bb_rows.append(
            f"<tr><td><span class='house-pill'>H{b['house']}</span></td><td>{_esc(b['sign'])}</td><td>{b['lord']}</td>"
            f"<td class='mono'>{b['bhavadhipati_bala']:.1f}</td><td class='mono'>{b['bhava_digbala']:.1f}</td>"
            f"<td class='mono'>{b['bhava_drishti_bala']:+.1f}</td><td class='mono'>{b.get('bphs_occ_rising_bonus', 0):+.0f}</td><td class='mono'><b>{b['total_rupas']:.2f}R</b> <span class='muted'>({b.get('total_bphs_full_rupas', b['total_rupas']):.2f}R)</span></td>"
            f"<td><span class='badge {rk_cls}'>#{b['rank']}</span></td></tr>"
        )

    # 3. Bhava Chalit Cusps & Shifted Planets
    bc = d["bhava_chalit"]
    shifted_list = bc.get("shifted_planets", [])
    shifted_html = (
        " ".join(f"<span class='badge warn'>{_esc(s['planet'])}: H{s['from_house']} &rarr; H{s['to_house']}</span>" for s in shifted_list)
        if shifted_list else "<span class='badge ok'>No planets shifted from Rasi house</span>"
    )
    bc_rows = "".join(
        f"<tr><td><span class='house-pill'>H{c['house']}</span></td><td class='mono'>{_esc(c['sandhi_formatted'])}</td>"
        f"<td class='mono'><b>{_esc(c['madhya_formatted'])}</b></td></tr>"
        for c in bc["cusps"]
    )

    # 4. Vaiseshikamsa (Varga Bheda) & Lajjitadi Avasthas
    vb_rows = []
    for p in PLANETS_9:
        v = d["vaiseshikamsa"][p]
        laj = ", ".join(d["lajjitadi_avasthas"].get(p, ["—"]))
        vb_rows.append(
            f"<tr><td><b>{p}</b></td>"
            f"<td>{v['shadvarga']['count']} ({_esc(v['shadvarga']['title'])})</td>"
            f"<td>{v['saptavarga']['count']} ({_esc(v['saptavarga']['title'])})</td>"
            f"<td>{v['dasavarga']['count']} ({_esc(v['dasavarga']['title'])})</td>"
            f"<td>{v['shodasavarga']['count']} ({_esc(v['shodasavarga']['title'])})</td>"
            f"<td>{_esc(laj)}</td></tr>"
        )

    return (
        '<div class="two-col">'
        f'<div class="card"><h3>{tip_fn("Ishta & Kashta Phala (BPHS Ch. 28)", "ishta_kashta")}</h3>'
        '<div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Ishta (V)</th><th>Kashta (V)</th><th>Net</th><th>Tendency</th></tr></thead>'
        f'<tbody>{"".join(ik_rows)}</tbody></table></div></div>'
        f'<div class="card"><h3>{tip_fn("Bhava Chalit", "bhava_chalit")} ({_esc(bc["system"])})</h3>'
        f'<div style="margin-bottom:8px"><b style="font-size:12px">Shifted Planets:</b> {shifted_html}</div>'
        '<div style="max-height:290px;overflow-y:auto"><table><thead><tr><th>House</th><th>Bhava Sandhi (Start)</th><th>Bhava Madhya (Midpoint)</th></tr></thead>'
        f'<tbody>{bc_rows}</tbody></table></div></div>'
        '</div>'
        f'<div class="card"><h3>{tip_fn("Bhava Bala — 12-House Strength (BPHS Ch. 27)", "bhava_bala")}</h3>'
        '<div style="overflow-x:auto"><table><thead><tr><th>House</th><th>Sign</th><th>Lord</th><th>Bhavadhipati</th><th>Bhava Dig</th><th>Bhava Drishti</th><th>Occ/Rise</th><th>Total (Full BPHS)</th><th>Rank</th></tr></thead>'
        f'<tbody>{"".join(bb_rows)}</tbody></table></div></div>'
        '<div class="card"><h3>Vaiseshikamsa (Varga Bheda) &amp; Lajjitadi Avasthas</h3>'
        '<div style="overflow-x:auto"><table><thead><tr><th>Planet</th><th>Shadvarga (6)</th><th>Saptavarga (7)</th><th>Dasavarga (10)</th><th>Shodasavarga (16)</th><th>Lajjitadi Avastha</th></tr></thead>'
        f'<tbody>{"".join(vb_rows)}</tbody></table></div></div>'
    )


def build_advanced_dasas_html(chart, d: dict, theme: str = "celestial") -> str:
    """Narayana, Kalachakra, Sudasa, Drigdasa, Shoola, Conditional Dasas, and Sudarshana Chakra SVG."""
    nd = d["narayana_dasa"]
    nd_row_list = []
    for p in nd["periods"] + nd.get("second_cycle", []):
        c2_tag = ' <span class="muted">(C2)</span>' if p.get("cycle") == 2 else ""
        n_ads = p.get("antardasas") or []
        ad_html = ""
        if n_ads:
            ad_items = " &bull; ".join(f"<b>{_esc(a['sign'][:3])}</b> ({a['start']}..{a['end']})" for a in n_ads)
            ad_html = f'<details class="sub-details"><summary class="muted">Antardasas ({len(n_ads)})</summary><div style="margin-top:3px;line-height:1.5">{ad_items}</div></details>'
        nd_row_list.append(
            f"<tr><td><b>{_esc(p['sign'])}</b>{c2_tag}{ad_html}</td><td>{_esc(p['lord'])}</td><td class='mono'>{p['years']}y</td><td class='mono'>{p['start']}</td><td class='mono'>{p['end']}</td></tr>"
        )
    nd_rows = "".join(nd_row_list)
    kcd = d["kalachakra_dasa"]
    kcd_row_list = []
    for p in kcd["periods"]:
        k_ads = p.get("antardasas") or []
        ad_html = ""
        if k_ads:
            ad_items = " &bull; ".join(f"<b>{_esc(a['sign'][:3])}</b> ({a['start']}..{a['end']})" for a in k_ads)
            ad_html = f'<details class="sub-details"><summary class="muted">Antardasas ({len(k_ads)})</summary><div style="margin-top:3px;line-height:1.5">{ad_items}</div></details>'
        kcd_row_list.append(
            f"<tr><td><b>{_esc(p['sign'])}</b>{ad_html}</td><td class='mono'>{p['years']}y</td><td>{_esc(p['gati'])}</td><td class='mono'>{p['start']}</td><td class='mono'>{p['end']}</td></tr>"
        )
    kcd_rows = "".join(kcd_row_list)
    sud_rows = "".join(
        f"<tr><td><b>{_esc(p['sign'])}</b></td><td>{_esc(p['lord'])}</td><td class='mono'>{p['years']}y</td><td class='mono'>{p['start']}</td><td class='mono'>{p['end']}</td></tr>"
        for p in d["sudasa"]["periods"]
    )
    drig_row_list = []
    for p in d["drigdasa"]["periods"] + d["drigdasa"].get("second_cycle", []):
        c2_tag = ' <span class="muted">(C2)</span>' if p.get("cycle") == 2 else ""
        d_ads = p.get("antardasas") or []
        ad_html = ""
        if d_ads:
            ad_items = " &bull; ".join(f"<b>{_esc(a['sign'][:3])}</b> ({a['start']}..{a['end']})" for a in d_ads)
            ad_html = f'<details class="sub-details"><summary class="muted">Antardasas ({len(d_ads)})</summary><div style="margin-top:3px;line-height:1.5">{ad_items}</div></details>'
        drig_row_list.append(
            f"<tr><td><b>{_esc(p['sign'])}</b>{c2_tag}{ad_html}</td><td>{_esc(p['lord'])}</td><td class='mono'>{p['years']}y</td><td class='mono'>{p['start']}</td><td class='mono'>{p['end']}</td></tr>"
        )
    drig_rows = "".join(drig_row_list)
    shoola_rows = "".join(
        f"<tr><td><b>{_esc(p['sign'])}</b></td><td class='mono'>{p['years']}y</td><td class='mono'>{p['start']}</td><td class='mono'>{p['end']}</td></tr>"
        for p in d["shoola_dasa"]["periods"]
    )

    cond_cards = []
    for cd in d["conditional_dasas"]:
        badge = '<span class="badge ok">Applicable</span>' if cd["applicable"] else '<span class="badge neutral">Not Triggered</span>'
        c_rows = "".join(
            f"<tr><td><b>{_esc(p['lord'])}</b></td><td class='mono'>{p['years']}y</td><td class='mono'>{p['start']}</td><td class='mono'>{p['end']}</td></tr>"
            for p in cd["periods"]
        )
        cond_cards.append(
            f'<details{" open" if cd["applicable"] else ""}><summary><b>{_esc(cd["name"])}</b> {badge} '
            f'<span class="muted" style="font-size:12px">&mdash; {_esc(cd["condition"])}</span></summary>'
            f'<div class="tbl-wrap"><table><thead><tr><th>Lord</th><th>Yrs</th><th>Start</th><th>End</th></tr></thead><tbody>{c_rows}</tbody></table></div></details>'
        )

    sud_svg = chart.get_sudarshana_svg(size=350, theme=theme)
    sc = d["sudarshana"]

    return (
        '<div class="two-col">'
        f'<div class="card"><h3>Narayana Dasa ({_esc(nd["progression"])}, {_esc(nd["direction"])})</h3>'
        f'<p class="muted" style="margin-top:0;font-size:12.5px">Seed Sign: <b>{_esc(nd["seed"])}</b> (PVR Ch. 18)</p>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Sign</th><th>Lord</th><th>Yrs</th><th>Start</th><th>End</th></tr></thead><tbody>{nd_rows}</tbody></table></div></div>'
        f'<div class="card"><h3>Kalachakra Dasa ({_esc(kcd["group"])})</h3>'
        f'<p class="muted" style="margin-top:0;font-size:12.5px">Paramayush: <b>{kcd["paramayush"]}y</b> &bull; Deha: <b>{_esc(kcd["deha"])}</b> &bull; Jeeva: <b>{_esc(kcd["jeeva"])}</b></p>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Sign</th><th>Yrs</th><th>Gati</th><th>Start</th><th>End</th></tr></thead><tbody>{kcd_rows}</tbody></table></div></div>'
        '</div>'
        '<div class="two-col">'
        f'<div class="card"><h3>Sudarshana Chakra (3-Ring: Lagna / Moon / Sun)</h3>{sud_svg}'
        f'<div class="item-card" style="margin-top:10px;font-size:12.5px">'
        f'<b>Active Year #{sc["running_year_of_life"]} &bull; Month #{sc["running_month_in_year"]}</b> ({_esc(sc["target_date"])})<br>'
        f'Lagna Ring: <b>{_esc(sc["from_lagna"]["year_sign"])}</b> / {_esc(sc["from_lagna"]["month_sign"])} / {_esc(sc["from_lagna"]["day_sign"])}<br>'
        f'Moon Ring: <b>{_esc(sc["from_moon"]["year_sign"])}</b> / {_esc(sc["from_moon"]["month_sign"])} / {_esc(sc["from_moon"]["day_sign"])}<br>'
        f'Sun Ring: <b>{_esc(sc["from_sun"]["year_sign"])}</b> / {_esc(sc["from_sun"]["month_sign"])} / {_esc(sc["from_sun"]["day_sign"])}'
        '</div></div>'
        f'<div class="card"><h3>Shoola Dasa (108y Ayur Dasa &bull; Seed: {_esc(d["shoola_dasa"]["seed"])})</h3>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Sign</th><th>Yrs</th><th>Start</th><th>End</th></tr></thead><tbody>{shoola_rows}</tbody></table></div></div>'
        '</div>'
        '<div class="two-col">'
        f'<div class="card"><h3>Sudasa (Wealth from Sree Lagna: {_esc(d["sudasa"]["sree_lagna"])})</h3>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Sign</th><th>Lord</th><th>Yrs</th><th>Start</th><th>End</th></tr></thead><tbody>{sud_rows}</tbody></table></div></div>'
        f'<div class="card"><h3>Drigdasa (Spirituality from 9th: {_esc(d["drigdasa"]["seed"])})</h3>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Sign</th><th>Lord</th><th>Yrs</th><th>Start</th><th>End</th></tr></thead><tbody>{drig_rows}</tbody></table></div></div>'
        '</div>'
        f'<div class="card"><h3>Conditional Nakshatra Dasas (BPHS Vol. 2 Ch. 46)</h3>{"".join(cond_cards)}</div>'
    )


def build_transits_tab_html(chart, tr: dict, ss_timeline: list, base_hidden_inputs: str, guide_html: str, tip_fn, tr_date_str: str) -> str:
    """Complete Transits (Gochara), Vedha, Kaksha, Tara Bala, Latta, & 100-Yr Sade Sati Timeline tab."""
    tb = tr["tara_bala"]
    tb_cls = "ok" if tb["tara_status"] == "Favorable" else ("warn" if tb["tara_status"] == "Mixed" else "danger")

    tr_rows = []
    for r in tr["planets"]:
        v_cls = "ok" if r["verdict"] == "Favorable" else ("warn" if "Vedha" in r["verdict"] or r["verdict"] == "Mixed" else "danger")
        vedha_txt = ", ".join(r["vedha_by"]) if r["vedha_by"] else "None"
        bav_txt = str(r["bav_bindus"]) if r["bav_bindus"] is not None else "—"
        kk_txt = f"{r['kaksha_lord']} ({r['kaksha_bindu']})" if r["kaksha_bindu"] is not None else r["kaksha_lord"]
        ret_tag = (
            " <span class='badge warn'>R</span>" if (r["retrograde"] and r["planet"] not in ("Sun", "Moon"))
            else (" <span class='badge info'>D</span>" if r["planet"] in ("Rahu", "Ketu") else "")
        )
        tr_rows.append(
            f"<tr><td><b>{r['planet']}</b>{ret_tag}</td><td class='mono'>{_esc(r['formatted'])}</td>"
            f"<td>{_esc(r['nakshatra'])}</td><td><span class='house-pill'>H{r['house_from_moon']}</span></td>"
            f"<td><span class='house-pill'>H{r['house_from_lagna']}</span></td>"
            f"<td>{_esc(vedha_txt)}</td><td class='mono'>{bav_txt} / SAV {r['sav_bindus']}</td>"
            f"<td>{_esc(kk_txt)}</td><td><span class='badge {v_cls}'>{_esc(r['verdict'])}</span></td></tr>"
        )

    latta_pills = " ".join(
        f"<span class='badge {'danger' if x['hits_janma_nakshatra'] else 'neutral'}'>{x['planet']}: {_esc(x['latta_nakshatra'])}{' (HITS JANMA!)' if x['hits_janma_nakshatra'] else ''}</span>"
        for x in tr["latta"]
    )

    today_str = tr["date"][:10]
    ss_rows = []
    for seg in ss_timeline:
        is_now = (seg["start"] <= today_str <= seg["end"])
        rcls = ' class="highlight-row"' if is_now else ""
        p_cls = "danger" if seg["phase"] == "Peak" else ("warn" if seg["type"] == "Sade Sati" else "info")
        now_b = " <span class='badge ok'>Active</span>" if is_now else ""
        ss_rows.append(
            f"<tr{rcls}><td><b>{_esc(seg['type'])}</b>{now_b}</td>"
            f"<td><span class='badge {p_cls}'>{_esc(seg['phase'])}</span></td>"
            f"<td>{_esc(seg['saturn_sign'])}</td><td class='mono'>{seg['start']}</td><td class='mono'>{seg['end']}</td></tr>"
        )

    date_form = (
        '<form method="GET" action="/#t-transits" style="display:flex;flex-wrap:wrap;gap:8px;align-items:flex-end;margin-bottom:12px">'
        f'{base_hidden_inputs}'
        f'<div><label>Transit Date</label><input type="date" name="trDate" value="{_esc(tr_date_str)}" style="width:170px"></div>'
        '<button type="submit" class="btn">Update Transits</button>'
        '</form>'
    ) if base_hidden_inputs is not None else ""

    return (
        f'<div class="card">{guide_html}{date_form}'
        '<div class="summary-grid" style="grid-template-columns:repeat(auto-fit,minmax(220px,1fr))">'
        f'<div class="stat"><div class="k">{tip_fn("Sade Sati / Dhaiya Status", "sade_sati")}</div><div class="v" style="font-size:14px">{_esc(tr["sade_sati_status"])}</div><div class="s">Date: {_esc(tr["date"])}</div></div>'
        f'<div class="stat"><div class="k">Tara Bala ({_esc(tb["transit_nakshatra"])})</div><div class="v">{_esc(tb["tara_name"])} <span class="badge {tb_cls}">{_esc(tb["tara_status"])}</span></div><div class="s">{_esc(tb["tara_note"])}</div></div>'
        f'<div class="stat"><div class="k">Chandra Bala &amp; Jupiter Transit</div><div class="v">Moon H{tb["chandra_house"]} &bull; Jupiter H{tr["jupiter_house_from_moon"]}</div><div class="s">Chandra Bala: {"Favorable" if tb["chandra_bala_favorable"] else "Cautious"} (from Natal Moon)</div></div>'
        '</div>'
        f'<h3>{tip_fn("Gochara Transit Overlay (Vedha + Ashtakavarga + Kaksha)", "gochara")}</h3>'
        '<div style="overflow-x:auto"><table><thead><tr><th>Planet</th><th>Transit Pos</th><th>Nakshatra</th><th>From Moon</th><th>From Lagna</th><th>Vedha</th><th>BAV / SAV</th><th>Kaksha (Bindu)</th><th>Verdict</th></tr></thead>'
        f'<tbody>{"".join(tr_rows)}</tbody></table></div>'
        f'<div style="margin-top:12px"><b style="font-size:12px;color:var(--heading)">Latta Nakshatras (Phaladeepika Ch. 23):</b> <div style="margin-top:5px;display:flex;flex-wrap:wrap;gap:5px">{latta_pills}</div></div>'
        '</div>'
        f'<div class="card"><h3>100-Year Sade Sati &amp; Dhaiya (Small Panoti) Timeline ({len(ss_timeline)} periods)</h3>'
        '<div style="max-height:380px;overflow-y:auto"><table><thead><tr><th>Cycle</th><th>Phase</th><th>Saturn Sign</th><th>Start</th><th>End</th></tr></thead>'
        f'<tbody>{"".join(ss_rows)}</tbody></table></div></div>'
    )


def build_varshaphal_tab_html(vp: dict, chart_style: str, theme: str, base_hidden_inputs: str, guide_html: str, tip_fn) -> str:
    """Complete Tajaka Varshaphal (Annual Solar Return) tab — PVR Ch. 27–30 (Full 36 Sahams, 16 Yogas, Dwadasavargeeya & Varsha Narayana Dasa)."""
    vp_psigns = {p: vp["planets"][p]["sign_index"] for p in PLANETS_9}
    vp_retro = {p: vp["planets"][p]["retrograde"] for p in PLANETS_9}
    v_title = f"Varshaphal {vp['target_year']}"
    vp_svg = (
        render_south_indian_svg(v_title, vp["varsha_lagna"]["sign_index"], vp_psigns, vp_retro, size=340, theme=theme)
        if chart_style.startswith("s") else
        render_north_indian_svg(v_title, vp["varsha_lagna"]["sign_index"], vp_psigns, vp_retro, size=340, theme=theme)
    )

    dvb = vp.get("dwadasavargeeya_bala_pvr28", {})
    pvb_rows = "".join(
        f"<tr><td><b>{p}</b></td><td class='mono'>{vp['panchavargeeya_bala'][p]['kshetra']}</td>"
        f"<td class='mono'>{vp['panchavargeeya_bala'][p]['uchcha']}</td><td class='mono'>{vp['panchavargeeya_bala'][p]['hadda']}</td>"
        f"<td class='mono'>{vp['panchavargeeya_bala'][p]['drekkana']}</td><td class='mono'>{vp['panchavargeeya_bala'][p]['navamsa']}</td>"
        f"<td class='mono'><b>{vp['panchavargeeya_bala'][p]['total']}</b></td>"
        f"<td class='mono'>{vp.get('harsha_bala', {}).get(p, {}).get('total', 0)}/20</td>"
        f"<td class='mono'>{dvb.get(p, {}).get('net_score', 0):+d} <span class='muted'>({dvb.get(p, {}).get('strong_vargas', 0)}S/{dvb.get(p, {}).get('weak_vargas', 0)}W)</span></td>"
        f"<td><span class='badge {'ok' if vp['panchavargeeya_bala'][p]['total']>=10 else 'warn'}'>{_esc(vp['panchavargeeya_bala'][p]['status'])}</span></td></tr>"
        for p in PLANETS_7
    )

    sahams_36 = vp.get("all_36_sahams_pvr28") or vp["sahams"]
    saham_rows = "".join(
        f"<tr><td class='mono'>{s.get('index', idx)}</td><td><b>{_esc(s['name'])}</b></td>"
        f"<td style='font-size:12px'>{_esc(s.get('meaning', ''))}</td>"
        f"<td class='mono'>{_esc(s['formatted'])}</td><td><span class='house-pill'>H{s['house']}</span></td><td>{_esc(s['lord'])}</td></tr>"
        for idx, s in enumerate(sahams_36, 1)
    )

    ty_list = vp.get("all_16_tajaka_yogas_pvr29") or vp["tajaka_yogas"]
    ty_cards = "".join(
        f"<div class='item-card'><div class='item-head'><b>{_esc(y['name'])}</b> "
        f"<span class='badge {'ok' if y.get('nature','Benefic')=='Benefic' or 'Ithasala' in y['name'] or 'Kamboola' in y['name'] or 'Ishkavala' in y['name'] else 'warn'}'>{_esc(', '.join(y['planets']))}</span></div>"
        f"<p style='margin:5px 0 0;font-size:12.5px'>{_esc(y['description'])}</p></div>"
        for y in ty_list
    ) or "<p class='muted'>No close-orb Tajaka yogas detected in this solar return.</p>"

    mudda_rows = "".join(
        f"<tr><td><b>{_esc(m['lord'])}</b></td><td class='mono'>{m['days']}d</td><td class='mono'>{m['start']}</td><td class='mono'>{m['end']}</td></tr>"
        for m in vp["mudda_dasa"]
    )
    pat_rows = "".join(
        f"<tr><td><b>{_esc(m['lord'])}</b></td><td class='mono'>{m['degree']}&deg;</td><td class='mono'>{m['days']}d</td><td class='mono'>{m['start']}</td><td class='mono'>{m['end']}</td></tr>"
        for m in vp["patyayini_dasa"]
    )
    vnd_rows = "".join(
        f"<tr><td><b>{_esc(m['sign'])}</b> <span class='muted'>(Lord {_esc(m['lord'])})</span></td>"
        f"<td class='mono'>{m['days']}d</td><td class='mono'>{m['start']}</td><td class='mono'>{m['end']}</td></tr>"
        for m in vp.get("varsha_narayana_dasa_pvr30", [])
    )

    me_eff = vp.get("muntha_effect_pvr28", ("Neutral", "Annual focus house"))
    me_cls = "ok" if me_eff[0] in ("Good", "Excellent") else ("warn" if me_eff[0] == "Challenging" else "info")

    yr_form = (
        '<form method="GET" action="/#t-varshaphal" style="display:flex;flex-wrap:wrap;gap:8px;align-items:flex-end;margin-bottom:12px">'
        f'{base_hidden_inputs}'
        f'<div><label>Target Solar Year</label><input type="number" name="vpYear" min="1900" max="2150" value="{vp["target_year"]}" style="width:130px"></div>'
        '<button type="submit" class="btn">Calculate Varshaphal</button>'
        '</form>'
    ) if base_hidden_inputs is not None else ""

    return (
        f'<div class="card">{guide_html}{yr_form}'
        '<div class="item-card" style="margin:0 0 12px;border-left:4px solid var(--accent,#6c63ff);font-size:12.5px;line-height:1.5">'
        '<b>&#128161; How to Read Your Annual Solar Return (Tajaka Varshaphal):</b> '
        'Every year when the Sun returns to the exact degree it held at your birth, a new 1-year horoscope begins. '
        '<b>Muntha</b> is your progressed Ascendant for the year (shows the main theme); <b>Varsheshwara</b> is the Year Lord steering results; '
        '<b>Panchavargeeya (PVB / 20)</b>, <b>Harsha (/20)</b> &amp; <b>Dwadasavargeeya (D-1..D-12)</b> measure each planet\'s yearly strength; '
        '<b>Ithasala Yogas</b> show plans coming together smoothly while <b>Eesarpha</b> shows delays; and the 3 Annual Dasas time events week by week.</div>'
        '<div class="summary-grid" style="grid-template-columns:repeat(auto-fit,minmax(200px,1fr))">'
        f'<div class="stat"><div class="k">{tip_fn("Solar Return Moment", "varshaphal")}</div><div class="v" style="font-size:14px">{_esc(vp["solar_return_datetime"])}</div><div class="s">Running Age Year #{vp["running_age_year"]} &bull; Ayan {_esc(vp["ayanamsa_dms"])}</div></div>'
        f'<div class="stat"><div class="k">Varsha Lagna</div><div class="v">{_esc(vp["varsha_lagna"]["formatted"])}</div><div class="s">{_esc(vp["varsha_lagna"]["sign"])} (Lord: {_esc(vp["varsha_lagna"]["lord"])})</div></div>'
        f'<div class="stat"><div class="k">{tip_fn("Muntha & Annual Theme", "muntha")}</div><div class="v">{_esc(vp["muntha"]["sign"])} (H{vp["muntha"]["house"]}) <span class="badge {me_cls}">{_esc(me_eff[0])}</span></div><div class="s">Lord: {_esc(vp["muntha"]["lord"])} &bull; {_esc(me_eff[1])}</div></div>'
        f'<div class="stat"><div class="k">Varsheshwara (Year Lord)</div><div class="v">{_esc(vp["varsheshwara"])}</div><div class="s">Strongest Panchadhikari by PVB</div></div>'
        '</div>'
        '<div class="two-col">'
        f'<div class="chart-box">{vp_svg}</div>'
        f'<div><h3>Panchavargeeya (PVB), Harsha &amp; Dwadasavargeeya Bala (PVR Ch. 28)</h3><div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Ksh</th><th>Uch</th><th>Had</th><th>D3</th><th>D9</th><th>PVB</th><th>Harsha</th><th>D-1..12 Net</th><th>Status</th></tr></thead><tbody>{pvb_rows}</tbody></table></div></div>'
        '</div></div>'
        '<div class="two-col">'
        f'<div class="card"><h3>{tip_fn(f"All {len(sahams_36)} Tajaka Sahams (PVR Ch. 28 Table 74)", "all_36_sahams")}</h3>'
        '<p class="muted" style="margin-top:0;font-size:12px">Sensitive zodiac points for fortune, career, marriage, foreign travel, health &amp; gains. When a Saham\'s lord connects with the Year Lord or Lagna Lord, that life area activates.</p>'
        f'<div class="tbl-wrap" style="max-height:420px;overflow-y:auto"><table><thead><tr><th>#</th><th>Saham</th><th>Life Area</th><th>Position</th><th>H</th><th>Lord</th></tr></thead><tbody>{saham_rows}</tbody></table></div></div>'
        f'<div class="card"><h3>{tip_fn(f"All 16 Classical Tajaka Yogas Detected ({len(ty_list)} — PVR Ch. 29)", "all_16_tajaka_yogas")}</h3>'
        '<p class="muted" style="margin-top:0;font-size:12px">Applying aspects (<b>Ithasala / Kamboola / Nakta / Yamaya</b>) favor fruition; separating aspects (<b>Eesarpha / Radda / Manahoo</b>) signal obstacles or past timing.</p>'
        f'{ty_cards}</div>'
        '</div>'
        '<div class="two-col">'
        f'<div class="card"><h3>Mudda Dasa (Compressed 1-Yr Vimshottari)</h3><div class="tbl-wrap"><table><thead><tr><th>Lord</th><th>Days</th><th>Start</th><th>End</th></tr></thead><tbody>{mudda_rows}</tbody></table></div></div>'
        f'<div class="card"><h3>Patyayini Dasa (Advancement Order)</h3><div class="tbl-wrap"><table><thead><tr><th>Body</th><th>Deg</th><th>Days</th><th>Start</th><th>End</th></tr></thead><tbody>{pat_rows}</tbody></table></div></div>'
        '</div>'
        f'<div class="card"><h3>{tip_fn("Varsha Narayana Dasa (PVR Ch. 30.4 — Muntha-Seeded Annual Sign Periods)", "varsha_narayana")}</h3>'
        '<p class="muted" style="margin-top:0;font-size:12.5px">Compresses the 120-year Narayana Dasa into 1 solar year seeded from your annual Muntha, showing which zodiac sign &amp; house dominates each month of the year.</p>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Sign &amp; Lord</th><th>Duration</th><th>Start</th><th>End</th></tr></thead><tbody>{vnd_rows}</tbody></table></div></div>'
    )


def build_compatibility_tab_html(d: dict, match_res: dict, partner_defaults: dict, base_hidden_inputs: str, guide_html: str, tip_fn) -> str:
    """Ashtakoota 36-point Matcher + Avakhada Chakra + Tara Chakra."""
    avk = d["avakhada"]
    avk_items = [
        ("Varna", avk["varna"]), ("Vashya", avk["vashya"]), ("Yoni", f"{avk['yoni']} ({avk['yoni_gender']})"),
        ("Gana", avk["gana"]), ("Nadi", avk["nadi"]), ("Paya", avk["paya"]),
        ("Name Syllable", avk["name_syllable"]), ("Moon Rasi", f"{avk['rasi']} ({avk['rasi_lord']})"),
        ("Nakshatra", f"{avk['nakshatra']} P{avk['pada']} ({avk['nakshatra_lord']})"), ("Lagna", f"{avk['lagna']} ({avk['lagna_lord']})"),
    ]
    avk_grid = "".join(
        f'<div class="cheat-card"><div class="muted" style="font-size:10.5px;text-transform:uppercase;font-weight:700">{_esc(k)}</div><div class="cheat-h">{_esc(v)}</div></div>'
        for k, v in avk_items
    )

    tara_cols = "".join(f"<th>{_esc(k)}</th>" for k in d["tara_chakra"].keys())
    tara_rows = []
    for r_i in range(3):
        cells = "".join(f"<td>{_esc(d['tara_chakra'][k][r_i])}</td>" for k in d["tara_chakra"].keys())
        tara_rows.append(f"<tr>{cells}</tr>")

    match_form = (
        '<form method="GET" action="/#t-compat" class="form-adv" style="margin-bottom:14px;padding-top:0;border-top:none">'
        f'{base_hidden_inputs}'
        f'<div><label>Partner Name</label><input name="pName" value="{_esc(partner_defaults["name"])}" required></div>'
        f'<div><label>Partner Date</label><input type="date" name="pDate" value="{_esc(partner_defaults["date"])}" required></div>'
        f'<div><label>Partner Time (24h)</label><input type="time" step="1" name="pTime" value="{_esc(partner_defaults["time"])}" required></div>'
        f'<div><label>Partner Lat (+N/-S)</label><input name="pLat" type="number" step="0.0001" value="{partner_defaults["lat"]}" required></div>'
        f'<div><label>Partner Lon (+E/-W)</label><input name="pLon" type="number" step="0.0001" value="{partner_defaults["lon"]}" required></div>'
        f'<div><label>Partner UTC Offset</label><input name="pTz" type="number" step="0.25" value="{partner_defaults["tz"]}" required></div>'
        '<div style="display:flex;align-items:flex-end"><button type="submit" class="btn full-btn">Match Horoscopes (36 Pts)</button></div>'
        '</form>'
    ) if base_hidden_inputs is not None else ""

    match_html = ""
    if match_res:
        m_cls = "ok" if match_res["total_score"] >= 24 else ("warn" if match_res["total_score"] >= 18 else "danger")
        k_rows = []
        for k in match_res["kootas"]:
            canc = f"<div class='muted' style='font-size:11px'>Note: {_esc('; '.join(k['cancellations']))}</div>" if k.get("cancellations") else ""
            k_rows.append(
                f"<tr><td><b>{_esc(k['name'])}</b><div class='muted' style='font-size:11px'>{_esc(k['meaning'])}</div></td>"
                f"<td>{_esc(k['a'])}</td><td>{_esc(k['b'])}</td>"
                f"<td class='mono'><b>{k['score']}</b> / {k['max']}{canc}</td></tr>"
            )
        match_html = (
            f'<div class="dasa-banner" style="margin-top:8px">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">'
            f'<div><b>{_esc(match_res["partner_a"]["name"])}</b> ({_esc(match_res["partner_a"]["rasi"])}, {_esc(match_res["partner_a"]["nakshatra"])}) &harr; '
            f'<b>{_esc(match_res["partner_b"]["name"])}</b> ({_esc(match_res["partner_b"]["rasi"])}, {_esc(match_res["partner_b"]["nakshatra"])})</div>'
            f'<span class="badge {m_cls}" style="font-size:13px;padding:4px 12px">{match_res["total_score"]} / 36 &mdash; {_esc(match_res["verdict"])}</span>'
            f'</div>'
            f'<div style="font-size:12.5px;margin-top:6px"><b>Kuja Dosha Balance:</b> {_esc(match_res["kuja_dosha_match"])}<br><b>D-9 Synastry:</b> {_esc(match_res["navamsa_synastry"])}</div>'
            '</div>'
            f'<div class="tbl-wrap"><table><thead><tr><th>Koota</th><th>{_esc(match_res["partner_a"]["name"])}</th><th>{_esc(match_res["partner_b"]["name"])}</th><th>Points</th></tr></thead>'
            f'<tbody>{"".join(k_rows)}</tbody></table></div>'
        )
    else:
        match_html = '<p class="muted" style="margin:6px 0 0">Enter a partner\'s birth details above and click <b>Match Horoscopes</b> to compute the 36-point Ashtakoota score.</p>'

    return (
        f'<div class="card">{guide_html}'
        f'<h3>{tip_fn("36-Point Ashtakoota Marriage Compatibility (B.V. Raman Vol. 2)", "ashtakoota")}</h3>'
        f'{match_form}{match_html}</div>'
        f'<div class="card"><h3>{tip_fn("Quantitative Kuja & Malefic Dosha Units (B.V. Raman HTJ Vol. 2 p. 64)", "dosha_units_raman2")}</h3>'
        f'<p style="margin:0 0 8px;font-size:13px"><b>{_esc(d["meta"]["name"])} Total Dosha Units:</b> <span class="badge info">{d["dosha_units_raman2"]["total_dosha_units"]}u</span> '
        f'(Lagna: {d["dosha_units_raman2"]["by_reference"]["Lagna"]["subtotal_units"]}u &bull; Moon: {d["dosha_units_raman2"]["by_reference"]["Moon"]["subtotal_units"]}u &bull; Venus: {d["dosha_units_raman2"]["by_reference"]["Venus"]["subtotal_units"]}u)'
        + (
            f' &mdash; <b>Partner Match ({_esc(match_res["partner_b"]["name"])}: {match_res["raman_dosha_comparison"]["partner_b_units"]}u):</b> '
            f'<span class="badge {"ok" if match_res["raman_dosha_comparison"]["compatible"] else "warn"}">{_esc(match_res["raman_dosha_comparison"]["verdict"])}</span>'
            if (match_res and match_res.get("raman_dosha_comparison")) else ""
        )
        + '</p></div>'
        f'<div class="card"><h3>Avakhada Chakra ({_esc(d["meta"]["name"])})</h3><div class="cheat-grid">{avk_grid}</div>'
        '<h3 style="margin-top:18px">Tara Chakra (9-Star Favorability Matrix from Birth Nakshatra)</h3>'
        f'<div style="overflow-x:auto"><table><thead><tr>{tara_cols}</tr></thead><tbody>{"".join(tara_rows)}</tbody></table></div></div>'
    )


def build_remedies_tab_html(d: dict, muhurta: dict, sensitivity: list, guide_html: str, tip_fn) -> str:
    """Remedies (Upaya), Karakamsa & Ishta Devata, 144 Bhava-Lord Effects, Daily Muhurta & Birth-Time Rectification."""
    rem = d["remedies"]
    kk = d["karakamsa"]
    ishta = kk["ishta_devata"]

    gem_rows = "".join(
        f"<tr><td><b>{_esc(g['role'])}</b></td><td>{_esc(g['planet'])}</td><td><b>{_esc(g['gem'])}</b></td>"
        f"<td>{_esc(g['metal'])}</td><td>{_esc(g['color'])}</td><td class='mono' style='font-size:11.5px'>{_esc(g['mantra'])}</td></tr>"
        for g in rem["trikona_gemstones"]
    )
    pac_cards = "".join(
        f"<div class='item-card'><div class='item-head'><b>{_esc(p['planet'])} Shanti / Dana</b> "
        f"<span class='badge warn'>{_esc(', '.join(p['reasons']))}</span></div>"
        f"<div style='font-size:13px;margin-top:5px'><b>Deity:</b> {_esc(p['deity'])} &bull; <b>Charity (Dana):</b> {_esc(p['dana'])}<br>"
        f"<b>Mantra:</b> <span class='mono'>{_esc(p['mantra'])}</span><br><span class='muted'>{_esc(p['note'])}</span></div></div>"
        for p in rem["pacification_remedies"]
    ) or "<p class='muted'>All 7 physical planets meet minimum Shadbala without debilitation or combustion.</p>"

    bl_cards = "".join(
        f"<div class='item-card'><div class='item-head'><b>H{e['source_house']} Lord ({_esc(e['lord'])}) &rarr; H{e['placed_house']} ({_esc(e['placed_sign'])})</b> "
        f"<span class='badge {'ok' if 'Supportive' in e['quality'] or 'Swakshetra' in e['quality'] else ('info' if 'Vipareeta' in e['quality'] else 'warn')}'>{_esc(e['quality'])}</span></div>"
        f"<p style='margin:5px 0 0;font-size:13px'>{_esc(e['reading'])}</p></div>"
        for e in d["bhava_lord_effects"]
    )

    chogh_rows = "".join(
        f"<tr><td><b>{_esc(c['name'])}</b></td><td class='mono'>{_esc(c['window'])}</td>"
        f"<td><span class='badge {'ok' if c['favorable'] else 'danger'}'>{_esc(c['quality'])}</span></td></tr>"
        for c in muhurta["choghadiya"]
    )

    sens_row_list = []
    for r in sensitivity:
        rcls = ' class="highlight-row"' if r["offset_min"] == 0 else ""
        chg = ", ".join(r["changed_vargas"]) if r["changed_vargas"] else '<span class="muted">No change</span>'
        sens_row_list.append(
            f"<tr{rcls}><td class='mono'><b>{r['offset_min']:+d} min</b></td><td class='mono'>{_esc(r['time'])}</td>"
            f"<td class='mono'>{_esc(r['lagna'])}</td><td>{_esc(r['d9'])}</td><td>{_esc(r['d10'])}</td>"
            f"<td>{_esc(r['d24'])}</td><td>{_esc(r['d60'])}</td><td>{chg}</td></tr>"
        )
    sens_rows = "".join(sens_row_list)

    curses_str = "; ".join(f"{c['curse_type']}: {c['remedy']}" for c in d["curses_bphs83"].get("curses", [])) or "None detected"
    doshas_str = "; ".join(f"{x['name']}: {x['remedy']}" for x in d["inauspicious_births_bphs85_94"].get("doshas", [])) or "None detected"

    return (
        f'<div class="card">{guide_html}'
        f'<div class="dasa-banner"><h3 style="margin-bottom:4px">Karakamsa &amp; Ishta Devata (BPHS Ch. 33)</h3>'
        f'<p style="margin:0;font-size:13.5px">Atmakaraka: <b>{_esc(kk["atmakaraka"])}</b> &bull; Karakamsa (D-9 sign of AK): <b>{_esc(kk["karakamsa_sign"])}</b> &bull; '
        f'Ishta Devata: <b>{_esc(ishta["deity"])}</b> ({_esc(ishta["planet"])} &mdash; {_esc(ishta["basis"])})</p></div>'
        '<h3>Functional-Benefic Trikona Gemstones &amp; Mantras (PVR Ch. 34)</h3>'
        '<div style="overflow-x:auto"><table><thead><tr><th>Role</th><th>Planet</th><th>Gemstone</th><th>Metal</th><th>Color</th><th>Beeja Mantra</th></tr></thead>'
        f'<tbody>{gem_rows}</tbody></table></div>'
        f'<h3 style="margin-top:16px">Pacification &amp; Charity (Dana) Remedies</h3>{pac_cards}'
        f'<p class="muted" style="font-size:11.5px;margin-bottom:0">{_esc(rem["disclaimer"])}</p></div>'
        '<div class="two-col">'
        f'<div class="card"><h3>{tip_fn("Daily Muhurta", "muhurta")} ({_esc(muhurta["date"])}, {_esc(muhurta["weekday"])})</h3>'
        f'<p style="margin-top:0;font-size:13px"><b>Abhijit Muhurta (Best):</b> <span class="badge ok">{_esc(muhurta["abhijit_muhurta"])}</span><br>'
        f'<b>Rahu Kalam (Avoid):</b> <span class="badge danger">{_esc(muhurta["rahu_kalam"])}</span> &bull; '
        f'<b>Yamagandam:</b> <span class="badge warn">{_esc(muhurta["yamagandam"])}</span> &bull; '
        f'<b>Gulika:</b> <span class="badge neutral">{_esc(muhurta["gulika_kalam"])}</span></p>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Choghadiya</th><th>Window</th><th>Quality</th></tr></thead><tbody>{chogh_rows}</tbody></table></div></div>'
        '<div class="card"><h3>Birth-Time Rectification Sensitivity (PVR Ch. 32)</h3>'
        '<p class="muted" style="margin-top:0;font-size:12.5px">Shows how small clock errors (&plusmn;2 to &plusmn;10 min) shift D-9, D-10, D-24, and D-60 Lagnas.</p>'
        f'<div style="overflow-x:auto"><table><thead><tr><th>Shift</th><th>Time</th><th>Lagna</th><th>D-9</th><th>D-10</th><th>D-24</th><th>D-60</th><th>Changed</th></tr></thead><tbody>{sens_rows}</tbody></table></div></div>'
        '</div>'
        f'<div class="card"><h3>{tip_fn("Upapada/Rajyapada Weekday Fasting (PVR Ch. 34) & Classical Shanti (BPHS Ch. 83–94)", "upapada_fasting")}</h3>'
        f'<div class="two-col">'
        f'<div class="item-card"><b>PVR Ch. 34 Fasting &amp; Purushartha Fingers</b><div style="font-size:12.5px;margin-top:5px">'
        f'<b>Marriage Fasting Day:</b> {_esc(d["fasting_finger_remedies_pvr34"]["marriage_fasting_day"]["recommended_weekday"])} (UL {_esc(d["fasting_finger_remedies_pvr34"]["marriage_fasting_day"]["upapada_sign"])}, Lord {_esc(d["fasting_finger_remedies_pvr34"]["marriage_fasting_day"]["upapada_lord"])})<br>'
        f'<b>Career Fasting Day:</b> {_esc(d["fasting_finger_remedies_pvr34"]["career_fasting_day"]["recommended_weekday"])} (A10 {_esc(d["fasting_finger_remedies_pvr34"]["career_fasting_day"]["rajyapada_sign"])}, Lord {_esc(d["fasting_finger_remedies_pvr34"]["career_fasting_day"]["rajyapada_lord"])})<br>'
        f'<b>Ring/Middle/Little Fingers:</b> Dharma / Artha (Career) / Kama (Marriage)</div></div>'
        f'<div class="item-card"><b>BPHS Ch. 83 Curses &amp; Ch. 85–94 Birth-Time Shanti</b><div style="font-size:12.5px;margin-top:5px">'
        f'<b>Curses (Ch. 83):</b> {_esc(curses_str)}<br>'
        f'<b>Birth Doshas (Ch. 85–94):</b> {_esc(doshas_str)}</div></div>'
        f'</div></div>'
        f'<div class="card"><h3>BPHS Ch. 24 Bhava-Lord-in-House Effects (All 12 House Lords)</h3><div class="two-col">{bl_cards}</div></div>'
    )


def build_candid_tab_html(candid: dict, guide_html: str, tip_fn) -> str:
    """Render the complete Genuine, Unfiltered Astrologer Report tab + Classical Book Reference Tables."""
    rf = candid["quick_risk_flags"]
    badh = candid["badhaka"]
    trig = candid["crisis_triggers"]
    bal = candid["balarishta"]

    # Risk Flag Summary Chips
    flag_items = [
        ("Weak Shadbala (<1.0x)", ", ".join(rf["weak_shadbala"]) or "None", "danger" if rf["weak_shadbala"] else "ok"),
        ("Debilitated Planets", ", ".join(rf["debilitated"]) or "None", "danger" if rf["debilitated"] else "ok"),
        ("Combust (Kopa)", ", ".join(rf["combust"]) or "None", "warn" if rf["combust"] else "ok"),
        ("Retrograde (Vakra)", (", ".join(rf.get("retrograde", [])) or "None") + (f" (+ Nodes: {', '.join(rf['retrograde_nodes'])})" if rf.get("retrograde_nodes") else ""), "info" if (rf.get("retrograde") or rf.get("retrograde_nodes")) else "ok"),
        ("Low SAV Houses (<25)", ", ".join(rf["low_sav_houses"]) or "None", "warn" if rf["low_sav_houses"] else "ok"),
        ("High SAV Houses (30+)", ", ".join(rf["high_sav_houses"]) or "None", "ok"),
        ("Challenging Yogas", ", ".join(rf["challenging_yogas"]) or "None", "warn" if rf["challenging_yogas"] else "ok"),
    ]
    flag_cards = "".join(
        f"<div class='cheat-card'><div class='muted' style='font-size:10.5px;text-transform:uppercase;font-weight:700'>{_esc(k)}</div>"
        f"<div style='margin-top:4px'><span class='badge {cls}'>{_esc(v)}</span></div></div>"
        for k, v, cls in flag_items
    )

    # 6-Pillar Unfiltered Life Audit Cards
    pillar_cards = []
    for p in candid["life_pillars"]:
        pros_li = "".join(f"<li>{_esc(x)}</li>" for x in p["pros"])
        cons_li = "".join(f"<li>{_esc(x)}</li>" for x in p["cons"])
        pillar_cards.append(
            "<div class='item-card'>"
            f"<div class='item-head'><b style='font-size:14.5px;color:var(--heading)'>{_esc(p['pillar'])}</b></div>"
            "<div class='two-col' style='margin-top:8px;gap:10px'>"
            f"<div style='background:rgba(22,163,74,0.08);border:1px solid rgba(22,163,74,0.28);border-radius:8px;padding:9px 11px'>"
            f"<b style='font-size:12px;color:var(--ok-ink)'>&#10003; Real Strengths</b><ul style='margin:5px 0 0 18px;padding:0;font-size:12.5px'>{pros_li}</ul></div>"
            f"<div style='background:rgba(220,38,38,0.07);border:1px solid rgba(220,38,38,0.28);border-radius:8px;padding:9px 11px'>"
            f"<b style='font-size:12px;color:var(--danger-ink)'>&#9888; Hard Truths &amp; Vulnerabilities</b><ul style='margin:5px 0 0 18px;padding:0;font-size:12.5px'>{cons_li}</ul></div>"
            "</div>"
            f"<div style='margin-top:8px;font-size:12.5px'><b>Direct Guidance:</b> {_esc(p['advice'])}</div>"
            "</div>"
        )

    # Gandanta & Mrityu Bhaga rows
    gand_html = "".join(
        f"<div class='item-card'><div class='item-head'><b>{_esc(g['body'])} ({g['degree']}&deg; {_esc(g['sign'])})</b> "
        f"<span class='badge danger'>{_esc(g['intensity'])}</span></div>"
        f"<div class='muted' style='font-size:11.5px'>{_esc(g['junction'])}</div>"
        f"<p style='margin:4px 0 0;font-size:12.5px'>{_esc(g['note'])}</p></div>"
        for g in candid["gandanta"]
    ) or "<p class='muted'>No planets or Lagna fall in Water–Fire Gandanta junctions.</p>"

    mb_html = "".join(
        f"<div class='item-card'><div class='item-head'><b>{_esc(m['body'])} ({m['degree']}&deg; {_esc(m['sign'])})</b> "
        f"<span class='badge danger'>Mrityu Bhaga {m['mrityu_degree']}&deg; (orb {m['orb']}&deg;)</span></div>"
        f"<p style='margin:4px 0 0;font-size:12.5px'>{_esc(m['note'])}</p></div>"
        for m in candid["mrityu_bhaga"]
    ) or "<p class='muted'>No planets or Lagna fall within &plusmn;1&deg; of their Mrityu Bhaga degree.</p>"

    # Balarishta & Antidotes
    bal_risks = "".join(f"<li>{_esc(x)}</li>" for x in bal["risks"]) or "<li>No classical BPHS Ch. 9 Balarishta or Dina-Mrityu/Roga triggered.</li>"
    bal_ants = "".join(f"<li>{_esc(x)}</li>" for x in bal["antidotes"]) or "<li>No specific Kendra benefic antidote active; rely on discipline and health routines.</li>"

    # Planetary Conjunctions (Phaladeepika Ch. 18)
    conj_cards = []
    for grp in candid["conjunctions"]:
        st_tag = " <span class='badge indigo'>Stellium</span>" if grp["is_stellium"] else ""
        pair_blocks = "".join(
            f"<div style='margin-top:6px;padding-top:6px;border-top:1px dashed var(--border);font-size:12.5px'>"
            f"<b>{_esc(pr['title'])}</b> <span class='badge warn'>{_esc(pr['intensity'])} ({pr['separation_deg']}&deg;)</span><br>{_esc(pr['reading'])}</div>"
            for pr in grp["pairs"]
        )
        conj_cards.append(
            f"<div class='item-card'><div class='item-head'><b>House {grp['house']} ({_esc(grp['sign'])}): {_esc(', '.join(grp['planets']))}</b>{st_tag}</div>{pair_blocks}</div>"
        )
    conj_html = "".join(conj_cards) or "<p class='muted'>No multi-planet conjunctions in Rasi chart.</p>"
    retro_cards = "".join(
        f"<div class='item-card'><div class='item-head'><b>{_esc(r['planet'])} (R) &mdash; H{r['house']} ({_esc(r['sign'])}, {_esc(r['dignity'])})</b> "
        f"<span class='badge warn'>{_esc(r['motion_state'])} &bull; {r['speed_deg_day']:+.4f}&deg;/d &bull; Chesta {r['chesta_bala']:.1f}V</span></div>"
        f"<p style='margin:5px 0 0;font-size:12.5px'>{_esc(r['reading'])}</p></div>"
        for r in candid.get("retrograde_analysis", [])
    ) or "<p class='muted'>No retrograde physical planets (Mars–Saturn) at birth.</p>"
    rn_list = candid.get("retrograde_nodes") or []
    if rn_list:
        rn_bits = " &bull; ".join(
            f"<b>{n['planet']}</b> ({'Retro' if n['retrograde'] else 'Direct'}, H{n['house']} {n['sign']}, {n['speed_deg_day']:+.4f}&deg;/d)"
            for n in rn_list
        )
        retro_cards += (
            f"<div class='item-card' style='font-size:12.5px'>"
            f"<b>Lunar Nodes (Chhaya Grahas):</b> {rn_bits}. "
            "<span class='muted'>Mean Rahu/Ketu are naturally retrograde (matching AstroSage [R]); unlike Mars–Saturn, nodes have no Shadbala Chesta Bala.</span>"
            "</div>"
        )

    # Complete Classical Reference Tables (BPHS Ch. 3-4 & Phaladeepika Ch. 1-2, 14)
    pl_ref_rows = "".join(
        f"<tr><td><b>{_esc(p['planet'])}</b></td><td>{_esc(p['nature'])}</td><td>{_esc(p['cabinet'])}</td>"
        f"<td>{_esc(p['guna'])} / {_esc(p['element'])}</td><td>{_esc(p['exalt'])} / {_esc(p['debil'])}</td>"
        f"<td>{_esc(p['dhatu'])}</td><td style='font-size:12px'>{_esc(p['diseases'])}</td></tr>"
        for p in candid["planet_encyclopedia"]
    )
    sg_ref_rows = "".join(
        f"<tr><td class='mono'>{s['num']}</td><td><b>{_esc(s['name'])}</b> <span class='muted'>({_esc(s['sanskrit'])})</span></td>"
        f"<td>{_esc(s['lord'])}</td><td>{_esc(s['element'])} / {_esc(s['modality'])}</td>"
        f"<td>{_esc(s['rising'])}</td><td>{_esc(s['body_part'])}</td><td>{_esc(s['dosha'])}</td><td>{_esc(s['badhaka'])}</td></tr>"
        for s in candid["sign_encyclopedia"]
    )

    return (
        f'<div class="card">{guide_html}'
        f'<div class="dasa-banner"><h3 style="margin-bottom:4px">{_esc(candid["headline"])}</h3>'
        f'<p style="margin:0;font-size:13px">{_esc(candid["honesty_pledge"])}</p></div>'
        f'<div class="cheat-grid" style="grid-template-columns:repeat(auto-fit,minmax(190px,1fr))">{flag_cards}</div>'
        '</div>'
        f'<div class="card"><h3>6-Pillar Unfiltered Life Diagnosis (Strengths vs. Hard Truths)</h3>{"".join(pillar_cards)}</div>'
        '<div class="two-col">'
        f'<div class="card"><h3>{tip_fn("Badhaka Sthana & Badhakesh (BPHS Vol. 2 Ch. 50)", "badhaka")}</h3>'
        f'<p style="margin-top:0;font-size:13px">{_esc(badh["summary"])}</p>'
        f'<h3 style="margin-top:14px">{tip_fn("22nd Drekkana (Khara) & 64th Navamsa", "khara")}</h3>'
        f'<div class="item-card" style="font-size:12.5px"><b>22nd Drekkana (Khara):</b> {_esc(trig["khara_22nd_drekkana"]["sign"])} (Lord: <b>{_esc(trig["khara_22nd_drekkana"]["lord"])}</b>)<br>{_esc(trig["khara_22nd_drekkana"]["note"])}</div>'
        f'<div class="item-card" style="font-size:12.5px"><b>64th Navamsa from Moon:</b> {_esc(trig["navamsa_64th_from_moon"]["sign"])} (Lord: <b>{_esc(trig["navamsa_64th_from_moon"]["lord"])}</b>) &bull; <b>From Lagna:</b> {_esc(trig["navamsa_64th_from_lagna"]["sign"])} ({_esc(trig["navamsa_64th_from_lagna"]["lord"])})</div>'
        '</div>'
        f'<div class="card"><h3>{tip_fn("Gandanta", "gandanta")} &amp; {tip_fn("Mrityu Bhaga (Fateful Degrees)", "mrityu_bhaga")}</h3>'
        f'{gand_html}<h3 style="margin-top:14px">Mrityu Bhaga Hits (&plusmn;1&deg;)</h3>{mb_html}</div>'
        '</div>'
        '<div class="two-col">'
        f'<div class="card"><h3>Planetary Conjunctions (Phaladeepika Ch. 18)</h3>{conj_html}</div>'
        f'<div class="card"><h3>Balarishta &amp; Arishta Bhanga (BPHS Ch. 9–10 / Phaladeepika Ch. 13)</h3>'
        f'<p style="margin-top:0"><span class="badge info">{_esc(bal["verdict"])}</span></p>'
        f'<b style="font-size:12px;color:var(--danger-ink)">Classical Risk Factors:</b><ul style="margin:4px 0 10px 18px;font-size:12.5px">{bal_risks}</ul>'
        f'<b style="font-size:12px;color:var(--ok-ink)">Protective Antidotes (Arishta Bhanga):</b><ul style="margin:4px 0 0 18px;font-size:12.5px">{bal_ants}</ul></div>'
        '</div>'
        f'<div class="card"><h3>Retrograde (Vakra) &amp; Planetary Motion Analysis (BPHS Ch. 27 &amp; 43)</h3>{retro_cards}</div>'
        '<details class="card"><summary><b>Complete Classical Book Reference Tables (BPHS Ch. 3–4 &amp; Phaladeepika Ch. 1–2, 14)</b></summary>'
        '<h3 style="margin-top:12px">9 Grahas — Classical Attributes &amp; Disease Governance</h3>'
        '<div style="overflow-x:auto"><table><thead><tr><th>Planet</th><th>Nature</th><th>Cabinet</th><th>Guna / Elem</th><th>Exalt / Debil</th><th>Dhatu</th><th>Health / Disease Governance</th></tr></thead>'
        f'<tbody>{pl_ref_rows}</tbody></table></div>'
        '<h3 style="margin-top:16px">12 Rasis — Classical Attributes, Rising Mode &amp; Body Parts</h3>'
        '<div style="overflow-x:auto"><table><thead><tr><th>#</th><th>Sign (Sanskrit)</th><th>Lord</th><th>Elem / Mod</th><th>Rising</th><th>Kalapurusha Body Part</th><th>Dosha</th><th>Badhaka Sign</th></tr></thead>'
        f'<tbody>{sg_ref_rows}</tbody></table></div></details>'
    )
