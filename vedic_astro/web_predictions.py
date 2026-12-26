"""
Per-Tab Book-Backed Prediction Panel Builders (v2.24.0).

Renders tailored, easy-to-understand classical predictions drawn from all 7 audited books
directly inside every single tab of the Web UI (Tabs 1 through 15).
"""

import html


def _esc(v) -> str:
    return html.escape(str(v), quote=True)


def _pred_card(title: str, subtitle: str, body_html: str, badge: str = "Book Predictions") -> str:
    return (
        '<div class="card pred-panel" style="border-top:3px solid var(--accent,#6c63ff)">'
        f'<div class="sec-bar"><h3 style="margin:0">&#128214; {_esc(title)}</h3>'
        f'<span class="badge ok">{_esc(badge)}</span></div>'
        f'<p class="muted" style="margin:4px 0 12px;font-size:12.5px">{_esc(subtitle)}</p>'
        f'{body_html}</div>'
    )


def render_tab_predictions(preds: dict) -> dict:
    """Return a dict mapping each tab key to its complete HTML prediction panel."""
    out = {}

    # 1. OVERVIEW
    ov = preds["overview"]
    pl_rows = "".join(
        f"<tr><td><b>{_esc(x['planet'])}</b></td><td><span class='house-pill'>H{x['house']}</span> {_esc(x['sign'])}</td>"
        f"<td><span class='badge info'>{_esc(x['dignity'])}</span></td>"
        f"<td style='font-size:12.5px;line-height:1.45'>{_esc(x['prediction'])}</td></tr>"
        for x in ov["planetary_house_predictions"]
    )
    occ_html = (
        "".join(f"<li><b>{_esc(x['planet'])} in Lagna:</b> {_esc(x['prediction'])}</li>" for x in ov["lagna_occupant_predictions"])
        or "<li class='muted'>No planets occupy the 1st house — judge Lagna primarily by its sign, rising Drekkana, and Lagna lord placement.</li>"
    )
    ov_body = (
        '<div class="two-col">'
        f'<div class="item-card"><b>{_esc(ov["lagna_sign"])} Rising — Personality &amp; Physique (B.V. Raman HTJ1 Ch. 4)</b>'
        f'<p style="margin:6px 0 4px;font-size:12.5px;line-height:1.5"><b>Mental Nature:</b> {_esc(ov["lagna_mental"])}</p>'
        f'<p style="margin:4px 0;font-size:12.5px;line-height:1.5"><b>Physical Bearing:</b> {_esc(ov["lagna_physical"])}</p>'
        f'<p style="margin:4px 0 0;font-size:12.5px;line-height:1.5"><b>General Life Pattern:</b> {_esc(ov["lagna_general"])}</p></div>'
        f'<div class="item-card"><b>Moon, Sun, Janma Nakshatra &amp; Rising Drekkana (Brihat Jataka Ch. 16, 17, 18 &amp; 27)</b>'
        f'<p style="margin:6px 0 4px;font-size:12.5px;line-height:1.5">{_esc(ov["moon_sign_prediction"])}</p>'
        f'<p style="margin:4px 0;font-size:12.5px;line-height:1.5">{_esc(ov["sun_sign_prediction"])}</p>'
        f'<p style="margin:4px 0;font-size:12.5px;line-height:1.5"><b>Birth Star:</b> {_esc(ov["janma_nakshatra_prediction"])}</p>'
        f'<p style="margin:4px 0 0;font-size:12.5px;line-height:1.5"><b>Rising Decanate:</b> {_esc(ov["rising_drekkana_prediction"])}</p></div>'
        '</div>'
        f'<div class="item-card" style="margin-top:10px"><b>Planets Rising in Your 1st House (Ascendant):</b><ul style="margin:4px 0 0 18px;font-size:12.5px">{occ_html}</ul></div>'
        '<details open style="margin-top:10px"><summary><b>All 9 Planets in Their Natal Houses — Full Book Predictions (B.V. Raman HTJ Vols. 1–2 &amp; Phaladeepika Ch. 8)</b></summary>'
        f'<div class="tbl-wrap" style="margin-top:6px"><table><thead><tr><th>Planet</th><th>House &amp; Sign</th><th>Dignity</th><th>Classical Prediction</th></tr></thead><tbody>{pl_rows}</tbody></table></div></details>'
    )
    out["overview"] = _pred_card(
        "Full Chart Overview Predictions (B.V. Raman, Brihat Jataka & Phaladeepika)",
        "Your core personality, physical constitution, lunar mind, solar vitality, birth star, and all 9 planetary house placements translated into clear predictions.",
        ov_body, "7-Book Core Portrait",
    )

    # 2. UNFILTERED AUDIT
    ca = preds["candid"]
    conj_li = "".join(
        f"<li><b>{_esc(' + '.join(c['planets']))}</b> in {_esc(c['sign'])} (H{c['house']}): {_esc(c['effect'])} <span class='muted'>({_esc(c['source'])})</span></li>"
        for c in ca["conjunction_predictions_pd18"]
    ) or "<li class='muted'>No tight same-sign planetary conjunctions detected.</li>"
    cur_li = "".join(
        f"<li><b>{_esc(c['curse_type'])}:</b> {_esc(c['detail'])} &rarr; <b>Remedy:</b> {_esc(c['remedy'])}</li>"
        for c in ca["curse_predictions_bphs83"]
    ) or "<li class='muted'>No BPHS Ch. 83 curse combinations present.</li>"
    bd_li = "".join(
        f"<li><b>{_esc(x['name'])}:</b> {_esc(x['detail'])} &rarr; <b>Shanti:</b> {_esc(x['remedy'])}</li>"
        for x in ca["birth_dosha_predictions_bphs85_94"]
    ) or "<li class='muted'>No BPHS Ch. 85–94 inauspicious birth-time doshas detected.</li>"
    ca_body = (
        '<div class="two-col">'
        f'<div class="item-card"><b>Ayurvedic Body Constitution &amp; Preventive Health (B.V. Raman HTJ1 Ch. 9)</b>'
        f'<p style="margin:6px 0;font-size:12.5px;line-height:1.5">{_esc(ca["ayurvedic_health_prediction"])}</p>'
        f'<p style="margin:4px 0 0;font-size:12.5px;line-height:1.5">{_esc(ca["mental_stress_prediction"])}</p></div>'
        f'<div class="item-card"><b>Early-Life Protection &amp; Conjunction Forecast (Brihat Jataka Ch. 6 &amp; Phaladeepika Ch. 18)</b>'
        f'<p style="margin:6px 0;font-size:12.5px;line-height:1.5">{_esc(ca["balarishta_shield_bj6"])}</p>'
        f'<ul style="margin:4px 0 0 18px;font-size:12.5px">{conj_li}</ul></div>'
        '</div>'
        '<div class="two-col" style="margin-top:10px">'
        f'<div class="item-card"><b>Karmic Curses Audit (BPHS Vol. 2 Ch. 83)</b><ul style="margin:4px 0 0 18px;font-size:12.5px">{cur_li}</ul></div>'
        f'<div class="item-card"><b>Birth-Time Doshas Audit (BPHS Vol. 2 Ch. 85–94)</b><ul style="margin:4px 0 0 18px;font-size:12.5px">{bd_li}</ul></div>'
        '</div>'
    )
    out["candid"] = _pred_card(
        "Unfiltered Cross-Book Risk, Health & Karmic Predictions",
        "Direct, non-sugarcoated classical predictions covering Ayurvedic vulnerabilities, conjunction tensions, karmic curses, birth doshas, and protective shields.",
        ca_body, "Candid Forecast",
    )

    # 3. 16+4 DIVISIONAL CHARTS
    vg = preds["vargas"]
    vg_rows = "".join(
        f"<tr><td><b>{_esc(v['varga'])}</b></td><td>{_esc(v['focus'])}</td>"
        f"<td><span class='badge {'ok' if v['tone'].startswith('Strong') else ('warn' if v['tone'].startswith('Challenged') else 'info')}'>{_esc(v['tone'])}</span></td>"
        f"<td style='font-size:12.5px;line-height:1.45'>{_esc(v['prediction'])} <span class='muted'>({_esc(v['source'])})</span></td></tr>"
        for v in vg["by_varga"]
    )
    vg_body = (
        f'<div class="item-card" style="margin-bottom:10px;font-size:12.5px;line-height:1.5"><b>Vargottama &amp; Varga Strength Summary:</b> {_esc(vg["vargottama_prediction"])}<br>{_esc(vg["brihat_jataka_ch21_dignity_summary"])}</div>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Chart</th><th>Life Domain</th><th>Verdict</th><th>Book-Backed Divisional Prediction</th></tr></thead><tbody>{vg_rows}</tbody></table></div>'
    )
    out["vargas"] = _pred_card(
        "Complete Divisional Chart Predictions (All 16 Shodashavarga + 4 PVR Extended Vargas)",
        "Specific life-area forecasts for D-1 through D-60 plus D-5, D-6, D-8, and D-11 evaluating each chart's Lagna lord and natural Karaka (BPHS Ch. 6–7, Brihat Jataka Ch. 21 & PVR Ch. 6).",
        vg_body, "20 Vargas Analyzed",
    )

    # 4. SHADBALA & STRENGTHS
    st = preds["strength"]
    st_rows = "".join(
        f"<tr><td><b>{_esc(x['planet'])}</b></td><td class='mono' style='font-size:11.5px'>{_esc(x['verdict'])}</td>"
        f"<td style='font-size:12.5px;line-height:1.45'>{_esc(x['prediction'])}</td></tr>"
        for x in st["by_planet"]
    )
    st_body = (
        f'<div class="item-card" style="margin-bottom:10px;font-size:13px;line-height:1.55"><b>Overall Strength Diagnosis:</b> {_esc(st["headline_prediction"])}<br>'
        f'<b>Planetary Rays Stature (BPHS Ch. 73):</b> {_esc(st["planetary_rays_prediction"])}</div>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Strength &amp; Yield Metrics</th><th>Predictive Meaning (Shadbala + Sayanadi + Pradeepta)</th></tr></thead><tbody>{st_rows}</tbody></table></div>'
    )
    out["strength"] = _pred_card(
        "Planetary Strength, Bhava Bala & Avastha Predictions (BPHS Ch. 27–28, 45, 73 & Phaladeepika Ch. 3)",
        "Translates your Virupas, Rupas, Ishta/Kashta Phala, Bhava Bala ranks, Sayanadi moods, and Pradeepta % yields into real-world predictive outcomes.",
        st_body, "Strength Forecast",
    )

    # 5. ASHTAKAVARGA
    av = preds["ashtaka"]
    av_body = (
        '<div class="two-col">'
        f'<div class="item-card"><b>House Strength &amp; Life-Stage Predictions (BPHS Ch. 66–72 &amp; Brihat Jataka Ch. 9)</b>'
        f'<p style="margin:6px 0;font-size:12.5px;line-height:1.5">{_esc(av["house_power_prediction"])}</p>'
        f'<p style="margin:4px 0 0;font-size:12.5px;line-height:1.5">{_esc(av["life_stages_prediction"])}</p></div>'
        f'<div class="item-card"><b>Prosperity Ratio, Milestone Ages &amp; Home Vastu (Phaladeepika Ch. 24 &amp; Brihat Jataka Ch. 9)</b>'
        f'<p style="margin:6px 0;font-size:12.5px;line-height:1.5">{_esc(av["prosperity_and_ages_prediction"])}</p>'
        f'<p style="margin:4px 0 0;font-size:12.5px;line-height:1.5">{_esc(av["vastu_prediction"])}</p></div>'
        '</div>'
    )
    out["ashtaka"] = _pred_card(
        "Ashtakavarga Life-Stage, Prosperity, Timing & Vastu Predictions",
        "Complete predictive interpretation of your 337-point SAV chart across BPHS Vol. 2, Phaladeepika Ch. 24, and Varahamihira's Brihat Jataka Ch. 9.",
        av_body, "SAV / BAV Forecast",
    )

    # 6. DASAS
    da = preds["dasas"]
    md_rows = "".join(
        f"<tr><td><b>{_esc(m['lord'])}</b><div class='muted mono' style='font-size:11px'>{_esc(m['span'])}</div></td>"
        f"<td style='font-size:12px'>{_esc(m['house_dignity'])}</td>"
        f"<td style='font-size:12px'>{_esc(m['timing_class'])}</td>"
        f"<td style='font-size:12.5px;line-height:1.45'>{_esc(m['prediction'])}</td></tr>"
        for m in da["mahadasa_predictions"]
    )
    caut_str = "; ".join(da["sequence_cautions_pd20"]) if da["sequence_cautions_pd20"] else "No special Phaladeepika Ch. 20 v.24 sequence cautions."
    da_body = (
        '<div class="two-col" style="margin-bottom:10px">'
        f'<div class="item-card"><b>Active 5-Level Vimshottari &amp; Antardasa Forecast (BPHS Ch. 46–60)</b><p style="margin:6px 0 0;font-size:12.5px;line-height:1.5">{_esc(da["running_5level_prediction"])}</p></div>'
        f'<div class="item-card"><b>Kalachakra &amp; Dasa Sequence Guidance (BPHS Ch. 46, 64–65 &amp; Phaladeepika Ch. 20)</b><p style="margin:6px 0 4px;font-size:12.5px;line-height:1.5">{_esc(da["kalachakra_prediction"])}</p><p style="margin:4px 0 0;font-size:12px" class="muted"><b>Ch. 20 Cautions:</b> {_esc(caut_str)}</p></div>'
        '</div>'
        '<details open><summary><b>Mahadasa-by-Mahadasa Life Chapter Predictions (All Vimshottari Periods — BPHS Ch. 47 &amp; Phaladeepika Ch. 20)</b></summary>'
        f'<div class="tbl-wrap" style="margin-top:6px"><table><thead><tr><th>Mahadasa &amp; Dates</th><th>Natal Placement</th><th>Dasa Class &amp; Peak Delivery</th><th>Classical Prediction</th></tr></thead><tbody>{md_rows}</tbody></table></div></details>'
    )
    out["dasas"] = _pred_card(
        "Complete Life-Chapter Dasa Predictions (BPHS Ch. 47–65 & Phaladeepika Ch. 20)",
        "Understand what each Mahadasa brings across your entire lifetime, when results peak inside each Dasa, and what your active 5-level period signals right now.",
        da_body, "Full Dasa Forecast",
    )

    # 7. YOGAS
    yg = preds["yogas"]
    ey_rows = "".join(
        f"<tr><td><b>{_esc(y['name'])}</b> <span class='badge info'>{_esc(y['source'])}</span></td>"
        f"<td>{_esc(', '.join(y['planets']))}</td>"
        f"<td class='mono' style='font-size:11.5px'>{_esc(y['timing'])}</td>"
        f"<td style='font-size:12.5px;line-height:1.45'>{_esc(y['effect'])}</td></tr>"
        for y in yg["additional_book_yogas"]
    ) or "<tr><td colspan='4' class='muted'>All active classical yogas are already listed in the core cards above.</td></tr>"
    yg_body = (
        f'<div class="item-card" style="margin-bottom:10px;font-size:12.5px;line-height:1.5"><b>When Do Your Yogas Deliver Results?</b> {_esc(yg["timing_principle"])}</div>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Additional Classical Yoga (All 7 Books)</th><th>Planets</th><th>Peak Dasa Activation Window</th><th>Predictive Result</th></tr></thead><tbody>{ey_rows}</tbody></table></div>'
    )
    out["yogas"] = _pred_card(
        "Extended 7-Book Yoga Predictions & Dasa Activation Windows",
        "Adds specialized Yogas from BPHS Ch. 34–42, Phaladeepika Ch. 6–7 & 27, PVR Ch. 11–13, and B.V. Raman (Nakshatra Parivartana & Vahana) with exact Dasa activation years.",
        yg_body, f"{len(yg['additional_book_yogas'])} Extra Book Yogas",
    )

    # 8. SPECIAL POINTS
    sp = preds["special"]
    up_rows = "".join(
        f"<tr><td><b>{_esc(u['point'])}</b></td><td><span class='house-pill'>H{u['house']}</span> {_esc(u['sign'])}</td>"
        f"<td style='font-size:12.5px;line-height:1.45'>{_esc(u['prediction'])}</td></tr>"
        for u in sp["upagraha_predictions"]
    )
    sp_body = (
        '<div class="two-col" style="margin-bottom:10px">'
        f'<div class="item-card"><b>Soul Purpose &amp; Karakamsa Destiny (BPHS Ch. 32–33)</b><p style="margin:6px 0 0;font-size:12.5px;line-height:1.5">{_esc(sp["atmakaraka_karakamsa_prediction"])}</p></div>'
        f'<div class="item-card"><b>Public Status (AL), Marriage (UL) &amp; Special Lagnas (BPHS Ch. 29–30, PVR Ch. 13–14 &amp; Raman Ch. 5)</b><p style="margin:6px 0 4px;font-size:12.5px;line-height:1.5">{_esc(sp["arudha_upapada_prediction"])}</p><p style="margin:4px 0 0;font-size:12.5px;line-height:1.5">{_esc(sp["special_lagnas_prediction"])}</p></div>'
        '</div>'
        '<details open><summary><b>All Shadowy Planet (Upagraha) Predictions (BPHS Ch. 25)</b></summary>'
        f'<div class="tbl-wrap" style="margin-top:6px"><table><thead><tr><th>Upagraha</th><th>House &amp; Sign</th><th>Classical Prediction &amp; Dispositor Caveat</th></tr></thead><tbody>{up_rows}</tbody></table></div></details>'
    )
    out["special"] = _pred_card(
        "Chara Karaka, Arudha, Special Lagna & Upagraha Predictions",
        "Explains what your Atmakaraka, Arudha Lagna, Upapada, Indu Lagna, Paaka Lagna, Rudra/Maheswara, and Upagrahas predict for destiny, image, wealth, and marriage.",
        sp_body, "Jaimini & Upagraha Forecast",
    )

    # 9. 12-HOUSE JUDGMENT
    h_cards = []
    for hb in preds["houses"]["by_house"]:
        occ_html = "".join(f"<li>{_esc(t)}</li>" for t in hb["occupant_predictions"])
        v_html = "".join(f"<li>{_esc(t)}</li>" for t in hb["bphs_verse_highlights"])
        v_cls = "ok" if "Prosperous" in hb["prosperity_verdict"] else ("danger" if "Afflicted" in hb["prosperity_verdict"] else "info")
        h_cards.append(
            f'<div class="item-card"><div class="item-head"><b>House {hb["house"]} &mdash; {_esc(hb["bhava_name"])}</b>'
            f'<span class="badge {v_cls}">{_esc(hb["prosperity_verdict"])}</span></div>'
            f'<div style="font-size:12.5px;margin-top:6px;line-height:1.5">'
            f'<b>House-Lord Result (BPHS Ch. 24):</b> {_esc(hb["lord_in_house_bphs24"])}<br>'
            + (f'<b>Planets Inside House (B.V. Raman HTJ1/2):</b><ul style="margin:3px 0 4px 18px">{occ_html}</ul>' if occ_html else "")
            + (f'<b>BPHS Ch. {11+hb["house"]} Verse Highlights:</b><ul style="margin:3px 0 4px 18px">{v_html}</ul>' if v_html else "")
            + f'<b>7-Book Specialist Insight:</b> {_esc(hb["special_book_insight"])}<br>'
            + f'<span class="muted"><b>Top Dasa/Bhukti Activators (B.V. Raman):</b> {_esc(", ".join(hb["timing_activators"]))}</span>'
            + '</div></div>'
        )
    out["houses"] = _pred_card(
        "Complete 12-House Book-Backed Life Predictions (All 7 Classics Synthesized)",
        "Combines BPHS Ch. 11–24, Brihat Jataka, Phaladeepika, PVR, and B.V. Raman's How to Judge a Horoscope Vols. 1–2 for every single house of life.",
        f'<div class="two-col">{"".join(h_cards)}</div>', "All 12 Houses in Depth",
    )

    # 10. TRANSITS
    tr = preds["transits"]
    tr_rows = "".join(
        f"<tr><td><b>{_esc(x['planet'])}</b></td><td><span class='house-pill'>H{x['house_from_moon']}</span></td>"
        f"<td><span class='badge {'ok' if 'Favorable' in x['verdict'] else ('danger' if 'Challenging' in x['verdict'] else 'info')}'>{_esc(x['verdict'])}</span></td>"
        f"<td style='font-size:11.5px'>{_esc(x['decanate_note'])}</td>"
        f"<td style='font-size:12.5px;line-height:1.45'>{_esc(x['prediction'])}</td></tr>"
        for x in tr.get("gochara_predictions", [])
    )
    tr_body = (
        f'<div class="item-card" style="margin-bottom:10px;font-size:13px;line-height:1.5"><b>Sade Sati / Saturn Phase Prediction:</b> {_esc(tr.get("sade_sati_guidance", ""))}</div>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Transit Planet</th><th>From Moon</th><th>Verdict</th><th>Phaladeepika Decanate Peak</th><th>Classical Gochara Prediction (PD Ch. 26)</th></tr></thead><tbody>{tr_rows}</tbody></table></div>'
    )
    out["transits"] = _pred_card(
        "Full Gochara Transit & Sade Sati Predictions (Phaladeepika Ch. 26 & B.V. Raman)",
        "Exact planetary transit forecasts from your birth Moon including Vedha obstruction notes and Phaladeepika Ch. 26 v.25 decanate timing windows.",
        tr_body, "Current Sky Forecast",
    )

    # 11. VARSHAPHAL
    vp = preds["varshaphal"]
    if vp:
        vp_body = (
            '<div class="two-col">'
            f'<div class="item-card"><b>Annual Muntha Forecast ({vp["year"]})</b><p style="margin:6px 0 0;font-size:13px;line-height:1.55">{_esc(vp["muntha_prediction"])}</p></div>'
            f'<div class="item-card"><b>Year Lord (Varsheshwara) &amp; Tajaka Yoga Outlook</b><p style="margin:6px 0 4px;font-size:13px;line-height:1.55">{_esc(vp["year_lord_prediction"])}</p><p style="margin:4px 0 0;font-size:12.5px">{_esc(vp["tajaka_yoga_summary"])}</p></div>'
            '</div>'
        )
        out["varshaphal"] = _pred_card(
            f"Solar Year {vp['year']} Annual Predictions (Tajaka Neelakanthi & PVR Ch. 28–30)",
            "Plain-English yearly forecast synthesizing your Muntha house, Year Lord (Varsheshwara) strength, and applying/separating Tajaka Yogas.",
            vp_body, f"Year {vp['year']} Forecast",
        )
    else:
        out["varshaphal"] = ""

    # 12. COMPATIBILITY
    co = preds["compat"]
    co_body = (
        f'<div class="item-card" style="font-size:13px;line-height:1.55"><b>Natal Marriage &amp; Timing Forecast (B.V. Raman HTJ2 Ch. XI):</b> {_esc(co["natal_marriage_forecast"])}</div>'
        + (f'<div class="item-card" style="margin-top:8px;font-size:13px;line-height:1.55"><b>Partner Compatibility Verdict:</b> {_esc(co["partner_match_prediction"])}</div>' if co.get("partner_match_prediction") else "")
    )
    out["compat"] = _pred_card(
        "Marriage Timing, Relationship & Compatibility Predictions (B.V. Raman HTJ2 Ch. XI)",
        "Forecasts marriage timing triggers, delay checks, Kuja/Malefic Dosha balance, and partner compatibility guidance.",
        co_body, "Marriage Forecast",
    )

    # 13. REMEDIES
    re_p = preds["remedies"]
    re_body = (
        '<div class="two-col">'
        f'<div class="item-card"><b>Spiritual Path &amp; Ishta Devata Forecast (BPHS Ch. 33)</b><p style="margin:6px 0 0;font-size:12.5px;line-height:1.5">{_esc(re_p["spiritual_path_prediction"])}</p></div>'
        f'<div class="item-card"><b>Fasting, Gemstones &amp; Karmic Shanti Outlook (PVR Ch. 34 &amp; BPHS Ch. 83–94)</b><p style="margin:6px 0 4px;font-size:12.5px;line-height:1.5">{_esc(re_p["fasting_and_gem_prediction"])}</p><p style="margin:4px 0 0;font-size:12.5px">{_esc(re_p["shanti_outcome"])}</p></div>'
        '</div>'
    )
    out["remedies"] = _pred_card(
        "Spiritual, Remedial & Karmic Upliftment Guidance",
        "Shows how your Ishta Devata, Upapada/Rajyapada weekday fasting, Trikona gemstones, and classical Shanti work together for this chart.",
        re_body, "Upaya Guidance",
    )

    # 15. GUIDE
    pr_cards = "".join(
        f'<div class="item-card"><b>{_esc(t)}</b><p style="margin:6px 0 0;font-size:12.5px;line-height:1.5">{_esc(b)}</p></div>'
        for t, b in preds["principles"]
    )
    out["guide"] = _pred_card(
        "How Classical Predictions Work (Balancing Contradictions & Timing Rules)",
        "Four golden interpretive rules distilled from B.V. Raman, Brihat Jataka, Jataka Chandrika, and BPHS so you can read every tab's predictions accurately.",
        f'<div class="two-col">{pr_cards}</div>', "Golden Rules",
    )

    return out
