"""
Complete 7-Book Classical Library Web UI Tab Builder (v2.21.0).

Surfaces every classical system audited and verified across all 7 books:
  - Books 1 & 2: Brihat Parashara Hora Shastra (BPHS Vols. 1 & 2)
  - Book 3:      P.V.R. Narasimha Rao (Vedic Astrology: An Integrated Approach)
  - Book 4:      Mantreswara's Phaladeepika
  - Book 5:      Varahamihira's Brihat Jataka
  - Books 6 & 7: Dr. B.V. Raman & G.D. Vasudev (How to Judge a Horoscope Vols. 1 & 2)
"""

import html
from .constants import SIGNS, PLANETS_7, PLANETS_9


def _esc(v) -> str:
    return html.escape(str(v), quote=True)


def _kv_grid(items: list) -> str:
    cards = []
    for k, v in items:
        cards.append(
            f'<div class="cheat-card"><div class="muted" style="font-size:10.5px;text-transform:uppercase;font-weight:700">{_esc(k)}</div>'
            f'<div class="cheat-h" style="font-size:13px">{_esc(v)}</div></div>'
        )
    return f'<div class="cheat-grid">{"".join(cards)}</div>'


def _build_bphs_html(d: dict, tip_fn) -> str:
    """Books 1 & 2: BPHS Vols. 1 & 2 classical modules."""
    rays = d["planetary_rays_bphs73"]
    eg = d["elements_gunas_bphs76_77"]
    hora = d["hora_strength_bphs7"]
    subh = d["saptavargaja_subhanka_bphs28"]
    say = d["sayanadi_avasthas_bphs45"]

    ray_rows = []
    for p in PLANETS_7:
        rp = rays["by_planet"][p]
        hp = hora[p]
        sp = subh[p]
        sa = say["by_planet"][p]
        h_cls = "ok" if hp["favorable_hora"] else "neutral"
        s_cls = "ok" if sa["effect_intensity"] == "Full" else ("info" if sa["effect_intensity"] == "Medium" else "neutral")
        ray_rows.append(
            f"<tr><td><b>{p}</b></td>"
            f"<td class='mono'>{rp['net_rays']:.2f} <span class='muted'>({_esc(rp['multiplier_label'])})</span></td>"
            f"<td><span class='badge {h_cls}'>{_esc(hp['hora_lord'])} Hora ({_esc(hp['segment_effect'])})</span></td>"
            f"<td class='mono'><b>{sp['total_subhanka']:.0f}</b> / {sp['total_asubhanka']:.0f}</td>"
            f"<td><b>{_esc(sa['avastha'])}</b> <span class='badge {s_cls}'>{_esc(sa['sub_state'])} ({_esc(sa['effect_intensity'])})</span>"
            f"<div class='muted' style='font-size:11.5px'>{_esc(sa['effect'])}</div></td></tr>"
        )

    v5 = d["vimshottari_5level"]
    rad = d["running_antardasa_bphs52_60"]
    v5_chain = (
        f"<b>MD:</b> {_esc(v5['mahadasa']['lord'])} ({_esc(v5['mahadasa']['start'])} &rarr; {_esc(v5['mahadasa']['end'])}) &bull; "
        f"<b>AD:</b> {_esc(v5['antardasa']['lord'])} &bull; "
        f"<b>PD:</b> {_esc(v5['pratyantar']['lord'])} &bull; "
        f"<b>SD:</b> {_esc(v5['sookshma']['lord'])} &bull; "
        f"<b>Prana:</b> {_esc(v5['prana']['lord'])}"
    )

    pros_rows = []
    d60_map = {x["house"]: x for x in d["bhava_d60_d16"]}
    for bp in d["bhava_prosperity_bphs11"]:
        hn = bp["house"]
        d60i = d60_map.get(hn, {})
        v_cls = "ok" if "Prosperous" in bp["verdict"] else ("danger" if "Afflicted" in bp["verdict"] else "info")
        pros_rows.append(
            f"<tr><td><span class='house-pill'>H{hn}</span></td><td><b>{_esc(bp['lord'])}</b></td>"
            f"<td><span class='badge {v_cls}'>{_esc(bp['verdict'])}</span></td>"
            f"<td style='font-size:12px'>{_esc(d60i.get('d60_deity', '—'))} ({'Benefic' if d60i.get('d60_benefic') else 'Malefic'})</td>"
            f"<td style='font-size:12px'>{_esc('; '.join(bp['prosperity_factors'][:2]) or '—')}</td>"
            f"<td style='font-size:12px'>{_esc('; '.join(bp['affliction_factors'][:2]) or '—')}</td></tr>"
        )

    bphs_yogas = d["bphs_yogas_ch34_42"]["yogas"]
    by_cards = "".join(
        f"<div class='item-card'><div class='item-head'><b>{_esc(y['name'])}</b> "
        f"<span class='badge {'ok' if y.get('nature')=='Benefic' else ('danger' if y.get('nature')=='Challenging' else 'info')}'>Ch. {y.get('chapter','')}</span></div>"
        f"<div style='font-size:12.5px;margin-top:4px'><b>Planets:</b> {_esc(', '.join(y.get('planets', [])))}<br>{_esc(y.get('effect',''))}</div></div>"
        for y in bphs_yogas
    ) or "<p class='muted'>No special BPHS Ch. 34–42 yogas triggered in this chart.</p>"

    kk33 = d["karakamsa_bphs33"]
    kk_findings = "".join(
        f"<li><b>{_esc(f['section'])}:</b> {_esc(f['effect'])}</li>" for f in kk33.get("findings", [])[:8]
    ) or "<li class='muted'>Standard Karakamsa profile.</li>"

    ext_d_items = []
    for dk, dv in d["bphs_extended_dasas"].items():
        if isinstance(dv, dict):
            sys_name = dv.get("system", dk.replace("_", " ").title())
            per = dv.get("periods", [])
            first4 = ", ".join(f"{p.get('sign', p.get('planet','?'))} ({p.get('years','?')}y)" for p in per[:4]) if isinstance(per, list) else str(dv.get("summary", ""))
            ext_d_items.append(f"<tr><td><b>{_esc(sys_name)}</b></td><td style='font-size:12px'>{_esc(first4 or 'Computed')}</td></tr>")

    kc46 = d["kalachakra_effects_bphs46_49"]
    sp_rows = "".join(
        f"<tr><td><b>{p}</b></td><td>{_esc(v['domain'])}</td><td class='mono'>{v['yoga_pinda']} &times; {v['rekhas']} = {v['product']}</td>"
        f"<td>{_esc(v['sensitive_nakshatra'])} <span class='muted'>({', '.join(v['nakshatra_trines'])})</span></td>"
        f"<td>{_esc(v['sensitive_rasi'])}</td></tr>"
        for p, v in d["shodhya_pinda_triggers_bphs70"].items()
    )
    av71 = d["ashtakavarga_longevity_bphs71"]
    sav72 = d["samudaya_ashtakavarga_bphs72"]
    ls72 = sav72["life_stages_v9_10"]

    lm44 = d["longevity_marakas_bphs43_44"]
    mh44 = lm44["maraka_hierarchy_ch44"]
    tm44 = lm44["tara_marakas_ch44"]
    asc79 = d["asceticism_bphs79"]
    cur83 = d["curses_bphs83"]
    bd85 = d["inauspicious_births_bphs85_94"]
    fem80 = d.get("female_horoscopy_bphs80")

    fem_html = ""
    if fem80:
        fem_html = (
            "<div class='item-card' style='margin-top:10px'><div class='item-head'><b>BPHS Ch. 80 Female Horoscopy (Stri Jataka)</b>"
            f"<span class='badge info'>Ref: {_esc(fem80.get('stronger_reference',''))}</span></div>"
            f"<div style='font-size:12.5px;margin-top:4px'><b>Polarity:</b> {_esc(fem80.get('lagna_moon_polarity_v5_7',''))}<br>"
            f"<b>Trimsamsa:</b> {_esc(fem80.get('trimsamsa_reading_v8_16',''))}<br>"
            f"<b>7th House Rasi / D-9:</b> {_esc(fem80.get('spouse_h7_rasi_v22_25',''))} / {_esc(fem80.get('spouse_h7_navamsa_v22_25',''))}</div></div>"
        )

    curse_html = "".join(
        f"<div class='item-card'><div class='item-head'><b>{_esc(c['curse_type'])}</b> <span class='badge warn'>{_esc(c['source'])}</span></div>"
        f"<div style='font-size:12.5px;margin-top:4px'>{_esc(c['detail'])}<br><b>Remedy:</b> {_esc(c['remedy'])}</div></div>"
        for c in cur83.get("curses", [])
    ) or "<span class='badge ok'>No BPHS Ch. 83 Curse Indicators Detected</span>"

    dosha_html = "".join(
        f"<div class='item-card'><div class='item-head'><b>{_esc(x['name'])}</b> <span class='badge warn'>{_esc(x['chapter'])}</span></div>"
        f"<div style='font-size:12.5px;margin-top:4px'>{_esc(x['detail'])}<br><b>Shanti:</b> {_esc(x['remedy'])}</div></div>"
        for x in bd85.get("doshas", [])
    ) or "<span class='badge ok'>No BPHS Ch. 85–94 Inauspicious Birth Doshas</span>"

    prav_html = "".join(
        f"<li><b>{_esc(y['holy_order'])}</b> ({_esc(y['rule'])} — {_esc(y['status'])})</li>"
        for y in asc79.get("yogas", [])
    ) or "<li class='muted'>No BPHS Ch. 79 Pravrajya Yoga triggered.</li>"

    return (
        '<div class="card classical-book-card" data-book="bphs">'
        '<div class="sec-bar"><h3 style="margin:0">&#128220; Books 1 &amp; 2: Brihat Parashara Hora Shastra (BPHS Vols. 1 &amp; 2)</h3>'
        '<span class="badge info">97 Chapters Audited</span></div>'
        + _kv_grid([
            ("Total Planetary Rays (Ch. 73)", f"{rays['total_rays']:.2f} ({rays['tier_interpretation']})"),
            ("Dominant Element (Ch. 76)", f"{eg['dominant_element']} ({eg['dominant_planet']})"),
            ("Dominant Guna (Ch. 77)", f"{eg['dominant_guna']} (S:{eg['guna_scores']['Sattwa']:.2f} R:{eg['guna_scores']['Rajas']:.2f} T:{eg['guna_scores']['Tamas']:.2f})"),
            ("AV Longevity (Ch. 71)", f"{av71['total_years']:.2f} yrs"),
            ("Kalachakra Deha / Jeeva", f"{kc46['deha_sign']} / {kc46['jeeva_sign']}"),
            ("Running AD Verdict (Ch. 52-60)", rad["verdict"]),
        ])
        + f'<div class="item-card" style="margin-top:12px"><b>5-Level Vimshottari (Ch. 46–60):</b> {v5_chain}<br>'
        f'<span class="muted" style="font-size:12px">Running AD Remedy: {_esc(rad.get("remedial_measure",""))}</span></div>'
        + '<details open style="margin-top:12px"><summary><b>Planetary Rays (Ch. 73), Hora Strength (Ch. 7), Saptavargaja Subhanka (Ch. 28) &amp; Sayanadi Avasthas (Ch. 45)</b></summary>'
        + '<div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Net Rays</th><th>Hora Strength</th><th>Subhanka / Asubhanka</th><th>Sayanadi Avastha &amp; Effect</th></tr></thead>'
        + f'<tbody>{"".join(ray_rows)}</tbody></table></div></details>'
        + '<details style="margin-top:10px"><summary><b>12-House Prosperity &amp; D-60 Deity Audit (BPHS Ch. 11)</b></summary>'
        + '<div class="tbl-wrap"><table><thead><tr><th>H</th><th>Lord</th><th>Verdict</th><th>D-60 Deity</th><th>Prosperity Factors</th><th>Affliction Factors</th></tr></thead>'
        + f'<tbody>{"".join(pros_rows)}</tbody></table></div></details>'
        + f'<details style="margin-top:10px"><summary><b>BPHS Ch. 34–42 Yogas ({len(bphs_yogas)}), Karakamsa (Ch. 33) &amp; Paraspara Yogakarakas ({len(d["paraspara_yogakarakas_bphs32"])})</b></summary>'
        + f'<div class="two-col" style="margin-top:8px">{by_cards}</div>'
        + f'<div class="item-card" style="margin-top:8px"><b>Karakamsa ({_esc(kk33["karakamsa_sign"])}) &amp; AmK D-9 ({_esc(kk33["amk_d9_sign"])}):</b><ul style="margin:6px 0 0 18px;font-size:12.5px">{kk_findings}</ul></div></details>'
        + '<details style="margin-top:10px"><summary><b>BPHS Extended Dasas (Kala, Chakra, Sthira, Yogardha, Karaka, Mandooka &amp; More)</b></summary>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Dasa System</th><th>Initial Sequence</th></tr></thead><tbody>{"".join(ext_d_items)}</tbody></table></div></details>'
        + '<details style="margin-top:10px"><summary><b>Shodhya Pinda Transit Triggers (Ch. 70) &amp; Samudaya AV Life Stages (Ch. 72)</b></summary>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Domain</th><th>Pinda &times; Rekhas</th><th>Sensitive Nakshatra (Trines)</th><th>Sensitive Rasi</th></tr></thead><tbody>{sp_rows}</tbody></table></div>'
        + f'<p style="font-size:12.5px;margin-top:8px"><b>Life Stages (Ch. 72):</b> Childhood H1–4: {_esc(ls72["childhood_h1_4"]["verdict"])} | Youth H5–8: {_esc(ls72["youth_h5_8"]["verdict"])} | Old Age H9–12: {_esc(ls72["old_age_h9_12"]["verdict"])}</p></details>'
        + '<details style="margin-top:10px"><summary><b>Marakas (Ch. 44), Asceticism (Ch. 79), Curses (Ch. 83), Birth Doshas (Ch. 85–94) &amp; Female Horoscopy</b></summary>'
        + f'<div class="item-card" style="margin-top:8px"><b>Ch. 44 Maraka Hierarchy:</b> Primary H2={_esc(", ".join(mh44["primary_h2"]) or "—")} | Secondary H7={_esc(", ".join(mh44["secondary_h7"]) or "—")} | Tertiary H8/3/12={_esc(", ".join(mh44["tertiary_h8_h3_h12"]) or "—")}<br>'
        + f'<b>Tara Marakas:</b> Vipat(3rd)={_esc(tm44["short_life_vipat_3rd"]["nakshatra"])} ({_esc(tm44["short_life_vipat_3rd"]["dasa_lord"])}), Pratyak(5th)={_esc(tm44["medium_life_pratyak_5th"]["nakshatra"])}, Vadha(7th)={_esc(tm44["long_life_vadha_7th"]["nakshatra"])}, Vainashika(23rd)={_esc(tm44["vainashika_23rd_star"]["nakshatra"])}</div>'
        + f'<div class="item-card" style="margin-top:8px"><b>Asceticism (Ch. 79):</b><ul style="margin:4px 0 0 18px;font-size:12.5px">{prav_html}</ul></div>'
        + fem_html
        + f'<div class="two-col" style="margin-top:8px"><div><b>Ch. 83 Curses &amp; Shanti:</b><div style="margin-top:6px">{curse_html}</div></div>'
        + f'<div><b>Ch. 85–94 Birth Doshas &amp; Shanti:</b><div style="margin-top:6px">{dosha_html}</div></div></div></details>'
        + '</div>'
    )


def _build_pvr_html(d: dict, tip_fn) -> str:
    """Book 3: P.V.R. Narasimha Rao (Integrated Approach)."""
    ev6 = d["extended_vargas_pvr6"]
    pf13 = d["paaka_family_lagnas_pvr13"]
    rm14 = d["rudra_maheswara_pvr14"]
    py11 = d["pvr_yogas_ch11_13"]
    vv16 = d["vimshottari_variations_pvr16"]
    vnd18 = d["varga_narayana_dasas_pvr18"]
    lk19 = d["lagna_kendradi_rasi_dasa_pvr19"]
    ns22 = d["niryaana_shoola_dasa_pvr22"]
    rs23 = d["relative_shoola_dasas_pvr23"]
    st26 = d["special_taras_pvr26"]
    sb26 = d["sarvatobhadra_pvr26"]
    ff34 = d["fasting_finger_remedies_pvr34"]

    ev_rows = []
    for vk, vd in ev6.items():
        pl_str = ", ".join(f"{p[:2]}:{SIGNS[si][:2]}" for p, si in vd["planets"].items())
        ev_rows.append(
            f"<tr><td><b>{_esc(vk)}</b></td><td>{_esc(vd['name'])}</td><td><b>{SIGNS[vd['asc_sign']]}</b></td>"
            f"<td class='mono' style='font-size:11.5px'>{_esc(pl_str)}</td></tr>"
        )

    vv_rows = []
    for k in ("kshema_4th_star", "utpanna_5th_star", "adhana_8th_star", "lagna_vimshottari"):
        v = vv16.get(k)
        if isinstance(v, dict):
            m3 = ", ".join(f"{m['lord']}({m['start']}..{m['end']})" for m in v.get("mahadasas", [])[:3])
            vv_rows.append(
                f"<tr><td><b>{_esc(v.get('variation', k))}</b></td><td>{_esc(v.get('starting_star', '—'))}</td>"
                f"<td>{_esc(v.get('first_lord', '—'))} ({v.get('balance_years', 0):.2f}y)</td>"
                f"<td style='font-size:11.5px'>{_esc(m3)}</td></tr>"
            )

    dasa_pvr_rows = []
    for vk, vd in vnd18.items():
        p5 = ", ".join(f"{x['sign']}({x['years']}y)" for x in vd.get("periods", [])[:5])
        dasa_pvr_rows.append(f"<tr><td><b>{_esc(vd.get('system', vk))}</b></td><td>Seed: {_esc(vd.get('dasa_seed',''))}</td><td style='font-size:12px'>{_esc(p5)}</td></tr>")
    lk_seq = ", ".join(f"{x['sign']}({x['years']}y)" for x in lk19["periods"][:5])
    dasa_pvr_rows.append(f"<tr><td><b>{_esc(lk19['system'])}</b></td><td>Seed: {_esc(lk19['seed'])} ({_esc(lk19['direction'])})</td><td style='font-size:12px'>{_esc(lk_seq)}</td></tr>")
    ns_seq = ", ".join(f"{x['sign']}({x['years']}y{'*' if x.get('is_trishoola') else ''})" for x in ns22["periods"][:5])
    dasa_pvr_rows.append(f"<tr><td><b>{_esc(ns22['system'])}</b></td><td>Seed: {_esc(ns22['seed'])} ({_esc(ns22['direction'])})</td><td style='font-size:12px'>{_esc(ns_seq)}</td></tr>")
    for rk, rv in rs23.items():
        if isinstance(rv, dict) and "periods" in rv:
            p4 = ", ".join(f"{x['sign']}({x['years']}y)" for x in rv["periods"][:4])
            dasa_pvr_rows.append(f"<tr><td><b>{_esc(rk.replace('_',' ').title())}</b></td><td>Seed: {_esc(rv.get('seed',''))}</td><td style='font-size:12px'>{_esc(p4)}</td></tr>")

    py_cards = "".join(
        f"<div class='item-card'><div class='item-head'><b>{_esc(y['name'])}</b> <span class='badge ok'>{_esc(y['category'])}</span></div>"
        f"<div style='font-size:12.5px;margin-top:4px'><b>Planets:</b> {_esc(', '.join(y['planets']))} &bull; {_esc(y['effect'])}</div></div>"
        for y in py11
    ) or "<p class='muted'>No specialized PVR Ch. 11–13 yogas detected.</p>"

    st_rows = "".join(
        f"<tr><td><b>{_esc(tk)}</b></td><td class='mono'>#{tv['offset_from_janma']}</td><td><b>{_esc(tv['nakshatra'])}</b></td><td style='font-size:12px'>{_esc(tv['meaning'])}</td></tr>"
        for tk, tv in st26["special_taras"].items()
    )

    nr = sb26["natal_references"]
    t32 = rm14["table32_three_pairs"]

    return (
        '<div class="card classical-book-card" data-book="pvr">'
        '<div class="sec-bar"><h3 style="margin:0">&#128216; Book 3: P.V.R. Narasimha Rao &mdash; Integrated Approach</h3>'
        '<span class="badge info">37 Chapters Audited</span></div>'
        + _kv_grid([
            ("Paaka Lagna (Ch. 13)", f"{pf13['paaka_lagna']['sign']} (H{pf13['paaka_lagna']['house']}, Lord {pf13['paaka_lagna']['lord']})"),
            ("Rudra & Trishoola (Ch. 14)", f"{rm14['rudra']} in {rm14['rudra_sign']} ({', '.join(rm14['trishoola_rasis'])})"),
            ("Maheswara (Ch. 14)", f"{rm14['maheswara']} ({rm14['maheswara_basis'][:34]})"),
            ("Table 32 Longevity", f"{t32['category']} (Paramaayush {t32['paramaayush_years_table34']}y)"),
            ("UL Marriage Fasting (Ch. 34)", f"{ff34['marriage_fasting_day']['recommended_weekday']} (UL {ff34['marriage_fasting_day']['upapada_sign']})"),
            ("A10 Career Fasting (Ch. 34)", f"{ff34['career_fasting_day']['recommended_weekday']} (A10 {ff34['career_fasting_day']['rajyapada_sign']})"),
        ])
        + '<details open style="margin-top:12px"><summary><b>Extended Non-Standard Vargas (D-5, D-6, D-8, D-11 — Ch. 6) &amp; PVR Yogas</b></summary>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Varga</th><th>Name</th><th>Lagna</th><th>Planetary Signs</th></tr></thead><tbody>{"".join(ev_rows)}</tbody></table></div>'
        + f'<div class="two-col" style="margin-top:8px">{py_cards}</div></details>'
        + '<details style="margin-top:10px"><summary><b>Vimshottari Variations (Ch. 16), Varga Narayana (Ch. 18), Lagna Kendradi (Ch. 19) &amp; Shoola Dasas (Ch. 22–23)</b></summary>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Vimshottari Variation</th><th>Start Star</th><th>1st Lord &amp; Balance</th><th>First 3 Mahadasas</th></tr></thead><tbody>{"".join(vv_rows)}</tbody></table></div>'
        + f'<div class="tbl-wrap" style="margin-top:8px"><table><thead><tr><th>Rasi / Shoola Dasa</th><th>Seed / Direction</th><th>Sequence (* = Trishoola)</th></tr></thead><tbody>{"".join(dasa_pvr_rows)}</tbody></table></div></details>'
        + '<details style="margin-top:10px"><summary><b>Special Taras, Sarvatobhadra Natal Anchors (Ch. 26) &amp; Purushartha Finger Remedies (Ch. 34)</b></summary>'
        + f'<div class="item-card" style="margin-top:8px"><b>Sarvatobhadra Natal References:</b> Janma Nakshatra={_esc(nr["janma_nakshatra"])} | Lagna={_esc(nr["lagna_rasi"])} | Vara={_esc(nr["janma_vara"])} | Janma Tithi=#{nr["janma_tithi"]["number"]} ({_esc(nr["janma_tithi"]["group"])}) | Karma Tithi=#{nr["karma_tithi"]["number"]} | Dhana Tithi=#{nr["dhana_tithi"]["number"]}</div>'
        + f'<div class="tbl-wrap" style="margin-top:8px"><table><thead><tr><th>Special Tara</th><th>Offset</th><th>Nakshatra</th><th>Signification</th></tr></thead><tbody>{st_rows}</tbody></table></div>'
        + '<p style="font-size:12.5px;margin-top:8px"><b>Purushartha Finger Mapping (Ch. 34):</b> '
        + " &bull; ".join(f"<b>{_esc(k)}:</b> {_esc(v)}" for k, v in ff34["purushartha_finger_mapping"].items())
        + '</p></details>'
        + '</div>'
    )


def _build_phaladeepika_html(d: dict, tip_fn) -> str:
    """Book 4: Mantreswara's Phaladeepika (Ch. 1–28)."""
    av3 = d["phaladeepika_avasthas_pd3"]
    ck4 = d["chandrakriya_pd4"]
    lv5 = d["livelihood_pd5"]["by_reference"]
    y67 = d["phaladeepika_yogas_pd6_7"]
    pr12 = d["progeny_sphutas_pd12"]
    lc13 = d["longevity_checks_pd13"]
    hr15 = d["house_rules_pd15"]
    tv17 = d["transit_vulnerabilities_pd17"]
    cj18 = d["conjunctions_pd18"]
    dq20 = d["dasa_quality_pd20"]
    av24 = d["ashtakavarga_formulas_pd24"]
    pv27 = d["pravrajya_yogas_pd27"]

    av_rows = []
    for p in PLANETS_7:
        a = av3[p]
        dq = dq20["by_planet"][p]
        p_cls = "ok" if a["effect_pct"] >= 60 else ("danger" if a["effect_pct"] <= -60 else "info")
        av_rows.append(
            f"<tr><td><b>{p}</b></td><td>{_esc(a['avastha'])}</td>"
            f"<td class='mono'><span class='badge {p_cls}'>{a['effect_pct']:+d}%</span></td>"
            f"<td>{_esc(dq['dasa_class_v56'])}</td><td>{_esc(dq['result_timing_v33'])}</td>"
            f"<td class='mono'>{dq['dignity_yield_pct_v30']}%</td></tr>"
        )

    lv_rows = "".join(
        f"<tr><td><b>{_esc(rn)}</b></td><td>{_esc(rv['tenth_sign'])} ({_esc(rv['tenth_lord'])})</td>"
        f"<td>{_esc(rv['tenth_lord_d9_sign'])} (<b>{_esc(rv['tenth_lord_d9_lord'])}</b>)</td>"
        f"<td style='font-size:12px'>{_esc(rv['livelihood_indication'])}</td></tr>"
        for rn, rv in lv5.items()
    )

    y_cards = "".join(
        f"<div class='item-card'><div class='item-head'><b>{_esc(y['name'])}</b> <span class='badge info'>{_esc(y['source'])}</span></div>"
        f"<div style='font-size:12.5px;margin-top:4px'><b>Planets:</b> {_esc(', '.join(y['planets']))} &bull; {_esc(y['effect'])}</div></div>"
        for y in (y67 + pv27)
    ) or "<p class='muted'>No Mantreswara Ch. 6–7 or Ch. 27 yogas triggered.</p>"

    cj_cards = "".join(
        f"<li><b>{_esc(' + '.join(c['planets']))}</b> in {_esc(c['sign'])} (H{c['house']}): {_esc(c['effect'])}</li>"
        for c in cj18
    ) or "<li class='muted'>No two-planet Rasi conjunctions present.</li>"

    vg = lc13["vishaghatika"]
    fp24 = av24["financial_prosperity_v38"]
    sa24 = av24["sav_event_ages_v41_43"]

    return (
        '<div class="card classical-book-card" data-book="phaladeepika">'
        '<div class="sec-bar"><h3 style="margin:0">&#128215; Book 4: Mantreswara\'s Phaladeepika</h3>'
        '<span class="badge info">28 Chapters Audited</span></div>'
        + _kv_grid([
            ("Chandrakriya # (Ch. 4)", f"#{ck4['chandrakriya']['number']} — {ck4['chandrakriya']['effect']}"),
            ("Chandra Avastha # (Ch. 4)", f"#{ck4['chandra_avastha']['number']} — {ck4['chandra_avastha']['effect']}"),
            ("Chandravela # (Ch. 4)", f"#{ck4['chandravela']['number']} — {ck4['chandravela']['effect']}"),
            ("Beeja Sphuta (Male, Ch. 12)", f"{pr12['beeja_sphuta_male']['formatted']} (D-9 {pr12['beeja_sphuta_male']['navamsa']} — {pr12['beeja_sphuta_male']['fecundity']})"),
            ("Kshetra Sphuta (Female, Ch. 12)", f"{pr12['kshetra_sphuta_female']['formatted']} (D-9 {pr12['kshetra_sphuta_female']['navamsa']} — {pr12['kshetra_sphuta_female']['fecundity']})"),
            ("Santhana Tithi (Ch. 12)", f"#{pr12['santhana_tithi']['tithi_number']} ({pr12['santhana_tithi']['paksha']} — {pr12['santhana_tithi']['verdict']})"),
        ])
        + '<details open style="margin-top:12px"><summary><b>Pradeepta Avasthas with % Yields (Ch. 3) &amp; Arohini/Avarohini Dasa Quality (Ch. 20)</b></summary>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Pradeepta Avastha (Ch. 3)</th><th>Yield</th><th>Dasa Class (Ch. 20)</th><th>Timing</th><th>Dignity %</th></tr></thead><tbody>{"".join(av_rows)}</tbody></table></div>'
        + (f'<p style="font-size:12.5px;margin-top:6px"><b>Ch. 20 v.24 Sequence Cautions:</b> {_esc("; ".join(dq20["sequence_cautions_v24"]))}</p>' if dq20.get("sequence_cautions_v24") else "")
        + '</details>'
        + '<details style="margin-top:10px"><summary><b>10th-Lord Navamsa Livelihood (Ch. 5) &amp; Two-Planet Conjunctions (Ch. 18)</b></summary>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Reference</th><th>10th Sign / Lord</th><th>10th-Lord Navamsa</th><th>Prescribed Livelihood (Ch. 5)</th></tr></thead><tbody>{lv_rows}</tbody></table></div>'
        + f'<div class="item-card" style="margin-top:8px"><b>Two-Planet Conjunctions (Ch. 18):</b><ul style="margin:4px 0 0 18px;font-size:12.5px">{cj_cards}</ul></div></details>'
        + f'<details style="margin-top:10px"><summary><b>Mantreswara Yogas, 5 Neechabhangas &amp; Pravrajya Yogas ({len(y67) + len(pv27)} detected — Ch. 6, 7 &amp; 27)</b></summary>'
        + f'<div class="two-col" style="margin-top:8px">{y_cards}</div></details>'
        + '<details style="margin-top:10px"><summary><b>Longevity Checks (Ch. 13), Preventive Sphutas (Ch. 17), House Rules (Ch. 15) &amp; Horasara AV (Ch. 24)</b></summary>'
        + '<div class="item-card" style="margin-top:8px;font-size:12.5px">'
        + f'<b>Vishaghatika (Ch. 13 v.8):</b> {_esc(vg["nakshatra"])} {vg["elapsed_ghatikas"]} gh (Window {_esc(vg["visha_window_ghatikas"])} gh) &rarr; {"ACTIVE" if vg["in_vishaghatika"] else "Clear"} | Dinamrityu={"Yes" if lc13["dinamrityu_active"] else "No"} | Dinaroga={"Yes" if lc13["dinaroga_active"] else "No"}<br>'
        + f'<b>3-Pair Divisional (v.14):</b> D-3={_esc(lc13["three_divisional_pairs_v14"]["pair_A_D3"])}, D-9={_esc(lc13["three_divisional_pairs_v14"]["pair_B_D9"])}, D-12={_esc(lc13["three_divisional_pairs_v14"]["pair_C_D12"])} | <b>Saturn Longevity Point (v.18):</b> {_esc(lc13["saturn_longevity_point_v18"]["formatted"])}<br>'
        + f'<b>Ch. 17 22nd Drekkana:</b> {_esc(tv17["khar_22nd_drekkana_sign"])} (Lord {_esc(tv17["khar_22nd_drekkana_lord"])}) | <b>Ch. 15 Sambandhas:</b> {len(hr15["five_fold_sambandhas_v30"])} active pairs<br>'
        + f'<b>Ch. 24 AV Prosperity Ratio (H11&gt;H10, H12&lt;H11, H1&gt;H12):</b> {"Satisfied" if fp24["satisfied"] else "Not Fully Met"} (H1:{fp24["sav_h1_h10_h11_h12"]["H1"]}, H10:{fp24["sav_h1_h10_h11_h12"]["H10"]}, H11:{fp24["sav_h1_h10_h11_h12"]["H11"]}, H12:{fp24["sav_h1_h10_h11_h12"]["H12"]}) | <b>AV Ayurdaya:</b> {av24["ashtakavarga_ayurdaya_v27_32"]["total_years"]}y | <b>Auspicious Benefic SAV Age:</b> {sa24["benefic_auspicious_age"]}y<br>'
        + f'<b>Santhana Tithi Remedy (Ch. 12):</b> {_esc(pr12["santhana_tithi"]["remedy"])} | <b>Progeny Trigger Star (v.27):</b> {_esc(pr12["progeny_dasa_trigger_v27"]["nakshatra"])} ({_esc(pr12["progeny_dasa_trigger_v27"]["dasa_lord"])})'
        + '</div></details>'
        + '</div>'
    )


def _build_brihat_jataka_html(d: dict, tip_fn) -> str:
    """Book 5: Varahamihira's Brihat Jataka (Ch. 1–28)."""
    bc6 = d["balarishta_cancellations_bj6"]
    ay7 = d["ayurdaya_systems_bj7"]
    vd8 = d["varahamihira_dasa_bj8"]
    sv9 = d["sav_sections_vastu_bj9"]
    vk = d["varga_karaka_bj15_22"]
    ds27 = d["rising_drekkana_swarupa_bj27"]

    ay_rows = []
    for p in PLANETS_7:
        ay_rows.append(
            f"<tr><td><b>{p}</b></td>"
            f"<td class='mono'>{ay7['pindayurdaya_bj7']['by_planet'][p]:.2f}y</td>"
            f"<td class='mono'>{ay7['satyacharya_amsayurdaya_bj7']['by_planet'][p]:.2f}y</td>"
            f"<td class='mono'>{ay7['jeevasarma_ayurdaya_bj7']['by_planet'][p]:.2f}y</td></tr>"
        )
    ay_rows.append(
        f"<tr><td><b>Lagna</b></td>"
        f"<td class='mono'>{ay7['pindayurdaya_bj7']['lagna_navamsa_years']:.2f}y <span class='muted'>(Sign {ay7['pindayurdaya_bj7']['lagna_sign_years']:.2f}y)</span></td>"
        f"<td class='mono'>{ay7['satyacharya_amsayurdaya_bj7']['lagna_amsa_years']:.2f}y</td>"
        f"<td class='mono'>{ay7['pindayurdaya_bj7']['lagna_navamsa_years']:.2f}y</td></tr>"
    )
    ay_rows.append(
        f"<tr style='font-weight:700'><td>TOTAL</td>"
        f"<td class='mono'>{ay7['pindayurdaya_bj7']['total_years_navamsa_lagna']:.2f}y</td>"
        f"<td class='mono'>{ay7['satyacharya_amsayurdaya_bj7']['total_years']:.2f}y</td>"
        f"<td class='mono'>{ay7['jeevasarma_ayurdaya_bj7']['total_years']:.2f}y</td></tr>"
    )

    vd_rows = []
    for md in vd8["dasas"]:
        ad_str = ", ".join(f"{a['lord']} ({a['years']:.2f}y)" for a in md["antardasas"])
        vd_rows.append(f"<tr><td><b>{_esc(md['lord'])}</b></td><td class='mono'>{md['years']:.2f}y</td><td style='font-size:12px'>{_esc(ad_str)}</td></tr>")

    vastu_rows = "".join(
        f"<tr><td><b>{p}</b></td><td>{_esc(v['room'])}</td><td><b>{_esc(v['best_direction'])}</b></td><td class='mono'>{v['trikona_bindus']}</td></tr>"
        for p, v in sv9["vastu_room_directions"].items()
    )

    ls9 = sv9["three_life_sections"]
    cnt21 = vk["varga_dignity_counts_bj21"]
    canc_html = "".join(f"<li>{_esc(x)}</li>" for x in bc6["cancellations"]) or "<li class='muted'>No special Ch. 6 Balarishta Bhanga triggers active.</li>"

    return (
        '<div class="card classical-book-card" data-book="brihat_jataka">'
        '<div class="sec-bar"><h3 style="margin:0">&#128213; Book 5: Varahamihira\'s Brihat Jataka</h3>'
        '<span class="badge info">28 Chapters Audited</span></div>'
        + _kv_grid([
            ("Rising Drekkana Swarupa (Ch. 27)", f"#{ds27['index_1_to_36']} {ds27['label']} (Lord {ds27['lord']} — {', '.join(ds27['tags'])})"),
            ("Janma Nakshatra (Ch. 16)", vk["janma_nakshatra_bj16"]["nakshatra"]),
            ("Varahamihira Pindayu (Ch. 7)", f"{ay7['pindayurdaya_bj7']['total_years_navamsa_lagna']:.2f}y (Navamsa Lagna)"),
            ("Satyacharya Amsayu (Ch. 7)", f"{ay7['satyacharya_amsayurdaya_bj7']['total_years']:.2f}y"),
            ("Varahamihira Dasa Seed (Ch. 8)", f"{vd8['strongest_initiator']} (Lagna Dasa: {vd8['lagna_dasa_quality_v8']})"),
            ("SAV Strongest Life Section (Ch. 9)", f"{ls9['strongest_section']} (Early:{ls9['early_Pi_Ge']} Mid:{ls9['middle_Cn_Li']} Late:{ls9['late_Sc_Aq']})"),
        ])
        + '<div class="item-card" style="margin-top:12px;font-size:12.5px">'
        + f'<b>Drekkana Swarupa Iconography (Ch. 27):</b> {_esc(ds27["iconography"])}<br>'
        + f'<b>Moon in {_esc(vk["janma_nakshatra_bj16"]["nakshatra"])} (Ch. 16):</b> {_esc(vk["janma_nakshatra_bj16"]["delineation"])}<br>'
        + f'<b>Ch. 21 Dignity Counts:</b> Own={cnt21["own_sign_count"]} | Friendly={cnt21["friendly_sign_count"]} | Enemy/Debil={cnt21["enemy_or_debil_count"]} | '
        + f'<b>Ch. 22 Kendra Karakas:</b> {_esc(", ".join(vk["karaka_planets_bj22"]["kendra_dignified_karakas"]) or "None")}</div>'
        + '<details open style="margin-top:12px"><summary><b>Three Classical Ayurdaya Systems (Ch. 7: Pinda, Satyacharya Amsa &amp; Jeevasarma)</b></summary>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Body</th><th>Varahamihira Pindayu</th><th>Satyacharya Amsayu</th><th>Jeevasarma Ayurdaya</th></tr></thead><tbody>{"".join(ay_rows)}</tbody></table></div></details>'
        + '<details style="margin-top:10px"><summary><b>Varahamihira Ayurdaya Dasa (Ch. 8 — Exact 1 : 1/2 : 1/3 : 1/7 : 1/4 Antardasa Shares)</b></summary>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Mahadasa Lord</th><th>Years</th><th>Antardasa Breakdown</th></tr></thead><tbody>{"".join(vd_rows)}</tbody></table></div></details>'
        + '<details style="margin-top:10px"><summary><b>BAV Vastu Room Directions (Ch. 9) &amp; Balarishta Cancellations (Ch. 6)</b></summary>'
        + f'<div class="two-col" style="margin-top:8px"><div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Room</th><th>Best Direction</th><th>Trikona Bindus</th></tr></thead><tbody>{vastu_rows}</tbody></table></div>'
        + f'<div class="item-card"><b>Ch. 6 Balarishta Bhanga Protections ({bc6["cancellation_count"]} active):</b><ul style="margin:6px 0 0 18px;font-size:12.5px">{canc_html}</ul></div></div></details>'
        + '</div>'
    )


def _build_raman_html(d: dict, tip_fn) -> str:
    """Books 6 & 7: Dr. B.V. Raman & Gayatri Devi Vasudev (How to Judge a Horoscope Vols. 1 & 2)."""
    tm1 = d["timing_marakas_raman1"]
    ws1 = d["wealth_siblings_raman1"]
    evp1 = d["edu_vehicles_progeny_raman1"]
    med1 = d["medical_ayurveda_raman1"]
    du2 = d["dosha_units_raman2"]
    mt2 = d["marriage_timing_raman2"]
    cm2 = d["chidra_maraka_units_raman2"]
    ft2 = d["foreign_travel_father_raman2"]
    pr2 = d["profession_raman2"]
    ge2 = d["gains_expenses_moksha_raman2"]

    h12_map = {}
    h12_map.update(tm1["house_timing_influencers_H1_H6"])
    h12_map.update(ge2["house_timing_influencers_H7_H12"])
    h12_rows = []
    for hn in range(1, 13):
        hi = h12_map[f"H{hn}"]
        h12_rows.append(
            f"<tr><td><span class='house-pill'>H{hn}</span></td><td><b>{_esc(hi['lord'])}</b></td>"
            f"<td>{_esc(', '.join(hi['occupants']) or '—')}</td>"
            f"<td>{_esc(', '.join(hi['aspecting_house']) or '—')}</td>"
            f"<td>{_esc(hi['lord_from_moon'])} / {_esc(hi['karaka'])}</td>"
            f"<td><b>{_esc(', '.join(hi['primary_timing_planets']))}</b></td></tr>"
        )

    du_rows = []
    for ref_n, ref_d in du2["by_reference"].items():
        c_str = ", ".join(f"{c['planet']}(H{c['house']}, {c['units']}u)" for c in ref_d["contributors"]) or "None"
        du_rows.append(f"<tr><td><b>{_esc(ref_n)}</b></td><td class='mono'><b>{ref_d['subtotal_units']}</b></td><td style='font-size:12px'>{_esc(c_str)}</td></tr>")

    mk_rows = "".join(
        f"<tr><td><b>{_esc(m['planet'])}</b></td><td class='mono'><b>{m['units']}</b></td><td style='font-size:11.5px'>{_esc('; '.join(m['reasons'][:4]))}</td></tr>"
        for m in cm2["maraka_power_units_chart35_method"][:7]
    )

    indu = ws1["indu_lagna_wealth_ch5"]
    fy = ws1["financial_turning_years_ch5"]
    np6 = ws1["nakshatra_parivartana_ch6"]
    cg = cm2["seven_chidra_grahas_p111"]
    m3 = tm1["marakas_three_tier_ch3"]
    ms_c9 = med1["mental_stress_caution_patterns_ch9"]
    tara_str = ", ".join(f"H{t['house']} {t['lord']} ({t['tara']})" for t in tm1["tara_cautions_on_lords_ch4"]) or "None"

    return (
        '<div class="card classical-book-card" data-book="raman">'
        '<div class="sec-bar"><h3 style="margin:0">&#128217; Books 6 &amp; 7: Dr. B.V. Raman &amp; G.D. Vasudev &mdash; How to Judge a Horoscope (Vols. 1 &amp; 2)</h3>'
        '<span class="badge info">17 Chapters Audited (All 12 Houses)</span></div>'
        + _kv_grid([
            ("Indu Lagna Wealth (Vol. 1 Ch. 5)", f"{indu['indu_sign']} — {indu['grade'][:36]}"),
            ("Primary Vocational Planet (Vol. 2 Ch. 14)", f"{pr2['primary_vocational_planet']} ({pr2['career_category']})"),
            ("Kuja/Malefic Dosha Units (Vol. 2 p. 64)", f"{du2['total_dosha_units']}u total (Lagna {du2['lagna_dosha_units']}u)"),
            ("Ayurvedic Constitution (Vol. 1 Ch. 9)", f"{med1['dominant_planet_constitution']['strongest_planet']} — {med1['dominant_planet_constitution']['tridosha'][:30]}"),
            ("Paradesa / Jalapathana Sahams", f"{ft2['paradesa_saham_p229']['sign']} / {ft2['jalapathana_saham_p230']['sign']}"),
            ("5th-House Emotional Tattva", f"{evp1['fifth_house_tattva_ch8']['element']} ({evp1['fifth_house_tattva_ch8']['sign']})"),
        ])
        + '<details open style="margin-top:12px"><summary><b>Profession (Vol. 2 Ch. XIV), Foreign Travel (Ch. XIII) &amp; Indu Lagna Wealth (Vol. 1 Ch. V–VI)</b></summary>'
        + '<div class="two-col" style="margin-top:8px">'
        + f'<div class="item-card" style="font-size:12.5px"><b>3-Case Vocational Determinant:</b> {_esc(pr2["determinant_case_p246"])}<br>'
        + f'<b>Anchor:</b> {_esc(pr2["strongest_reference_anchor"])} &rarr; H10 {_esc(pr2["tenth_sign_from_anchor"])} (Lord {_esc(pr2["tenth_lord"])}, D-9 {_esc(pr2["tenth_lord_d9_lord"])})<br>'
        + f'<b>Profile:</b> {_esc(pr2["vocational_profile"])}<br>'
        + f'<b>H10 Element / Modality:</b> {_esc(pr2["h10_element_style"])} {_esc(pr2["h10_modality_style"])}<br>'
        + f'<b>Karakamsa Career Clue:</b> {_esc(pr2["karakamsa_career_clue_p278"])}</div>'
        + f'<div class="item-card" style="font-size:12.5px"><b>Indu Lagna ({_esc(indu["indu_sign"])}):</b> {_esc(indu["grade"])}<br>'
        + f'<b>Wealth-Giving Dasas:</b> {_esc(", ".join(indu["wealth_giving_dasas"]) or "—")}<br>'
        + f'<b>Drekkana #{fy["drekkana_1_to_3"]} Turning-Point Ages:</b> {_esc(", ".join(str(x) for x in fy["important_years"]))}<br>'
        + f'<b>Subtle Nakshatra Parivartana:</b> {_esc("; ".join(x["note"] for x in np6) or "None")}<br>'
        + f'<b>Homeland vs. Foreign Residence:</b> {_esc(ft2["homeland_vs_abroad_p218"]["verdict"])}<br>'
        + f'<b>Foreign Travel Purposes:</b> {_esc("; ".join(ft2["foreign_travel_purposes_p218"]))}</div></div></details>'
        + '<details style="margin-top:10px"><summary><b>Marriage Timing, Kuja Dosha Units (Vol. 2 Ch. XI), Education, Vahana &amp; Progeny (Vol. 1 Ch. VII–VIII)</b></summary>'
        + '<div class="two-col" style="margin-top:8px">'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Dosha Frame</th><th>Units</th><th>Contributors</th></tr></thead><tbody>{"".join(du_rows)}</tbody></table>'
        + f'<div class="item-card" style="margin-top:8px;font-size:12px"><b>Marriage Jupiter Transit Points (p. 19):</b> L1+L7 = {_esc(mt2["jupiter_transit_points_p19"]["L1_plus_L7"]["formatted"])} | Moon+L7 = {_esc(mt2["jupiter_transit_points_p19"]["Moon_plus_L7"]["formatted"])}<br>'
        + f'<b>Delay Flags:</b> {_esc("; ".join(mt2["delay_indicators"]) or "None")}</div></div>'
        + f'<div class="item-card" style="font-size:12.5px"><b>Education Aptitudes (Ch. 7):</b> {_esc("; ".join(evp1["education_aptitudes_ch7"]) or "General")}<br>'
        + f'<b>Vahana (Vehicle) Yogas:</b> {_esc("; ".join(evp1["vahana_yogas_ch7_10"]) or "Standard")}<br>'
        + f'<b>5th-House Tattva:</b> {_esc(evp1["fifth_house_tattva_ch8"]["temperament"])}<br>'
        + f'<b>Progeny Navamsa Indicator:</b> 5th lord {_esc(evp1["progeny_navamsa_indicator_ch8"]["fifth_lord"])} ({evp1["progeny_navamsa_indicator_ch8"]["navamsas_gained"]} Navamsas &times; {evp1["progeny_navamsa_indicator_ch8"]["multiplier"]})<br>'
        + f'<b>Bhavartha Ratnakara H12 Karaka Fortune (Vol. 2 p. 422):</b> {_esc("; ".join(ge2["bhavartha_ratnakara_h12_fortunes_p422"]) or "No natural Karaka in H12")}<br>'
        + f'<b>Moksha / Spiritual Yogas (Vol. 2 p. 422):</b> {_esc("; ".join(ge2["moksha_spiritual_yogas_p422"]) or "None")}</div></div></details>'
        + '<details style="margin-top:10px"><summary><b>Complete 12-House 5-Factor Timing Influencer Map (Vols. 1 &amp; 2, Houses 1–12)</b></summary>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>H</th><th>Lord</th><th>Occupants</th><th>Aspectors</th><th>Moon-Lord / Karaka</th><th>Top Dasa/Bhukti Activators</th></tr></thead><tbody>{"".join(h12_rows)}</tbody></table></div>'
        + f'<p style="font-size:12px;margin-top:6px"><b>Vipat/Pratyak/Naidhana Tara Cautions on H1–H6 Lords:</b> {_esc(tara_str)} | '
        + f'<b>Dwirdwadasa (2/12) Pairs:</b> {tm1["dwirdwadasa_2_12_pairs"]["count"]} pairs</p></details>'
        + '<details style="margin-top:10px"><summary><b>7 Chidra Grahas, Chart 35 Maraka Power Units (Vol. 2 Ch. XII) &amp; Ayurvedic Medical Screening (Vol. 1 Ch. IX)</b></summary>'
        + '<div class="two-col" style="margin-top:8px">'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Maraka Units</th><th>Sources (Rasi/D-9 Lagna &amp; Moon)</th></tr></thead><tbody>{mk_rows}</tbody></table></div>'
        + f'<div class="item-card" style="font-size:12.5px"><b>7 Chidra Grahas (Vol. 2 p. 111):</b> L8={_esc(cg["1_eighth_lord"])}, H8 Occ={_esc(", ".join(cg["2_eighth_occupants"]) or "—")}, 22nd Drek={_esc(cg["4_22nd_drekkana_lord"])}, <b>64th Navamsa from Moon={_esc(cg["6_64th_navamsa_from_moon_lord"])}</b>, Bitter Enemies={_esc(", ".join(cg["7_bitter_enemies_of_L8"]) or "—")}<br>'
        + f'<b>3-Tier Marakas (Vol. 1 Ch. 3):</b> Primary L2/L7={_esc(", ".join(m3["primary"]["lords_of_H2_and_H7"]))} (Mal Assoc: {_esc(", ".join(m3["primary"]["malefic_associates_of_L2_L7_strongest"]) or "—")}) | Tertiary Weakest={_esc(m3["tertiary"]["weakest_planet_in_chart"])}<br>'
        + f'<b>Ayurvedic Disease Seat (Ch. 9):</b> {_esc(med1["lagna_disease_seat_ch9"])} | Dominant Organ: {_esc(med1["dominant_planet_constitution"]["governed_organ"])}<br>'
        + f'<b>Preventive Mental-Stress Patterns:</b> {_esc("; ".join(ms_c9["patterns_triggered"]) or "None triggered")} (Jupiter Antidote: {"Present" if ms_c9["jupiter_antidote_present"] else "Absent"})</div></div></details>'
        + '</div>'
    )


def build_classical_library_tab_html(d: dict, guide_html: str, tip_fn) -> str:
    """Build the complete Classical Library (All 7 Books) interactive tab with book filters and live search."""
    filter_bar = (
        '<div class="card" style="padding:14px 18px">'
        f'{guide_html}'
        '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">'
        '<div style="display:flex;flex-wrap:wrap;gap:6px">'
        '<button type="button" class="tab-btn active cls-bk-btn" onclick="setClassicalBook(this,\'all\')">All 7 Books</button>'
        '<button type="button" class="tab-btn cls-bk-btn" onclick="setClassicalBook(this,\'bphs\')">BPHS (Vols. 1&ndash;2)</button>'
        '<button type="button" class="tab-btn cls-bk-btn" onclick="setClassicalBook(this,\'pvr\')">PVR Narasimha Rao</button>'
        '<button type="button" class="tab-btn cls-bk-btn" onclick="setClassicalBook(this,\'phaladeepika\')">Phaladeepika</button>'
        '<button type="button" class="tab-btn cls-bk-btn" onclick="setClassicalBook(this,\'brihat_jataka\')">Brihat Jataka</button>'
        '<button type="button" class="tab-btn cls-bk-btn" onclick="setClassicalBook(this,\'raman\')">B.V. Raman (Vols. 1&ndash;2)</button>'
        '</div>'
        '<input id="classicalSearch" type="search" placeholder="Filter classical rules (e.g. Indu, Chandrakriya, Chidra, Vastu, Saham)..." oninput="filterClassical()" style="max-width:360px">'
        '</div></div>'
    )
    return (
        filter_bar
        + _build_bphs_html(d, tip_fn)
        + _build_pvr_html(d, tip_fn)
        + _build_phaladeepika_html(d, tip_fn)
        + _build_brihat_jataka_html(d, tip_fn)
        + _build_raman_html(d, tip_fn)
    )
