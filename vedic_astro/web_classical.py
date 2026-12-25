"""
Complete 7-Book Classical Library Web UI Tab Builder (v2.22.0 — Full Details & Plain-English Guide).

Surfaces 100% of every computed classical system across all 7 audited books with ZERO truncation
and clear plain-English explanations ("What this is" & "How to read your chart"):
  - Executive Plain-English 7-Book Synthesis (8 life areas in simple everyday language)
  - Core Chart Mechanics (Planetary Aspects / Graha Drishti, Lagna Argala & Planetary Wars)
  - Books 1 & 2: Brihat Parashara Hora Shastra (BPHS Vols. 1 & 2 — 97 chapters)
  - Book 3:      P.V.R. Narasimha Rao (Vedic Astrology: An Integrated Approach — 37 chapters)
  - Book 4:      Mantreswara's Phaladeepika (28 chapters)
  - Book 5:      Varahamihira's Brihat Jataka (28 chapters)
  - Books 6 & 7: Dr. B.V. Raman & G.D. Vasudev (How to Judge a Horoscope Vols. 1 & 2 — 17 chapters)
"""

import html
from .constants import SIGNS, PLANETS_7, PLANETS_9


def _esc(v) -> str:
    return html.escape(str(v), quote=True)


def _explain(title: str, body: str) -> str:
    """Plain-English explanation box so any reader can immediately understand a classical concept."""
    return (
        '<div class="item-card" style="margin:8px 0 10px;border-left:4px solid var(--accent,#6c63ff);background:var(--card-alt,rgba(108,99,255,0.06))">'
        f'<div style="font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.3px;margin-bottom:3px">&#128161; How to Understand: {_esc(title)}</div>'
        f'<div style="font-size:12.5px;line-height:1.55">{_esc(body)}</div></div>'
    )


def _kv_grid(items: list) -> str:
    cards = []
    for k, v in items:
        cards.append(
            f'<div class="cheat-card"><div class="muted" style="font-size:10.5px;text-transform:uppercase;font-weight:700">{_esc(k)}</div>'
            f'<div class="cheat-h" style="font-size:12.5px;line-height:1.4">{_esc(v)}</div></div>'
        )
    return f'<div class="cheat-grid">{"".join(cards)}</div>'


# ---------------------------------------------------------------------------
# Top Executive Plain-English Synthesis Card (All 7 Books -> Everyday English)
# ---------------------------------------------------------------------------

def _build_plain_english_synthesis(d: dict) -> str:
    name = d["meta"]["name"]
    eg = d["elements_gunas_bphs76_77"]
    ds = d["rising_drekkana_swarupa_bj27"]
    vk = d["varga_karaka_bj15_22"]
    pr2 = d["profession_raman2"]
    lv5 = d["livelihood_pd5"]["by_reference"]["Lagna"]
    indu = d["wealth_siblings_raman1"]["indu_lagna_wealth_ch5"]
    fy = d["wealth_siblings_raman1"]["financial_turning_years_ch5"]
    du2 = d["dosha_units_raman2"]
    mt2 = d["marriage_timing_raman2"]
    ff34 = d["fasting_finger_remedies_pvr34"]
    pr12 = d["progeny_sphutas_pd12"]
    evp1 = d["edu_vehicles_progeny_raman1"]
    med1 = d["medical_ayurveda_raman1"]
    v5 = d["vimshottari_5level"]
    rad = d["running_antardasa_bphs52_60"]
    ay7 = d["ayurdaya_systems_bj7"]
    ft2 = d["foreign_travel_father_raman2"]
    sv9 = d["sav_sections_vastu_bj9"]
    ge2 = d["gains_expenses_moksha_raman2"]
    rays = d["planetary_rays_bphs73"]

    blocks = [
        (
            "1. Core Nature, Temperament & Stature",
            f"Your dominant planetary element is {eg['dominant_element']} (led by {eg['dominant_planet']}) and your core temperament (Guna) is {eg['dominant_guna']}. "
            f"Your rising decanate image (Brihat Jataka Ch. 27) is {ds['label']} — \"{ds['iconography']}\". "
            f"Your birth star ({vk['janma_nakshatra_bj16']['nakshatra']}) gives: {vk['janma_nakshatra_bj16']['delineation']} "
            f"Your BPHS Ch. 73 Planetary Rays score is {rays['total_rays']:.2f} ({rays['tier_interpretation']})."
        ),
        (
            "2. Career, Profession & Calling",
            f"Dr. B.V. Raman's 3-case career analysis identifies {pr2['primary_vocational_planet']} ({pr2['career_category']}) as your primary vocational driver "
            f"(from your strongest anchor: {pr2['strongest_reference_anchor']}, 10th sign {pr2['tenth_sign_from_anchor']}). "
            f"Recommended fields: {pr2['vocational_profile']}. "
            f"Phaladeepika Ch. 5 (10th-lord Navamsa lord = {lv5['tenth_lord_d9_lord']}) adds: {lv5['livelihood_indication']} "
            f"Education aptitudes highlighted: {', '.join(evp1['education_aptitudes_ch7']) or 'Broad / multidisciplinary'}."
        ),
        (
            "3. Wealth, Financial Growth & Turning Years",
            f"Your Indu Lagna (Special Wealth Point) falls in {indu['indu_sign']}: {indu['grade']}. "
            f"Planetary periods (Dasas) most supportive for wealth flow are {', '.join(indu['wealth_giving_dasas']) or 'balanced across periods'}. "
            f"For your rising Drekkana (#{fy['drekkana_1_to_3']}), key financial milestone ages are {', '.join(str(x) for x in fy['important_years'])}. "
            f"Your strongest life third by Sarvashtakavarga (Brihat Jataka Ch. 9) is {sv9['three_life_sections']['strongest_section']}."
        ),
        (
            "4. Marriage, Compatibility & Relationship Guidance",
            f"Your quantitative Kuja/Malefic Dosha score (B.V. Raman p. 64) is {du2['total_dosha_units']} units total (Lagna: {du2['lagna_dosha_units']}u). "
            f"Marriage-activating Jupiter transit triggers fall at {mt2['jupiter_transit_points_p19']['L1_plus_L7']['formatted']} (L1+L7) and {mt2['jupiter_transit_points_p19']['Moon_plus_L7']['formatted']} (Moon+L7). "
            f"Delay indicators: {', '.join(mt2['delay_indicators']) or 'None — smooth timing'}. "
            f"PVR Ch. 34 suggests fasting on {ff34['marriage_fasting_day']['recommended_weekday']} (lord of Upapada {ff34['marriage_fasting_day']['upapada_sign']}) to harmonize marriage."
        ),
        (
            "5. Children, Creativity & Emotional Style",
            f"Your 5th house ({evp1['fifth_house_tattva_ch8']['sign']}) carries {evp1['fifth_house_tattva_ch8']['element']} energy: {evp1['fifth_house_tattva_ch8']['temperament']} "
            f"Phaladeepika Ch. 12 progeny points: Beeja Sphuta (male vitality) is {pr12['beeja_sphuta_male']['formatted']} ({pr12['beeja_sphuta_male']['fecundity']}), "
            f"Kshetra Sphuta (female vitality) is {pr12['kshetra_sphuta_female']['formatted']} ({pr12['kshetra_sphuta_female']['fecundity']}), "
            f"and Santhana Tithi is #{pr12['santhana_tithi']['tithi_number']} ({pr12['santhana_tithi']['verdict']})."
        ),
        (
            "6. Active Life Timing & Longevity Overview",
            f"Your current 5-level Vimshottari period is {v5['mahadasa']['lord']} Mahadasa → {v5['antardasa']['lord']} Antardasa → {v5['pratyantar']['lord']} Pratyantar → {v5['sookshma']['lord']} Sookshma → {v5['prana']['lord']} Prana. "
            f"BPHS Ch. 52–60 rates this running Antardasa as: {rad['verdict']}. "
            f"Classical mathematical longevity benchmarks: Varahamihira Pindayu = {ay7['pindayurdaya_bj7']['total_years_navamsa_lagna']:.1f} yrs, "
            f"Satyacharya Amsayu = {ay7['satyacharya_amsayurdaya_bj7']['total_years']:.1f} yrs, BPHS AV Longevity = {d['ashtakavarga_longevity_bphs71']['total_years']:.1f} yrs."
        ),
        (
            "7. Health & Ayurvedic Body Constitution",
            f"Your dominant planet ({med1['dominant_planet_constitution']['strongest_planet']}) indicates an Ayurvedic constitution of {med1['dominant_planet_constitution']['tridosha']} "
            f"(primary organ sensitivity: {med1['dominant_planet_constitution']['governed_organ']}; Lagna modality focus: {med1['lagna_disease_seat_ch9']}). "
            f"Preventive mental-stress check: {', '.join(med1['mental_stress_caution_patterns_ch9']['patterns_triggered']) or 'No classical Unmada strain patterns triggered'} "
            f"(Jupiter protective shield: {'Present' if med1['mental_stress_caution_patterns_ch9']['jupiter_antidote_present'] else 'Not directly aspecting Moon/Lagna'})."
        ),
        (
            "8. Foreign Travel, Home Vastu & Spiritual Growth",
            f"Homeland vs. abroad outlook (B.V. Raman Ch. 13): {ft2['homeland_vs_abroad_p218']['verdict']} "
            f"(Paradesa Saham in {ft2['paradesa_saham_p229']['sign']}, Jalapathana Saham in {ft2['jalapathana_saham_p230']['sign']}). "
            f"Your best Vastu home directions (Brihat Jataka Ch. 9): Worship/Pooja = {sv9['vastu_room_directions']['Sun']['best_direction']}, "
            f"Kitchen = {sv9['vastu_room_directions']['Mars']['best_direction']}, Bedroom = {sv9['vastu_room_directions']['Venus']['best_direction']}, Treasury/Study = {sv9['vastu_room_directions']['Jupiter']['best_direction']}. "
            f"Career fasting day (PVR Ch. 34): {ff34['career_fasting_day']['recommended_weekday']}. "
            f"Bhavartha Ratnakara H12 Karaka Fortune: {'; '.join(ge2['bhavartha_ratnakara_h12_fortunes_p422']) or 'None in H12'}."
        ),
    ]

    cards = "".join(
        f'<div class="item-card"><div class="item-head"><b>{_esc(t)}</b></div>'
        f'<p style="margin:6px 0 0;font-size:13px;line-height:1.55">{_esc(b)}</p></div>'
        for t, b in blocks
    )
    return (
        '<div class="card classical-book-card" data-book="synthesis">'
        f'<div class="sec-bar"><h3 style="margin:0">&#10024; Plain-English Summary of {_esc(name)}\'s Chart (All 7 Classical Books Combined)</h3>'
        '<span class="badge ok">Easy-to-Read Overview</span></div>'
        '<p class="muted" style="margin-top:0;font-size:13px">Before diving into the complete chapter-by-chapter classical tables below, here is what all 7 Vedic astrology textbooks say about your chart in simple, everyday English.</p>'
        f'<div class="two-col">{cards}</div>'
        '</div>'
    )


# ---------------------------------------------------------------------------
# Core Mechanics Card (Previously Unrendered: Aspects, Argala, Planetary Wars)
# ---------------------------------------------------------------------------

def _build_core_mechanics_html(d: dict) -> str:
    aspects = d.get("aspects", {})
    argala = d.get("lagna_argala", {})
    wars = d.get("planetary_wars", [])

    asp_rows = []
    for p in PLANETS_9:
        if p in aspects:
            ai = aspects[p]
            hs = ", ".join(f"H{h}" for h in ai.get("aspects_houses", [])) or "None"
            pls = ", ".join(ai.get("aspects_planets", [])) or "None"
            asp_rows.append(
                f"<tr><td><b>{p}</b></td><td><span class='house-pill'>H{ai['house']}</span></td>"
                f"<td>{_esc(hs)}</td><td>{_esc(pls)}</td></tr>"
            )

    arg_rows = []
    for k, v in argala.items():
        if isinstance(v, dict):
            st = v.get("status", "—")
            cls = "ok" if "Unobstructed" in st else ("warn" if "Obstructed" in st else "neutral")
            arg_rows.append(
                f"<tr><td><b>{_esc(k)}</b></td>"
                f"<td>{_esc(v.get('argala_sign',''))}: {_esc(', '.join(v.get('argala', [])) or 'Empty')}</td>"
                f"<td>{_esc(v.get('virodha_sign',''))}: {_esc(', '.join(v.get('virodha', [])) or 'Empty')}</td>"
                f"<td><span class='badge {cls}'>{_esc(st)}</span> ({_esc(v.get('argala_strength_tier',''))})</td></tr>"
            )

    war_html = (
        "".join(
            f"<div class='item-card'><b>{_esc(w.get('planet_a',''))} vs {_esc(w.get('planet_b',''))}</b> "
            f"(Sep: {w.get('separation_deg',0):.2f}&deg;) &rarr; <b>Winner:</b> {_esc(w.get('winner',''))}, "
            f"<b>Loser:</b> {_esc(w.get('loser',''))} ({_esc(w.get('method',''))})</div>"
            for w in wars
        )
        if wars else '<span class="badge ok">No Planetary War (Graha Yuddha) — No two physical planets (Mars–Saturn) are within 1&deg; of each other.</span>'
    )

    return (
        '<div class="card classical-book-card" data-book="bphs">'
        '<div class="sec-bar"><h3 style="margin:0">&#9881; Core Chart Mechanics: Planetary Aspects (Graha Drishti), Argala &amp; Planetary Wars</h3>'
        '<span class="badge info">Foundational Rules</span></div>'
        + _explain(
            "Planetary Aspects, Argala & Graha Yuddha",
            "Aspects (Graha Drishti) show which houses and planets each planet actively influences from afar (every planet aspects the 7th house from itself; Mars also aspects 4th & 8th, Jupiter 5th & 9th, Saturn 3rd & 10th). "
            "Argala (Planetary Intervention) shows which planets decisively support or intervene in your Lagna from the 2nd, 4th, and 11th houses — unless blocked (Virodhargala) by planets in the 12th, 10th, or 3rd houses. "
            "Planetary War (Graha Yuddha) happens when Mars, Mercury, Jupiter, Venus, or Saturn come within 1° of each other; the brighter/northern planet wins strength from the loser."
        )
        + '<div class="two-col">'
        + '<div><h4 style="margin:0 0 6px">Planetary Aspects (Graha Drishti)</h4>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>In House</th><th>Aspects Houses</th><th>Aspects Planets</th></tr></thead><tbody>{"".join(asp_rows)}</tbody></table></div></div>'
        + f'<div><h4 style="margin:0 0 6px">Lagna Argala (Intervention — Direction: {_esc(argala.get("direction","Zodiacal"))})</h4>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Argala Type</th><th>Intervening Sign &amp; Planets</th><th>Obstructing Sign &amp; Planets</th><th>Status &amp; Tier</th></tr></thead><tbody>{"".join(arg_rows)}</tbody></table></div>'
        + f'<div style="margin-top:10px"><b>Planetary War (Graha Yuddha):</b><div style="margin-top:6px">{war_html}</div></div></div>'
        + '</div></div>'
    )


# ---------------------------------------------------------------------------
# Books 1 & 2: BPHS Vols. 1 & 2 (Complete, Zero Truncation)
# ---------------------------------------------------------------------------

def _build_bphs_html(d: dict, tip_fn) -> str:
    rays = d["planetary_rays_bphs73"]
    eg = d["elements_gunas_bphs76_77"]
    hora = d["hora_strength_bphs7"]
    subh = d["saptavargaja_subhanka_bphs28"]
    say = d["sayanadi_avasthas_bphs45"]
    sc27 = d["shadbala_constituents_bphs27"]

    ray_rows = []
    for p in PLANETS_7:
        rp = rays["by_planet"][p]
        hp = hora[p]
        sp = subh[p]
        sa = say["by_planet"][p]
        c27 = sc27[p]
        h_cls = "ok" if hp["favorable_hora"] else "neutral"
        s_cls = "ok" if sa["effect_intensity"] == "Full" else ("info" if sa["effect_intensity"] == "Medium" else "neutral")
        c27_str = (
            f"Sthana:{'✓' if c27['meets_sthana'] else '✗'} "
            f"Dig:{'✓' if c27['meets_dig'] else '✗'} "
            f"Kala:{'✓' if c27['meets_kala_ex_ayana'] else '✗'} "
            f"Ayana:{'✓' if c27['meets_ayana'] else '✗'}"
        )
        ray_rows.append(
            f"<tr><td><b>{p}</b></td>"
            f"<td class='mono'>{rp['net_rays']:.2f} <span class='muted'>({_esc(rp['multiplier_label'])})</span><div class='muted' style='font-size:11px'>{_esc(rp['motion_towards'])}</div></td>"
            f"<td><span class='badge {h_cls}'>{_esc(hp['hora_lord'])} Hora ({_esc(hp['segment_effect'])})</span></td>"
            f"<td class='mono'><b>{sp['total_subhanka']:.0f}</b> / {sp['total_asubhanka']:.0f} <span class='muted'>({_esc(sp['rasi_class_v10'])})</span></td>"
            f"<td class='mono' style='font-size:11.5px'>{c27_str}</td>"
            f"<td><b>{_esc(sa['avastha'])}</b> <span class='badge {s_cls}'>{_esc(sa['sub_state'])} ({_esc(sa['effect_intensity'])})</span>"
            f"<div class='muted' style='font-size:11.5px'>{_esc(sa['effect'])}</div></td></tr>"
        )

    # 5-Level Vimshottari & Dasa Timing Quality (Ch. 47-60)
    v5 = d["vimshottari_5level"]
    rad = d["running_antardasa_bphs52_60"]
    dtq = d["dasa_timing_quality_bphs47_50"]
    v5_rows = ""
    for lvl_label, key in [("1. Mahadasa (Major)", "mahadasa"), ("2. Antardasa (Sub)", "antardasa"), ("3. Pratyantar (Sub-Sub)", "pratyantar"), ("4. Sookshma (Micro)", "sookshma"), ("5. Prana (Breath)", "prana")]:
        lv = v5[key]
        sav_s = ""
        if "savana_360" in lv:
            sv = lv["savana_360"]
            sav_s = f"{sv['days']}d {sv['ghatikas']}gh {sv['palas']}p"
        dur_disp = sav_s if sav_s else f"{lv['years']:.2f}y"
        v5_rows += f"<tr><td><b>{lvl_label}</b></td><td><b>{_esc(lv['lord'])}</b></td><td class='mono'>{_esc(lv['start'])}</td><td class='mono'>{_esc(lv['end'])}</td><td class='mono'>{dur_disp}</td></tr>"

    dtq_rows = "".join(
        f"<tr><td><b>{p}</b></td><td>{_esc(v['drekkana_timing_ch47'])}</td><td>{_esc(v['sign_rising_timing_ch50'])}</td>"
        f"<td>{_esc(v['dasa_quality_class_ch50'])}</td><td>{'Yes (Upgraded)' if v['dusthana_upgraded_by_trikona_ch48_v14'] else 'No'}</td></tr>"
        for p, v in dtq["by_planet"].items()
    )

    # 12-House Prosperity, D-60 Deity & FULL BPHS Ch. 12-23 House Effects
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
            f"<td style='font-size:12px'>{_esc('; '.join(bp['prosperity_factors']) or '—')}</td>"
            f"<td style='font-size:12px'>{_esc('; '.join(bp['affliction_factors']) or '—')}</td></tr>"
        )

    bhe = d["bphs_house_effects"]
    bhe_cards = []
    for hn in range(1, 13):
        items = bhe["by_house"].get(str(hn), bhe["by_house"].get(hn, []))
        li_html = "".join(
            f"<li><span class='badge {'ok' if it.get('nature')=='Benefic' else ('danger' if it.get('nature')=='Challenging' else 'info')}'>{_esc(it.get('title',''))}</span> "
            f"{_esc(it.get('effect',''))} <span class='muted'>({_esc(it.get('source',''))})</span></li>"
            for it in items
        ) or "<li class='muted'>No special verse triggers for this house.</li>"
        bhe_cards.append(f"<div class='item-card'><b>House {hn} — BPHS Ch. {11+hn} Findings ({len(items)})</b><ul style='margin:6px 0 0 18px;font-size:12.5px;line-height:1.5'>{li_html}</ul></div>")

    # Drekkana Body Marks (Ch. 12) & Upagraha Effects (Ch. 3 & Ch. 25)
    dbm = d["drekkana_body_marks"]
    dbm_rows = "".join(
        f"<tr><td><b>{_esc(m['planet'])}</b></td><td><span class='house-pill'>H{m['house']}</span></td><td>{_esc(m['hemisphere'])}</td><td><b>{_esc(m['limb'])}</b></td><td>{_esc(m['indication'])}</td></tr>"
        for m in dbm.get("marks", [])
    )
    upa_aff = d.get("upagraha_afflictions", [])
    upa_aff_html = "".join(
        f"<li><b>{_esc(u['upagraha'])}</b> afflicts <b>{_esc(u['target'])}</b> in {_esc(u['sign'])}: {_esc(u['effect'])}</li>"
        for u in upa_aff
    ) or "<li class='muted'>No direct Upagraha conjunction on Lagna, Sun, or Moon (BPHS Ch. 3 v.65).</li>"
    upa25_rows = "".join(
        f"<tr><td><b>{_esc(u['point'])}</b></td><td>{_esc(u['sign'])} (<span class='house-pill'>H{u['house']}</span>)</td>"
        f"<td>{_esc(u['dispositor'])} ({_esc(u['dispositor_dignity'])})</td>"
        f"<td style='font-size:12px'>{_esc(u['effect'])}<div class='muted' style='font-size:11px'>{_esc(u['v86_caveat'])}</div></td></tr>"
        for u in d["upagraha_effects_bphs25"]
    )

    # Graha Arudhas (Ch. 29), Arudha/Upapada Findings (Ch. 29-30), Paraspara Yogakarakas (Ch. 32), Karakamsa (Ch. 33) & Yogas (Ch. 34-42)
    ga_rows = "".join(
        f"<tr><td><b>{p}</b></td><td>{_esc(v['planet_sign'])}</td><td>{_esc(v['stronger_own_sign'])}</td><td><b>{_esc(v['graha_arudha_sign'])}</b></td></tr>"
        for p, v in d["graha_arudhas_bphs29"].items()
    )
    au29 = d["arudha_upapada_bphs29_30"]
    al_ul_html = "".join(
        f"<li><b>[AL] {_esc(x['title'])}:</b> {_esc(x['effect'])} <span class='muted'>({_esc(x['source'])})</span></li>"
        for x in au29.get("al_findings", [])
    ) + "".join(
        f"<li><b>[UL] {_esc(x['title'])}:</b> {_esc(x['effect'])} <span class='muted'>({_esc(x['source'])})</span></li>"
        for x in au29.get("ul_findings", [])
    )

    pyk_rows = "".join(
        f"<tr><td><b>{_esc(' + '.join(x['planets']))}</b></td><td>H{x['houses'][0]} &amp; H{x['houses'][1]}</td>"
        f"<td>{_esc(' / '.join(x['dignities']))}</td><td><span class='badge ok'>{_esc(x['tier'])}</span></td></tr>"
        for x in d["paraspara_yogakarakas_bphs32"]
    ) or "<tr><td colspan='4' class='muted'>No mutual-angle Paraspara Yogakarakas detected.</td></tr>"

    bphs_yogas = d["bphs_yogas_ch34_42"]["yogas"]
    by_cards = "".join(
        f"<div class='item-card'><div class='item-head'><b>{_esc(y['name'])}</b> "
        f"<span class='badge {'ok' if y.get('nature')=='Benefic' else ('danger' if y.get('nature')=='Challenging' else 'info')}'>Ch. {y.get('chapter','')}</span></div>"
        f"<div style='font-size:12.5px;margin-top:4px'><b>Planets:</b> {_esc(', '.join(y.get('planets', [])))}<br>{_esc(y.get('effect',''))}</div></div>"
        for y in bphs_yogas
    ) or "<p class='muted'>No special BPHS Ch. 34–42 yogas triggered in this chart.</p>"

    kk33 = d["karakamsa_bphs33"]
    kk_findings = "".join(
        f"<li><b>{_esc(f['section'])}:</b> {_esc(f['effect'])}</li>" for f in kk33.get("findings", [])
    ) or "<li class='muted'>Standard Karakamsa profile.</li>"

    # Full BPHS Extended Dasas (ALL periods, not sliced!)
    ext_d_items = []
    for dk, dv in d["bphs_extended_dasas"].items():
        if isinstance(dv, dict):
            sys_name = dv.get("system", dk.replace("_", " ").title())
            per = dv.get("periods", [])
            if isinstance(per, list) and per:
                seq_all = ", ".join(
                    f"{p.get('sign', p.get('planet','?'))} ({p.get('years','?')}y: {p.get('start','')}→{p.get('end','')})"
                    for p in per
                )
            else:
                seq_all = str(dv.get("summary", dv.get("note", "Computed")))
            ext_d_items.append(f"<tr><td><b>{_esc(sys_name)}</b></td><td style='font-size:12px;line-height:1.5'>{_esc(seq_all)}</td></tr>")

    kc46 = d["kalachakra_effects_bphs46_49"]
    kc64 = d["kalachakra_amsa_bphs64_65"]
    kc65_rows = "".join(
        f"<tr><td><b>{_esc(r[0])}</b></td><td>{_esc(r[1])}</td></tr>"
        for r in kc64.get("ch65_rasi_dasa_effects", [])
    )

    # Shodhya Pinda (Ch. 70), AV Longevity (Ch. 71), SAV Life Stages (Ch. 72), Sudarshana Polarity (Ch. 74)
    sp_rows = "".join(
        f"<tr><td><b>{p}</b></td><td>{_esc(v['domain'])}</td><td class='mono'>{v['yoga_pinda']} &times; {v['rekhas']} = {v['product']}</td>"
        f"<td>{_esc(v['sensitive_nakshatra'])} <span class='muted'>({', '.join(v['nakshatra_trines'])})</span></td>"
        f"<td>{_esc(v['sensitive_rasi'])} <span class='muted'>({', '.join(v['rasi_trines'])})</span></td></tr>"
        for p, v in d["shodhya_pinda_triggers_bphs70"].items()
    )
    av71 = d["ashtakavarga_longevity_bphs71"]
    sav72 = d["samudaya_ashtakavarga_bphs72"]
    ls72 = sav72["life_stages_v9_10"]
    sud74 = d["sudarshana_bphs74"]
    sud_rows = "".join(
        f"<tr><td><b>{p}</b></td><td class='mono'>{v['benefic_vargas']}/7</td><td class='mono'>{v['malefic_vargas']}/7</td><td>{_esc(v['sudarshana_nature'])}</td></tr>"
        for p, v in sud74.get("saptavarga_polarity_v15_16", {}).items()
    )

    # Lajjitadi Warnings (Ch. 45), Marakas (Ch. 44), Asceticism (Ch. 79), Female (Ch. 80), Curses (Ch. 83), Birth Doshas (Ch. 85-94)
    laj_w = d.get("lajjitadi_house_warnings_bphs45", [])
    laj_html = "".join(f"<li>{_esc(str(w))}</li>" for w in laj_w) or "<li class='muted'>No BPHS Ch. 45 Lajjitadi house warnings active.</li>"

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
            f"<span class='badge info'>Stronger Reference: {_esc(fem80.get('stronger_reference',''))}</span></div>"
            f"<div style='font-size:12.5px;margin-top:4px;line-height:1.5'><b>Lagna/Moon Sign Polarity:</b> {_esc(fem80.get('lagna_moon_polarity_v5_7',''))}<br>"
            f"<b>Trimsamsa (D-30) Character Reading:</b> {_esc(fem80.get('trimsamsa_reading_v8_16',''))}<br>"
            f"<b>7th House Rasi / D-9 Spouse Traits:</b> {_esc(fem80.get('spouse_h7_rasi_v22_25',''))} / {_esc(fem80.get('spouse_h7_navamsa_v22_25',''))}</div></div>"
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
        '<span class="badge info">All 97 Chapters Audited — Complete Details</span></div>'
        + _explain(
            "Brihat Parashara Hora Shastra (The Root Text of Vedic Astrology)",
            "BPHS is the foundational scripture of Jyotish. Below you can inspect your planetary rays (life stature), "
            "Sayanadi Avasthas (the exact 'mood/activity' each planet is performing in your chart), 5-level Vimshottari timing down to the hour, "
            "house-by-house prosperity and verse findings across all 12 houses, Arudhas (how the world perceives you), Upagrahas (hidden karmic points), "
            "Extended Dasas, Kalachakra effects, Shodhya Pinda transit triggers, Sudarshana polarity, and classical Shanti remedies."
        )
        + _kv_grid([
            ("Total Planetary Rays (Ch. 73)", f"{rays['total_rays']:.2f} — {rays['tier_interpretation']}"),
            ("Dominant Element (Ch. 76)", f"{eg['dominant_element']} (Ruled by {eg['dominant_planet']}: {eg['element_traits']})"),
            ("Dominant Guna (Ch. 77)", f"{eg['dominant_guna']} (Sattwa {eg['guna_scores']['Sattwa']:.2f}, Rajas {eg['guna_scores']['Rajas']:.2f}, Tamas {eg['guna_scores']['Tamas']:.2f})"),
            ("AV Longevity (Ch. 71)", f"{av71['total_years']:.2f} years"),
            ("Kalachakra Deha / Jeeva (Ch. 46)", f"Deha (Body): {kc46['deha_sign']} | Jeeva (Soul): {kc46['jeeva_sign']} — {kc46['deha_jeeva_verdict']}"),
            ("Running Antardasa (Ch. 52-60)", f"{rad['mahadasa']}→{rad['antardasa']}: {rad['verdict']}"),
        ])
        + '<details open style="margin-top:12px"><summary><b>1. Planetary Rays (Ch. 73), Hora (Ch. 7), Subhanka (Ch. 28), Shadbala Constituents (Ch. 27) &amp; Sayanadi Avasthas (Ch. 45)</b></summary>'
        + _explain(
            "How to Read This Planetary Strength & Activity Table",
            "Net Rays measure how brightly each planet shines (higher = more life elevation). Hora Strength shows whether a planet sits in a matching Solar/Lunar half-sign. "
            "Subhanka vs. Asubhanka counts auspicious vs. challenging points across 7 divisional charts (out of 240). "
            "Shadbala Constituents (✓/✗) show which of the 4 BPHS Ch. 27 minimum bars each planet passes. "
            "Sayanadi Avastha reveals each planet's exact state (e.g., Sabha = honored, Bhojana = enjoying, Nidra = sleepy) and intensity (Cheshta = Full, Drishti = Medium, Vicheshta = Low)."
        )
        + '<div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Net Rays &amp; Motion</th><th>Hora Strength</th><th>Subhanka / Asubhanka</th><th>Ch. 27 Bars</th><th>Sayanadi Avastha &amp; Meaning</th></tr></thead>'
        + f'<tbody>{"".join(ray_rows)}</tbody></table></div></details>'
        + '<details style="margin-top:10px"><summary><b>2. 5-Level Vimshottari Timing (Ch. 46–60) &amp; Planet Dasa Quality/Timing Rules (Ch. 47–50)</b></summary>'
        + _explain(
            "5-Level Vimshottari & Dasa Timing",
            "Vimshottari Dasa zooms in from multi-year life chapters (Mahadasa) down to months (Antardasa), weeks (Pratyantar), days (Sookshma), and hours (Prana). "
            "The second table shows WHEN inside each planet's Dasa its main results manifest (Start, Middle, or End based on Drekkana and sign rising mode) and whether the planet is ascending (Arohini) or descending (Avarohini)."
        )
        + f'<div class="tbl-wrap"><table><thead><tr><th>Level</th><th>Ruling Planet</th><th>Starts</th><th>Ends</th><th>Savana 360 Duration</th></tr></thead><tbody>{v5_rows}</tbody></table></div>'
        + f'<div class="item-card" style="margin-top:8px;font-size:12.5px"><b>Running Antardasa Remedy (Ch. 52–60):</b> {_esc(rad.get("remedial_measure",""))}</div>'
        + f'<div class="tbl-wrap" style="margin-top:8px"><table><thead><tr><th>Planet</th><th>Drekkana Timing (Ch. 47)</th><th>Sign-Rising Timing (Ch. 50)</th><th>Dasa Quality Class</th><th>Dusthana Upgraded by Trikona?</th></tr></thead><tbody>{dtq_rows}</tbody></table></div></details>'
        + '<details style="margin-top:10px"><summary><b>3. Complete 12-House Prosperity, D-60 Deity (Ch. 11) &amp; Full BPHS Ch. 12–23 Verse Effects</b></summary>'
        + _explain(
            "12-House Prosperity & Verse-Level Analysis",
            "Each of the 12 houses represents a major area of life (H1 Self/Health, H2 Wealth/Family, H3 Siblings/Courage, H4 Home/Mother, H5 Children/Intellect, H6 Health/Rivals, H7 Marriage, H8 Longevity/Transformation, H9 Fortune/Father, H10 Career, H11 Gains/Friends, H12 Expenses/Spirituality). "
            "Below you see the full prosperity and affliction list for every house plus all matching BPHS Ch. 12–23 verses."
        )
        + '<div class="tbl-wrap"><table><thead><tr><th>H</th><th>Lord</th><th>Verdict</th><th>D-60 Deity</th><th>All Prosperity Factors</th><th>All Affliction Factors</th></tr></thead>'
        + f'<tbody>{"".join(pros_rows)}</tbody></table></div>'
        + f'<div class="two-col" style="margin-top:10px">{"".join(bhe_cards)}</div></details>'
        + f'<details style="margin-top:10px"><summary><b>4. BPHS Ch. 34–42 Yogas ({len(bphs_yogas)}), Paraspara Yogakarakas (Ch. 32), Arudhas/Upapada (Ch. 29–30) &amp; Karakamsa (Ch. 33)</b></summary>'
        + _explain(
            "Arudhas, Upapada, Paraspara Yogakarakas & Karakamsa",
            "Arudha Lagna (AL) shows how the outside world perceives your status and wealth; Upapada (UL) reveals marriage stability and spouse background; Graha Arudhas show how each planet's significations manifest materially. "
            "Paraspara Yogakarakas are pairs of planets in mutual angles that elevate each other. Karakamsa is the Navamsa sign of your Soul Planet (Atmakaraka), revealing deep life calling and spiritual deity."
        )
        + f'<div class="two-col" style="margin-top:8px">{by_cards}</div>'
        + f'<div class="item-card" style="margin-top:8px"><b>Arudha Lagna &amp; Upapada Readings (Ch. 29–30):</b><ul style="margin:6px 0 0 18px;font-size:12.5px;line-height:1.5">{al_ul_html or "<li class=muted>Standard AL/UL balance.</li>"}</ul></div>'
        + f'<div class="two-col" style="margin-top:8px"><div class="tbl-wrap"><h4 style="margin:0 0 6px">Graha Arudhas (BPHS Ch. 29)</h4><table><thead><tr><th>Planet</th><th>In Sign</th><th>Stronger Own Sign</th><th>Graha Arudha Sign</th></tr></thead><tbody>{ga_rows}</tbody></table></div>'
        + f'<div class="tbl-wrap"><h4 style="margin:0 0 6px">Paraspara Yogakarakas (BPHS Ch. 32)</h4><table><thead><tr><th>Pair</th><th>Houses</th><th>Dignities</th><th>Strength Tier</th></tr></thead><tbody>{pyk_rows}</tbody></table></div></div>'
        + f'<div class="item-card" style="margin-top:8px"><b>Karakamsa ({_esc(kk33["karakamsa_sign"])}) &amp; AmK D-9 ({_esc(kk33["amk_d9_sign"])}) — All Findings:</b><ul style="margin:6px 0 0 18px;font-size:12.5px;line-height:1.5">{kk_findings}</ul></div></details>'
        + '<details style="margin-top:10px"><summary><b>5. Upagraha Shadowy-Planet Effects (Ch. 3 &amp; 25) &amp; Drekkana Body Marks (Ch. 12)</b></summary>'
        + _explain(
            "Upagrahas & Drekkana Body Marks",
            "Upagrahas (Dhooma, Vyatipata, Parivesha, Indrachapa, Upaketu, Gulika, etc.) are mathematical shadow points derived from the Sun's longitude and day/night divisions. Their effects mature during the Dasa of the planet ruling the sign they occupy. "
            "Drekkana Body Marks (Ch. 12) map planets onto specific body parts based on whether the 1st, 2nd, or 3rd decanate rises (benefics indicate auspicious moles; malefics indicate scars or sensitive areas)."
        )
        + f'<div class="item-card" style="margin-top:6px"><b>Direct Upagraha Conjunctions (Ch. 3 v.65):</b><ul style="margin:4px 0 0 18px;font-size:12.5px">{upa_aff_html}</ul></div>'
        + f'<div class="tbl-wrap" style="margin-top:8px"><table><thead><tr><th>Upagraha</th><th>Sign &amp; House</th><th>Dispositor &amp; Dignity</th><th>BPHS Ch. 25 Meaning &amp; Caveat</th></tr></thead><tbody>{upa25_rows}</tbody></table></div>'
        + f'<div class="tbl-wrap" style="margin-top:8px"><h4 style="margin:0 0 6px">Drekkana Body Marks (Rising Drekkana #{dbm["rising_drekkana"]})</h4><table><thead><tr><th>Planet</th><th>House</th><th>Hemisphere</th><th>Body Part / Limb</th><th>Classical Sign</th></tr></thead><tbody>{dbm_rows}</tbody></table></div></details>'
        + '<details style="margin-top:10px"><summary><b>6. Full BPHS Extended Dasas (All Periods) &amp; Kalachakra Rasi Effects (Ch. 46–65)</b></summary>'
        + _explain(
            "Extended BPHS Dasa Systems & Kalachakra Effects",
            "Beyond Vimshottari, Sage Parashara teaches specialized timing clocks (Kala, Chakra, Sthira, Yogardha, Karaka, Mandooka, Trikona, etc.) and Kalachakra Dasa (the Wheel of Time). Below are ALL calculated periods with dates plus the Ch. 65 traditional sign-period interpretations."
        )
        + f'<div class="tbl-wrap"><table><thead><tr><th>Dasa System</th><th>Complete Period Sequence &amp; Dates</th></tr></thead><tbody>{"".join(ext_d_items)}</tbody></table></div>'
        + f'<div class="item-card" style="margin-top:8px;font-size:12.5px"><b>Kalachakra Birth Navamsa ({_esc(kc64["birth_navamsa_amsa"])}) &amp; AD Modifier (Ch. 64):</b> {_esc(kc64["ad_friendship_modifier_ch64"])} | <b>Birth Amsa Trait:</b> {_esc(kc46["birth_amsa_trait"])}</div>'
        + f'<div class="tbl-wrap" style="margin-top:6px"><table><thead><tr><th>Kalachakra Dasa Sign</th><th>BPHS Ch. 65 Classical Indication</th></tr></thead><tbody>{kc65_rows}</tbody></table></div></details>'
        + '<details style="margin-top:10px"><summary><b>7. Shodhya Pinda Transit Triggers (Ch. 70), Samudaya AV Life Stages (Ch. 72) &amp; Sudarshana Polarity (Ch. 74)</b></summary>'
        + _explain(
            "Shodhya Pinda Triggers & Sudarshana Polarity",
            "Shodhya Pinda multiplies a planet's reduced Ashtakavarga strength by the bindus in key houses to locate the exact Nakshatra and Rasi where slow transits (Saturn/Jupiter) trigger major life events in that domain (Father, Mother, Siblings, Progeny, Spouse, Health). "
            "Sudarshana Saptavarga Polarity counts how many of the 7 core divisional charts place each planet in a benefic sign."
        )
        + f'<div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Life Domain</th><th>Pinda &times; Rekhas</th><th>Sensitive Nakshatra &amp; Trines</th><th>Sensitive Rasi &amp; Trines</th></tr></thead><tbody>{sp_rows}</tbody></table></div>'
        + f'<p style="font-size:12.5px;margin-top:8px"><b>Samudaya AV Life Stages (Ch. 72):</b> Childhood (H1–4): {_esc(ls72["childhood_h1_4"]["verdict"])} | Youth (H5–8): {_esc(ls72["youth_h5_8"]["verdict"])} | Old Age (H9–12): {_esc(ls72["old_age_h9_12"]["verdict"])}</p>'
        + f'<p style="font-size:12.5px"><b>Sudarshana Applicability (Ch. 74):</b> {_esc(sud74["applicability_note"])}</p>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Benefic Vargas</th><th>Malefic Vargas</th><th>Sudarshana Nature</th></tr></thead><tbody>{sud_rows}</tbody></table></div></details>'
        + '<details style="margin-top:10px"><summary><b>8. Marakas (Ch. 44), Lajjitadi Warnings (Ch. 45), Asceticism (Ch. 79), Curses (Ch. 83), Birth Doshas (Ch. 85–94) &amp; Female Horoscopy</b></summary>'
        + f'<div class="item-card" style="margin-top:8px;font-size:12.5px;line-height:1.55"><b>Ch. 44 Maraka Hierarchy:</b> Primary H2={_esc(", ".join(mh44["primary_h2"]) or "—")} | Secondary H7={_esc(", ".join(mh44["secondary_h7"]) or "—")} | Tertiary H8/3/12={_esc(", ".join(mh44["tertiary_h8_h3_h12"]) or "—")}<br>'
        + f'<b>Tara Marakas:</b> Vipat(3rd)={_esc(tm44["short_life_vipat_3rd"]["nakshatra"])} ({_esc(tm44["short_life_vipat_3rd"]["dasa_lord"])}), Pratyak(5th)={_esc(tm44["medium_life_pratyak_5th"]["nakshatra"])}, Vadha(7th)={_esc(tm44["long_life_vadha_7th"]["nakshatra"])}, Vainashika(23rd)={_esc(tm44["vainashika_23rd_star"]["nakshatra"])}</div>'
        + f'<div class="two-col" style="margin-top:8px"><div class="item-card"><b>Lajjitadi House Warnings (Ch. 45):</b><ul style="margin:4px 0 0 18px;font-size:12.5px">{laj_html}</ul></div>'
        + f'<div class="item-card"><b>Asceticism / Renunciation (Ch. 79):</b><ul style="margin:4px 0 0 18px;font-size:12.5px">{prav_html}</ul></div></div>'
        + fem_html
        + f'<div class="two-col" style="margin-top:8px"><div><b>Ch. 83 Curses &amp; Traditional Shanti:</b><div style="margin-top:6px">{curse_html}</div></div>'
        + f'<div><b>Ch. 85–94 Birth-Time Doshas &amp; Shanti:</b><div style="margin-top:6px">{dosha_html}</div></div></div></details>'
        + '</div>'
    )


# ---------------------------------------------------------------------------
# Book 3: P.V.R. Narasimha Rao (Complete, Zero Truncation)
# ---------------------------------------------------------------------------

def _build_pvr_html(d: dict, tip_fn) -> str:
    ev6 = d["extended_vargas_pvr6"]
    ga9 = d["graha_arudhas_pvr9"]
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
        pl_str = ", ".join(f"{p}: {SIGNS[si]}" for p, si in vd["planets"].items())
        ev_rows.append(
            f"<tr><td><b>{_esc(vk)}</b></td><td>{_esc(vd['name'])}<div class='muted' style='font-size:11px'>{_esc(vd.get('description',''))}</div></td>"
            f"<td><b>{SIGNS[vd['asc_sign']]}</b></td><td style='font-size:12px;line-height:1.45'>{_esc(pl_str)}</td></tr>"
        )

    ga9_rows = "".join(
        f"<tr><td><b>{p}</b></td><td>{_esc(v['planet_sign'])}</td><td>{_esc(v['stronger_own_sign'])}</td><td><b>{_esc(v['graha_arudha_sign'])}</b></td></tr>"
        for p, v in ga9.items()
    )

    # Full Vimshottari variations (ALL 9 Mahadasas!)
    vv_rows = []
    for k in ("kshema_4th_star", "utpanna_5th_star", "adhana_8th_star", "lagna_vimshottari"):
        v = vv16.get(k)
        if isinstance(v, dict):
            m_all = ", ".join(f"{m['lord']} ({m['start']}→{m['end']})" for m in v.get("mahadasas", []))
            vv_rows.append(
                f"<tr><td><b>{_esc(v.get('variation', k))}</b></td><td>{_esc(v.get('starting_star', '—'))}</td>"
                f"<td>{_esc(v.get('first_lord', '—'))} ({v.get('balance_years', 0):.2f}y)</td>"
                f"<td style='font-size:11.5px;line-height:1.45'>{_esc(m_all)}</td></tr>"
            )

    # Full Varga Narayana, Lagna Kendradi, Niryaana Shoola & Relative Shoola Dasas (ALL 12 periods!)
    dasa_pvr_rows = []
    for vk, vd in vnd18.items():
        p_all = ", ".join(f"{x['sign']} ({x['years']}y: {x['start']}→{x['end']})" for x in vd.get("periods", []))
        dasa_pvr_rows.append(f"<tr><td><b>{_esc(vd.get('system', vk))}</b></td><td>Seed: {_esc(vd.get('dasa_seed',''))}</td><td style='font-size:11.5px;line-height:1.45'>{_esc(p_all)}</td></tr>")
    lk_seq = ", ".join(f"{x['sign']} ({x['years']}y: {x['start']}→{x['end']})" for x in lk19["periods"])
    dasa_pvr_rows.append(f"<tr><td><b>{_esc(lk19['system'])}</b></td><td>Seed: {_esc(lk19['seed'])} ({_esc(lk19['direction'])})</td><td style='font-size:11.5px;line-height:1.45'>{_esc(lk_seq)}</td></tr>")
    ns_seq = ", ".join(f"{x['sign']} ({x['years']}y{' ★Trishoola' if x.get('is_trishoola') else ''}: {x['start']}→{x['end']})" for x in ns22["periods"])
    dasa_pvr_rows.append(f"<tr><td><b>{_esc(ns22['system'])}</b></td><td>Seed: {_esc(ns22['seed'])} ({_esc(ns22['direction'])})</td><td style='font-size:11.5px;line-height:1.45'>{_esc(ns_seq)}</td></tr>")
    for rk, rv in rs23.items():
        if isinstance(rv, dict) and "periods" in rv:
            p_all = ", ".join(f"{x['sign']} ({x['years']}y: {x['start']}→{x['end']})" for x in rv["periods"])
            dasa_pvr_rows.append(f"<tr><td><b>{_esc(rk.replace('_',' ').title())}</b></td><td>Seed: {_esc(rv.get('seed',''))}</td><td style='font-size:11.5px;line-height:1.45'>{_esc(p_all)}</td></tr>")

    py_cards = "".join(
        f"<div class='item-card'><div class='item-head'><b>{_esc(y['name'])}</b> <span class='badge ok'>{_esc(y['category'])}</span></div>"
        f"<div style='font-size:12.5px;margin-top:4px'><b>Planets:</b> {_esc(', '.join(y['planets']))} &bull; {_esc(y['effect'])}</div></div>"
        for y in py11
    ) or "<p class='muted'>No specialized PVR Ch. 11–13 yogas detected.</p>"

    # Family member Lagnas (D-12 parents, D-3 siblings, D-7 children)
    fam_lines = []
    for k, v in pf13.get("d12_parents", {}).items():
        if isinstance(v, dict):
            fam_lines.append(f"<li><b>D-12 {_esc(k.replace('_',' ').title())}:</b> House sign {_esc(v.get('house_sign',''))} (Lord {_esc(v.get('lord',''))}) &rarr; Effective Lagna in D-12: <b>{_esc(v.get('member_lagna_sign',''))}</b></li>")
    for k, v in pf13.get("d3_siblings", {}).items():
        if isinstance(v, dict):
            fam_lines.append(f"<li><b>D-3 {_esc(k.replace('_',' ').title())}:</b> Effective Lagna in D-3: <b>{_esc(v.get('member_lagna_sign',''))}</b></li>")
    for k, v in pf13.get("d7_children", {}).items():
        if isinstance(v, dict):
            fam_lines.append(f"<li><b>D-7 {_esc(k.replace('_',' ').title())}:</b> Effective Lagna in D-7: <b>{_esc(v.get('member_lagna_sign',''))}</b></li>")

    st_rows = "".join(
        f"<tr><td><b>{_esc(tk)}</b></td><td class='mono'>#{tv['offset_from_janma']}</td><td><b>{_esc(tv['nakshatra'])}</b></td><td style='font-size:12px'>{_esc(tv['meaning'])}</td></tr>"
        for tk, tv in st26["special_taras"].items()
    )

    nr = sb26["natal_references"]
    t32 = rm14["table32_three_pairs"]

    return (
        '<div class="card classical-book-card" data-book="pvr">'
        '<div class="sec-bar"><h3 style="margin:0">&#128216; Book 3: P.V.R. Narasimha Rao &mdash; Integrated Approach</h3>'
        '<span class="badge info">All 37 Chapters Audited — Complete Details</span></div>'
        + _explain(
            "P.V.R. Narasimha Rao's Integrated Jyotish Toolkit",
            "This textbook blends Parashara, Jaimini, and Tajaka systems into practical modern tools: Extended Divisional Charts (D-5 fame, D-6 health, D-8 sudden events, D-11 unearned wealth), "
            "Paaka Lagna (where your Lagna lord sits — showing what truly nourishes you), Rudra & Maheswara (longevity & liberation rulers), "
            "specialized Divisional Narayana Dasas (separate timelines for home D-4, marriage D-9, and career D-10), Shoola Dasas for health vigilance, "
            "11 Special Taras & Sarvatobhadra transit anchors, and Upapada/Rajyapada weekday fasting remedies."
        )
        + _kv_grid([
            ("Paaka Lagna (Ch. 13)", f"{pf13['paaka_lagna']['sign']} (H{pf13['paaka_lagna']['house']}, Lagna Lord {pf13['paaka_lagna']['lord']})"),
            ("Rudra & Trishoola (Ch. 14)", f"{rm14['rudra']} in {rm14['rudra_sign']} (Trishoola: {', '.join(rm14['trishoola_rasis'])})"),
            ("Maheswara (Ch. 14)", f"{rm14['maheswara']} — {rm14['maheswara_basis']}"),
            ("Table 32 Longevity (Ch. 14)", f"{t32['category']} (Paramaayush {t32['paramaayush_years_table34']} yrs; 8th-lord check: {rm14['eighth_lord_method_ch14_5']['category']})"),
            ("Marriage Fasting Day (Ch. 34)", f"{ff34['marriage_fasting_day']['recommended_weekday']} (Upapada {ff34['marriage_fasting_day']['upapada_sign']}, Lord {ff34['marriage_fasting_day']['upapada_lord']})"),
            ("Career Fasting Day (Ch. 34)", f"{ff34['career_fasting_day']['recommended_weekday']} (Rajyapada A10 {ff34['career_fasting_day']['rajyapada_sign']}, Lord {ff34['career_fasting_day']['rajyapada_lord']})"),
        ])
        + '<details open style="margin-top:12px"><summary><b>1. Extended Non-Standard Vargas (D-5, D-6, D-8, D-11 — Ch. 6), PVR Graha Arudhas (Ch. 9), Family Lagnas (Ch. 13) &amp; PVR Yogas</b></summary>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Varga</th><th>Name &amp; Life Focus</th><th>Lagna</th><th>All 9 Planetary Signs</th></tr></thead><tbody>{"".join(ev_rows)}</tbody></table></div>'
        + f'<div class="two-col" style="margin-top:8px"><div class="tbl-wrap"><h4 style="margin:0 0 6px">PVR Ch. 9.5 Graha Arudhas</h4><table><thead><tr><th>Planet</th><th>In Sign</th><th>Stronger Own Sign</th><th>Graha Arudha</th></tr></thead><tbody>{ga9_rows}</tbody></table></div>'
        + f'<div class="item-card"><b>Family-Member Lagnas inside Divisional Charts (Ch. 13):</b><ul style="margin:6px 0 0 18px;font-size:12.5px;line-height:1.5">{"".join(fam_lines) or "<li class=muted>Computed from D-12/D-3/D-7.</li>"}</ul></div></div>'
        + f'<div class="two-col" style="margin-top:8px">{py_cards}</div></details>'
        + '<details style="margin-top:10px"><summary><b>2. Complete Vimshottari Variations (Ch. 16), Varga Narayana (Ch. 18), Lagna Kendradi (Ch. 19) &amp; Shoola Dasas (Ch. 22–23)</b></summary>'
        + _explain(
            "How to Use These Specialized Timelines",
            "Kshema/Utpanna/Adhana Vimshottari count from the 4th, 5th, and 8th stars from your Moon to cross-check major turning points. "
            "Varga Narayana Dasas give dedicated timelines for property/home (D-4), marriage/dharma (D-9), and career (D-10). "
            "Niryaana & Relative Shoola Dasas flag vulnerable health windows (marked ★Trishoola) for proactive preventive care."
        )
        + f'<div class="tbl-wrap"><table><thead><tr><th>Vimshottari Variation</th><th>Start Star</th><th>1st Lord &amp; Balance</th><th>Complete Mahadasa Sequence</th></tr></thead><tbody>{"".join(vv_rows)}</tbody></table></div>'
        + f'<div class="tbl-wrap" style="margin-top:8px"><table><thead><tr><th>Rasi / Varga / Shoola Dasa</th><th>Seed / Direction</th><th>Complete 12-Period Sequence &amp; Dates</th></tr></thead><tbody>{"".join(dasa_pvr_rows)}</tbody></table></div></details>'
        + '<details style="margin-top:10px"><summary><b>3. All 11 Special Taras, Sarvatobhadra Natal Anchors (Ch. 26) &amp; Purushartha Finger Remedies (Ch. 34)</b></summary>'
        + f'<div class="item-card" style="margin-top:8px;font-size:12.5px"><b>Sarvatobhadra Natal Anchors (protect these from malefic transits):</b> Janma Nakshatra = <b>{_esc(nr["janma_nakshatra"])}</b> | Lagna = <b>{_esc(nr["lagna_rasi"])}</b> | Weekday = <b>{_esc(nr["janma_vara"])}</b> | Janma Tithi = #{nr["janma_tithi"]["number"]} ({_esc(nr["janma_tithi"]["group"])}) | Karma Tithi = #{nr["karma_tithi"]["number"]} | Dhana Tithi = #{nr["dhana_tithi"]["number"]}</div>'
        + f'<div class="tbl-wrap" style="margin-top:8px"><table><thead><tr><th>Special Tara</th><th>Offset</th><th>Your Nakshatra</th><th>What Happens When Planets Transit This Star</th></tr></thead><tbody>{st_rows}</tbody></table></div>'
        + '<div class="item-card" style="margin-top:8px;font-size:12.5px"><b>Purushartha Ring-Finger Guide (PVR Ch. 34.2):</b> '
        + " &bull; ".join(f"<b>{_esc(k)}:</b> {_esc(v)}" for k, v in ff34["purushartha_finger_mapping"].items())
        + '</div></details>'
        + '</div>'
    )


# ---------------------------------------------------------------------------
# Book 4: Mantreswara's Phaladeepika (Complete, Zero Truncation)
# ---------------------------------------------------------------------------

def _build_phaladeepika_html(d: dict, tip_fn) -> str:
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
        f"<tr><td><b>{_esc(rn)}</b></td><td>{_esc(rv['tenth_sign'])} (Lord {_esc(rv['tenth_lord'])})</td>"
        f"<td>{_esc(rv['tenth_lord_d9_sign'])} (<b>{_esc(rv['tenth_lord_d9_lord'])}</b>)</td>"
        f"<td style='font-size:12px'>{_esc(rv['livelihood_indication'])}<div class='muted' style='font-size:11px'>{_esc(rv['homeland_vs_abroad'])}</div></td></tr>"
        for rn, rv in lv5.items()
    )

    y_cards = "".join(
        f"<div class='item-card'><div class='item-head'><b>{_esc(y['name'])}</b> <span class='badge info'>{_esc(y['source'])}</span></div>"
        f"<div style='font-size:12.5px;margin-top:4px'><b>Planets:</b> {_esc(', '.join(y['planets']))}<br>{_esc(y['effect'])}</div></div>"
        for y in (y67 + pv27)
    ) or "<p class='muted'>No Mantreswara Ch. 6–7 or Ch. 27 yogas triggered.</p>"

    cj_cards = "".join(
        f"<li><b>{_esc(' + '.join(c['planets']))}</b> in {_esc(c['sign'])} (House {c['house']}): {_esc(c['effect'])}</li>"
        for c in cj18
    ) or "<li class='muted'>No two-planet Rasi conjunctions present.</li>"

    samb_str = ", ".join(f"{x['pair'][0]}–{x['pair'][1]} ({'/'.join(x['connections'])})" for x in hr15["five_fold_sambandhas_v30"])
    kbn_str = "; ".join(x["note"] for x in hr15["karako_bhava_nashaya_v26"]) or "None"
    ex_str = "; ".join(x["note"] for x in hr15["auspicious_sign_exemptions_v29"]) or "None"

    tv_rows = "".join(
        f"<tr><td><b>{_esc(k.replace('_',' ').title())}</b></td><td class='mono'>{_esc(v['formatted'])}</td>"
        f"<td>{_esc(v['sign'])} / D-9 {_esc(v['navamsa'])}</td><td>{_esc(v['transit_trigger'])}</td><td class='muted'>{_esc(v['verse'])}</td></tr>"
        for k, v in tv17.get("transit_caution_points", {}).items()
    )

    vg = lc13["vishaghatika"]
    fp24 = av24["financial_prosperity_v38"]
    sa24 = av24["sav_event_ages_v41_43"]

    return (
        '<div class="card classical-book-card" data-book="phaladeepika">'
        '<div class="sec-bar"><h3 style="margin:0">&#128215; Book 4: Mantreswara\'s Phaladeepika</h3>'
        '<span class="badge info">All 28 Chapters Audited — Complete Details</span></div>'
        + _explain(
            "Mantreswara's Phaladeepika (Applied Predictive Classic)",
            "Phaladeepika is prized for its clear, quantitative formulas: Pradeepta Avasthas (exact +100% to -100% planetary yield), "
            "Chandrakriya/Avastha/Vela (micro-subdivisions of your Moon's Nakshatra), 10th-lord Navamsa livelihood rules, "
            "Mantreswara's 12 Auspicious & 12 Dusthana/Vipareeta House-Lord Yogas, all 5 Neechabhanga cancellation rules, "
            "Beeja/Kshetra fertility points & Santhana Tithi, Vishaghatika & 3-Pair longevity checks, and Horasara Ashtakavarga event ages."
        )
        + _kv_grid([
            ("Chandrakriya (Ch. 4 — 1/60 Star)", f"#{ck4['chandrakriya']['number']} of 60 — {ck4['chandrakriya']['effect']}"),
            ("Chandra Avastha (Ch. 4 — 1/12 Star)", f"#{ck4['chandra_avastha']['number']} of 12 — {ck4['chandra_avastha']['effect']}"),
            ("Chandravela (Ch. 4 — 1/36 Star)", f"#{ck4['chandravela']['number']} of 36 — {ck4['chandravela']['effect']}"),
            ("Beeja Sphuta (Male Vitality, Ch. 12)", f"{pr12['beeja_sphuta_male']['formatted']} (D-9 {pr12['beeja_sphuta_male']['navamsa']} — {pr12['beeja_sphuta_male']['fecundity']})"),
            ("Kshetra Sphuta (Female Vitality, Ch. 12)", f"{pr12['kshetra_sphuta_female']['formatted']} (D-9 {pr12['kshetra_sphuta_female']['navamsa']} — {pr12['kshetra_sphuta_female']['fecundity']})"),
            ("Santhana Tithi (Ch. 12)", f"#{pr12['santhana_tithi']['tithi_number']} ({pr12['santhana_tithi']['paksha']} — {pr12['santhana_tithi']['verdict']})"),
        ])
        + '<details open style="margin-top:12px"><summary><b>1. Pradeepta Avasthas with Exact % Yields (Ch. 3) &amp; Arohini/Avarohini Dasa Quality (Ch. 20)</b></summary>'
        + _explain(
            "Pradeepta Avastha % & Arohini vs. Avarohini Dasas",
            "Positive percentages (+40% to +100%) mean a planet is comfortable and delivers strong auspicious results; negative percentages (-40% to -100%) indicate debilitation, combustion, or enemy placement needing patience/remedies. "
            "Arohini (ascending from debilitation toward exaltation) means steady upward progress during that planet's Dasa; Avarohini (descending) means slower momentum."
        )
        + f'<div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Pradeepta Avastha (Ch. 3)</th><th>Effect %</th><th>Dasa Class (Ch. 20 v.56)</th><th>Timing (v.33)</th><th>Dignity Yield (v.30)</th></tr></thead><tbody>{"".join(av_rows)}</tbody></table></div>'
        + (f'<div class="item-card" style="margin-top:6px;font-size:12.5px"><b>Ch. 20 v.24 Sequence Cautions:</b> {_esc("; ".join(dq20["sequence_cautions_v24"]))}</div>' if dq20.get("sequence_cautions_v24") else "")
        + '</details>'
        + '<details style="margin-top:10px"><summary><b>2. 10th-Lord Navamsa Livelihood (Ch. 5), Two-Planet Conjunctions (Ch. 18) &amp; House Sambandhas (Ch. 15)</b></summary>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Reference</th><th>10th Sign &amp; Lord</th><th>10th-Lord Navamsa</th><th>Prescribed Career &amp; Homeland Note (Ch. 5)</th></tr></thead><tbody>{lv_rows}</tbody></table></div>'
        + f'<div class="item-card" style="margin-top:8px"><b>Two-Planet Conjunctions Present (Ch. 18):</b><ul style="margin:4px 0 0 18px;font-size:12.5px;line-height:1.5">{cj_cards}</ul></div>'
        + f'<div class="item-card" style="margin-top:8px;font-size:12.5px;line-height:1.5"><b>Ch. 15 Karako Bhava Nashaya (v.26):</b> {_esc(kbn_str)}<br>'
        + f'<b>Ch. 15 Dual-Owner Auspicious Exemptions (v.29):</b> {_esc(ex_str)}<br>'
        + f'<b>Ch. 15 All 5-Fold Planetary Connections (v.30):</b> {_esc(samb_str or "None")}</div></details>'
        + f'<details style="margin-top:10px"><summary><b>3. Mantreswara Yogas, All 5 Neechabhanga Rules &amp; Pravrajya Ascetic Yogas ({len(y67) + len(pv27)} detected — Ch. 6, 7 &amp; 27)</b></summary>'
        + f'<div class="two-col" style="margin-top:8px">{y_cards}</div></details>'
        + '<details style="margin-top:10px"><summary><b>4. Longevity Checks (Ch. 13), Preventive Transit Sphutas (Ch. 17) &amp; Horasara Ashtakavarga Formulas (Ch. 24)</b></summary>'
        + '<div class="item-card" style="margin-top:8px;font-size:12.5px;line-height:1.55">'
        + f'<b>Vishaghatika (Ch. 13 v.8):</b> {_esc(vg["nakshatra"])} at {vg["elapsed_ghatikas"]} gh (Sensitive Window: {_esc(vg["visha_window_ghatikas"])} gh) &rarr; <b>{"ACTIVE" if vg["in_vishaghatika"] else "Clear"}</b> | Dinamrityu={"Active" if lc13["dinamrityu_active"] else "Clear"} | Dinaroga={"Active" if lc13["dinaroga_active"] else "Clear"}<br>'
        + f'<b>3-Pair Divisional Longevity (v.14):</b> D-3={_esc(lc13["three_divisional_pairs_v14"]["pair_A_D3"])}, D-9={_esc(lc13["three_divisional_pairs_v14"]["pair_B_D9"])}, D-12={_esc(lc13["three_divisional_pairs_v14"]["pair_C_D12"])}<br>'
        + f'<b>3-Pair Friendship Longevity (v.15):</b> Moon-Lord/8th={_esc(lc13["three_friendship_pairs_v15"]["moon_lord_vs_8th_from_moon"])}, L1/L8={_esc(lc13["three_friendship_pairs_v15"]["lagna_lord_vs_8th_lord"])}, L1/Sun={_esc(lc13["three_friendship_pairs_v15"]["lagna_lord_vs_sun"])}<br>'
        + f'<b>Saturn Longevity Point (v.18):</b> {_esc(lc13["saturn_longevity_point_v18"]["formatted"])} | <b>Ch. 17 22nd Drekkana:</b> {_esc(tv17["khar_22nd_drekkana_sign"])} (Lord {_esc(tv17["khar_22nd_drekkana_lord"])})<br>'
        + f'<b>Ch. 24 AV Prosperity Ratio (H11&gt;H10, H12&lt;H11, H1&gt;H12):</b> <b>{"Satisfied" if fp24["satisfied"] else "Not Fully Met"}</b> (H1:{fp24["sav_h1_h10_h11_h12"]["H1"]}, H10:{fp24["sav_h1_h10_h11_h12"]["H10"]}, H11:{fp24["sav_h1_h10_h11_h12"]["H11"]}, H12:{fp24["sav_h1_h10_h11_h12"]["H12"]})<br>'
        + f'<b>Ch. 24 AV Ayurdaya:</b> {av24["ashtakavarga_ayurdaya_v27_32"]["total_years"]}y | <b>Saturn BAV Stress Ages (v.14):</b> {av24["saturn_bav_stress_ages_v14"]["lagna_to_saturn"]}y &amp; {av24["saturn_bav_stress_ages_v14"]["saturn_to_lagna"]}y | <b>Benefic SAV Auspicious Age (v.43):</b> {sa24["benefic_auspicious_age"]}y | <b>Caution SAV Ages (Sat/Mars/Rahu):</b> {sa24["saturn_caution_ages"]}, {sa24["mars_caution_age"]}y, {sa24["rahu_caution_age"]}y<br>'
        + f'<b>Santhana Tithi Remedy (Ch. 12):</b> {_esc(pr12["santhana_tithi"]["remedy"])} | <b>Progeny Dasa Trigger Star (v.27):</b> {_esc(pr12["progeny_dasa_trigger_v27"]["nakshatra"])} (Lord {_esc(pr12["progeny_dasa_trigger_v27"]["dasa_lord"])})'
        + '</div>'
        + f'<div class="tbl-wrap" style="margin-top:8px"><h4 style="margin:0 0 6px">Ch. 17 Preventive Health-Caution Transit Sphutas</h4><table><thead><tr><th>Sphuta Formula</th><th>Position</th><th>Sign / Navamsa</th><th>Transit Trigger</th><th>Ref</th></tr></thead><tbody>{tv_rows}</tbody></table></div></details>'
        + '</div>'
    )


# ---------------------------------------------------------------------------
# Book 5: Varahamihira's Brihat Jataka (Complete, Zero Truncation)
# ---------------------------------------------------------------------------

def _build_brihat_jataka_html(d: dict, tip_fn) -> str:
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
        f"<td class='mono'>{ay7['pindayurdaya_bj7']['lagna_navamsa_years']:.2f}y <span class='muted'>(Sign alt: {ay7['pindayurdaya_bj7']['lagna_sign_years']:.2f}y)</span></td>"
        f"<td class='mono'>{ay7['satyacharya_amsayurdaya_bj7']['lagna_amsa_years']:.2f}y</td>"
        f"<td class='mono'>{ay7['pindayurdaya_bj7']['lagna_navamsa_years']:.2f}y</td></tr>"
    )
    ay_rows.append(
        f"<tr style='font-weight:700'><td>TOTAL LONGEVITY</td>"
        f"<td class='mono'>{ay7['pindayurdaya_bj7']['total_years_navamsa_lagna']:.2f}y <span class='muted'>(Sign alt: {ay7['pindayurdaya_bj7']['total_years_sign_lagna']:.2f}y)</span></td>"
        f"<td class='mono'>{ay7['satyacharya_amsayurdaya_bj7']['total_years']:.2f}y</td>"
        f"<td class='mono'>{ay7['jeevasarma_ayurdaya_bj7']['total_years']:.2f}y</td></tr>"
    )

    vd_rows = []
    for md in vd8["dasas"]:
        ad_str = ", ".join(f"{a['lord']} [{a['role']}: {a['years']:.2f}y]" for a in md["antardasas"])
        vd_rows.append(f"<tr><td><b>{_esc(md['lord'])}</b></td><td class='mono'>{md['years']:.2f}y</td><td style='font-size:12px;line-height:1.45'>{_esc(ad_str)}</td></tr>")

    vastu_rows = "".join(
        f"<tr><td><b>{p}</b></td><td>{_esc(v['room'])}</td><td><b>{_esc(v['best_direction'])}</b></td><td class='mono'>{v['trikona_bindus']} bindus</td></tr>"
        for p, v in sv9["vastu_room_directions"].items()
    )

    ls9 = sv9["three_life_sections"]
    cnt21 = vk["varga_dignity_counts_bj21"]
    canc_html = "".join(f"<li>{_esc(x)}</li>" for x in bc6["cancellations"]) or "<li class='muted'>No special Ch. 6 Balarishta Bhanga triggers active.</li>"

    return (
        '<div class="card classical-book-card" data-book="brihat_jataka">'
        '<div class="sec-bar"><h3 style="margin:0">&#128213; Book 5: Varahamihira\'s Brihat Jataka</h3>'
        '<span class="badge info">All 28 Chapters Audited — Complete Details</span></div>'
        + _explain(
            "Varahamihira's Brihat Jataka (6th-Century Masterwork)",
            "Varahamihira's classic introduces the 36 iconic Drekkana Swarupas (visual archetypes of your rising 10° decanate), "
            "the 27 Moon Nakshatra personality portraits, all 3 classical mathematical Ayurdaya longevity systems side by side, "
            "Varahamihira's own Ayurdaya Dasa with exact 1 : 1/2 : 1/3 : 1/7 : 1/4 sub-period shares, "
            "and Ashtakavarga Vastu room directions showing which compass direction brings the strongest energy for each room in your home."
        )
        + _kv_grid([
            ("Rising Drekkana Swarupa (Ch. 27)", f"#{ds27['index_1_to_36']} {ds27['label']} (Lord {ds27['lord']} — {', '.join(ds27['tags'])})"),
            ("Janma Nakshatra (Ch. 16)", vk["janma_nakshatra_bj16"]["nakshatra"]),
            ("Varahamihira Pindayu (Ch. 7)", f"{ay7['pindayurdaya_bj7']['total_years_navamsa_lagna']:.2f} yrs (Navamsa Lagna)"),
            ("Satyacharya Amsayu (Ch. 7)", f"{ay7['satyacharya_amsayurdaya_bj7']['total_years']:.2f} yrs (Endorsed by Varahamihira)"),
            ("Varahamihira Dasa Seed (Ch. 8)", f"{vd8['strongest_initiator']} (Lagna Dasa Quality: {vd8['lagna_dasa_quality_v8']})"),
            ("SAV Strongest Life Third (Ch. 9)", f"{ls9['strongest_section']} (Early Pi–Ge:{ls9['early_Pi_Ge']} | Mid Cn–Li:{ls9['middle_Cn_Li']} | Late Sc–Aq:{ls9['late_Sc_Aq']})"),
        ])
        + '<div class="item-card" style="margin-top:12px;font-size:12.5px;line-height:1.55">'
        + f'<b>Drekkana Swarupa Iconography (Ch. 27):</b> {_esc(ds27["iconography"])}<br>'
        + f'<b>Moon in {_esc(vk["janma_nakshatra_bj16"]["nakshatra"])} (Ch. 16):</b> {_esc(vk["janma_nakshatra_bj16"]["delineation"])}<br>'
        + f'<b>Ch. 15 Special Yogas:</b> Scientific Author Yoga={"Present" if vk["scientific_author_yoga_ch15_v4"] else "No"} | Rajarshi (Saturn H9 Unaspected)={"Present" if vk["rajarshi_saturn_h9_yoga_ch15_v4"] else "No"}<br>'
        + f'<b>Ch. 21 Dignity Counts:</b> Own Sign={cnt21["own_sign_count"]} | Friendly Sign={cnt21["friendly_sign_count"]} | Enemy/Debil={cnt21["enemy_or_debil_count"]} | '
        + f'<b>Ch. 22 Kendra Karaka Planets:</b> {_esc(", ".join(vk["karaka_planets_bj22"]["kendra_dignified_karakas"]) or "None")} ({_esc("; ".join(vk["karaka_planets_bj22"]["special_10th_karakas"]) or "No mutual-10th special Karakas")})</div>'
        + '<details open style="margin-top:12px"><summary><b>1. Three Classical Ayurdaya Longevity Systems Compared (Ch. 7: Pinda, Satyacharya Amsa &amp; Jeevasarma)</b></summary>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Body</th><th>Varahamihira Pindayu</th><th>Satyacharya Amsayu</th><th>Jeevasarma Ayurdaya</th></tr></thead><tbody>{"".join(ay_rows)}</tbody></table></div></details>'
        + '<details style="margin-top:10px"><summary><b>2. Varahamihira Ayurdaya Dasa (Ch. 8 — Complete Sequence &amp; Exact 1 : 1/2 : 1/3 : 1/7 : 1/4 Sub-Periods)</b></summary>'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Mahadasa Lord</th><th>Years</th><th>Antardasa Breakdown (with House Role)</th></tr></thead><tbody>{"".join(vd_rows)}</tbody></table></div></details>'
        + '<details style="margin-top:10px"><summary><b>3. Ashtakavarga Vastu Room Directions (Ch. 9) &amp; Balarishta Cancellations (Ch. 6)</b></summary>'
        + f'<div class="two-col" style="margin-top:8px"><div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Home Room / Area</th><th>Best Compass Direction</th><th>Max Trikona Bindus</th></tr></thead><tbody>{vastu_rows}</tbody></table></div>'
        + f'<div class="item-card"><b>Ch. 6 Balarishta Bhanga Protections ({bc6["cancellation_count"]} active):</b><ul style="margin:6px 0 0 18px;font-size:12.5px;line-height:1.5">{canc_html}</ul></div></div></details>'
        + '</div>'
    )


# ---------------------------------------------------------------------------
# Books 6 & 7: Dr. B.V. Raman & G.D. Vasudev (Complete, Zero Truncation)
# ---------------------------------------------------------------------------

def _build_raman_html(d: dict, tip_fn) -> str:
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
            f"<td>{_esc(', '.join(hi['aspecting_lord'] + hi['conjoined_lord']) or '—')}</td>"
            f"<td>{_esc(hi['lord_from_moon'])} / {_esc(hi['karaka'])}</td>"
            f"<td><b>{_esc(', '.join(hi['primary_timing_planets']))}</b></td></tr>"
        )

    du_rows = []
    for ref_n, ref_d in du2["by_reference"].items():
        c_str = ", ".join(f"{c['planet']} (H{c['house']}, {c.get('dignity', c.get('note',''))}: {c['units']}u)" for c in ref_d["contributors"]) or "None (0u)"
        du_rows.append(f"<tr><td><b>{_esc(ref_n)}</b></td><td class='mono'><b>{ref_d['subtotal_units']}u</b></td><td style='font-size:12px'>{_esc(c_str)}</td></tr>")

    # ALL 9 planets with ALL reasons (zero truncation!)
    mk_rows = "".join(
        f"<tr><td><b>{_esc(m['planet'])}</b></td><td class='mono'><b>{m['units']}</b></td><td style='font-size:11.5px;line-height:1.45'>{_esc('; '.join(m['reasons']) or 'None')}</td></tr>"
        for m in cm2["maraka_power_units_chart35_method"]
    )

    mt_tiers = mt2["marriage_timing_tiers_ch11"]
    mt_tier_rows = "".join(
        f"<tr><td><b>{_esc(k.replace('_',' ').title())}</b></td><td><b>{_esc(', '.join(v) or '—')}</b></td></tr>"
        for k, v in mt_tiers.items()
    )

    indu = ws1["indu_lagna_wealth_ch5"]
    fy = ws1["financial_turning_years_ch5"]
    np6 = ws1["nakshatra_parivartana_ch6"]
    sib6 = ws1["sibling_navamsa_count_ch6"]
    cg = cm2["seven_chidra_grahas_p111"]
    m3 = tm1["marakas_three_tier_ch3"]
    ms_c9 = med1["mental_stress_caution_patterns_ch9"]
    tara_str = ", ".join(f"H{t['house']} {t['lord']} ({t['tara']})" for t in tm1["tara_cautions_on_lords_ch4"]) or "None"
    d212 = tm1["dwirdwadasa_2_12_pairs"]
    d212_str = ", ".join(f"{p[0]}–{p[1]}" for p in d212["pairs"]) or "None"
    h11_gains = ", ".join(f"{list(x.keys())[0]} ({list(x.values())[0]})" for x in ge2["eleventh_house_gain_sources_ch15"]) or "No physical planets inside H11 (judge via 11th lord)"
    mandi_str = ", ".join(f"{k.replace('_', ' ').title()}: {v}" for k, v in cm2.get("mandi_varga_transit_signs_p114", {}).items()) or "—"

    return (
        '<div class="card classical-book-card" data-book="raman">'
        '<div class="sec-bar"><h3 style="margin:0">&#128217; Books 6 &amp; 7: Dr. B.V. Raman &amp; G.D. Vasudev &mdash; How to Judge a Horoscope (Vols. 1 &amp; 2)</h3>'
        '<span class="badge info">All 17 Chapters &amp; 12 Houses Audited — Complete Details</span></div>'
        + _explain(
            "How to Judge a Horoscope (Applied Step-by-Step Judgment)",
            "Dr. B.V. Raman and Gayatri Devi Vasudev focus on practical, real-life horoscope reading across all 12 houses: "
            "Indu Lagna wealth grading, 36-Drekkana financial turning years, Subtle Nakshatra exchanges, 3-case career determination, "
            "quantitative Kuja/Malefic Dosha units (with the 25% matching rule), 7-tier marriage timing, 5-factor house-activation Dasa/Bhukti tables for all 12 houses, "
            "7 Chidra Grahas & Chart 35 Maraka Power Units, Homeland vs. Foreign Residence, Ayurvedic medical constitution, and Bhavartha Ratnakara H12 fortune."
        )
        + _kv_grid([
            ("Indu Lagna Wealth (Vol. 1 Ch. 5)", f"{indu['indu_sign']} — {indu['grade']}"),
            ("Primary Career Planet (Vol. 2 Ch. 14)", f"{pr2['primary_vocational_planet']} ({pr2['career_category']})"),
            ("Kuja/Malefic Dosha Units (Vol. 2 p. 64)", f"{du2['total_dosha_units']}u total (Lagna {du2['lagna_dosha_units']}u)"),
            ("Ayurvedic Constitution (Vol. 1 Ch. 9)", f"{med1['dominant_planet_constitution']['strongest_planet']} — {med1['dominant_planet_constitution']['tridosha']}"),
            ("Foreign Sahams (Vol. 2 Ch. 13)", f"Paradesa: {ft2['paradesa_saham_p229']['formatted']} | Jalapathana: {ft2['jalapathana_saham_p230']['formatted']}"),
            ("5th-House Emotional Tattva (Vol. 1 Ch. 8)", f"{evp1['fifth_house_tattva_ch8']['element']} ({evp1['fifth_house_tattva_ch8']['sign']})"),
        ])
        + '<details open style="margin-top:12px"><summary><b>1. Profession (Vol. 2 Ch. XIV), Foreign Travel (Ch. XIII) &amp; Indu Lagna Wealth / Siblings (Vol. 1 Ch. V–VI)</b></summary>'
        + '<div class="two-col" style="margin-top:8px">'
        + f'<div class="item-card" style="font-size:12.5px;line-height:1.55"><b>3-Case Vocational Determinant (p. 246):</b> {_esc(pr2["determinant_case_p246"])}<br>'
        + f'<b>Strongest Anchor:</b> {_esc(pr2["strongest_reference_anchor"])} &rarr; H10 {_esc(pr2["tenth_sign_from_anchor"])} (10th Lord {_esc(pr2["tenth_lord"])}, D-9 Lord {_esc(pr2["tenth_lord_d9_lord"])}, Occupants: {_esc(", ".join(pr2["tenth_occupants"]) or "Vacant")})<br>'
        + f'<b>Career Profile:</b> {_esc(pr2["vocational_profile"])}<br>'
        + f'<b>H10 Element / Modality Style:</b> {_esc(pr2["h10_element_style"])} {_esc(pr2["h10_modality_style"])}<br>'
        + f'<b>Karakamsa Career Clue (p. 278):</b> {_esc(pr2["karakamsa_career_clue_p278"])}<br>'
        + f'<b>11th House Gain Channels (Ch. XV):</b> {_esc(h11_gains)} (H11 Lord Adverse Tara: {"Yes" if ge2["eleventh_lord_adverse_tara_p365"] else "No"})</div>'
        + f'<div class="item-card" style="font-size:12.5px;line-height:1.55"><b>Indu Lagna ({_esc(indu["indu_sign"])}):</b> {_esc(indu["grade"])}<br>'
        + f'<b>Occupants / Aspectors on Indu Lagna:</b> Occ={_esc(", ".join(indu["occupants"]) or "None")} | Asp={_esc(", ".join(indu["aspecting_planets"]) or "None")}<br>'
        + f'<b>Wealth-Giving Dasas:</b> {_esc(", ".join(indu["wealth_giving_dasas"]) or "—")} | <b>Expense/Loss Dasas:</b> {_esc(", ".join(indu["expense_loss_dasas"]) or "—")}<br>'
        + f'<b>Drekkana #{fy["drekkana_1_to_3"]} Important Financial Ages:</b> {_esc(", ".join(str(x) for x in fy["important_years"]))}<br>'
        + f'<b>Subtle Nakshatra Parivartana (p. 156):</b> {_esc("; ".join(x["note"] for x in np6) or "None")}<br>'
        + f'<b>Sibling Navamsa Indicator (p. 128):</b> 3rd Lord {_esc(sib6["third_lord"])} in Navamsa #{sib6["third_lord_navamsa_number"]} (UK Elder={sib6["uttara_kalamrita_elder_navamsas_H11"]}, Younger={sib6["uttara_kalamrita_younger_navamsas_H3"]})<br>'
        + f'<b>Homeland vs. Foreign Residence (p. 218):</b> {_esc(ft2["homeland_vs_abroad_p218"]["verdict"])} (12th from L1 = {_esc(ft2["homeland_vs_abroad_p218"]["twelfth_from_L1_sign"])}, Planet {_esc(ft2["homeland_vs_abroad_p218"]["determinant_planet"])})<br>'
        + f'<b>Foreign Travel Purposes:</b> {_esc("; ".join(ft2["foreign_travel_purposes_p218"]))}</div></div></details>'
        + '<details style="margin-top:10px"><summary><b>2. Marriage Timing (7 Tiers), Kuja Dosha Units (Vol. 2 Ch. XI), Education, Vahana, Progeny &amp; Moksha</b></summary>'
        + '<div class="two-col" style="margin-top:8px">'
        + f'<div><div class="tbl-wrap"><table><thead><tr><th>Dosha Frame</th><th>Units</th><th>Full Contributor Breakdown</th></tr></thead><tbody>{"".join(du_rows)}</tbody></table></div>'
        + f'<div class="tbl-wrap" style="margin-top:8px"><h4 style="margin:0 0 6px">7-Tier Marriage-Timing Dasa/Bhukti Selector (p. 18–24)</h4><table><thead><tr><th>Priority Tier</th><th>Capable Planets</th></tr></thead><tbody>{mt_tier_rows}</tbody></table></div>'
        + f'<div class="item-card" style="margin-top:8px;font-size:12px"><b>Marriage Jupiter Transit Points (p. 19):</b> L1+L7 = {_esc(mt2["jupiter_transit_points_p19"]["L1_plus_L7"]["formatted"])} | Moon+L7 = {_esc(mt2["jupiter_transit_points_p19"]["Moon_plus_L7"]["formatted"])}<br>'
        + f'<b>Delay Flags:</b> {_esc("; ".join(mt2["delay_indicators"]) or "None")} | <b>Dual-Sign L7+Venus:</b> {"Yes" if mt2["dual_sign_L7_and_Venus"] else "No"} | <b>Mars–Venus Conj:</b> {"Yes" if mt2["mars_venus_conjunction"]["present"] else "No"}</div></div>'
        + f'<div class="item-card" style="font-size:12.5px;line-height:1.55"><b>Education Aptitudes (Ch. 7):</b> {_esc("; ".join(evp1["education_aptitudes_ch7"]) or "General")}<br>'
        + f'<b>Vahana (Vehicle) Yogas (Ch. 7 &amp; 10):</b> {_esc("; ".join(evp1["vahana_yogas_ch7_10"]) or "Standard")}<br>'
        + f'<b>5th-House Emotional Tattva (Ch. 8):</b> {_esc(evp1["fifth_house_tattva_ch8"]["temperament"])}<br>'
        + f'<b>Beeja / Kshetra Affliction Check (Ch. 8):</b> Beeja Rahu={evp1["beeja_kshetra_checks_ch8"]["beeja_rahu_conj"]}, 5th Mals={_esc(", ".join(evp1["beeja_kshetra_checks_ch8"]["beeja_5th_malefics"]) or "None")} | Kshetra Rahu={evp1["beeja_kshetra_checks_ch8"]["kshetra_rahu_conj"]}, 5th Mals={_esc(", ".join(evp1["beeja_kshetra_checks_ch8"]["kshetra_5th_malefics"]) or "None")}<br>'
        + f'<b>Progeny Navamsa Indicator (p. 240):</b> 5th Lord {_esc(evp1["progeny_navamsa_indicator_ch8"]["fifth_lord"])} ({evp1["progeny_navamsa_indicator_ch8"]["navamsas_gained"]} Navamsas &times; {evp1["progeny_navamsa_indicator_ch8"]["multiplier"]} = {evp1["progeny_navamsa_indicator_ch8"]["upper_estimate"]})<br>'
        + f'<b>Bhavartha Ratnakara H12 Karaka Fortune (Vol. 2 p. 422):</b> {_esc("; ".join(ge2["bhavartha_ratnakara_h12_fortunes_p422"]) or "No natural Karaka placed in H12")}<br>'
        + f'<b>Moksha / Spiritual Liberation Yogas (Vol. 2 p. 422):</b> {_esc("; ".join(ge2["moksha_spiritual_yogas_p422"]) or "None triggered")}</div></div></details>'
        + '<details style="margin-top:10px"><summary><b>3. Complete 12-House 5-Factor Timing Influencer Map (Vols. 1 &amp; 2, Houses 1–12)</b></summary>'
        + _explain(
            "How to Read the 12-House Timing Map",
            "To know WHICH Dasa or Antardasa will trigger events for any house (e.g., H4 for buying a home, H7 for marriage, H10 for career promotion), look at the 'Top Dasa/Bhukti Activators' column on the right. Planets holding 2 or more connections to that house are its strongest timing triggers."
        )
        + f'<div class="tbl-wrap"><table><thead><tr><th>H</th><th>Lord</th><th>Occupants</th><th>Aspecting House</th><th>Linked to Lord</th><th>Moon-Lord / Karaka</th><th>Top Dasa/Bhukti Activators</th></tr></thead><tbody>{"".join(h12_rows)}</tbody></table></div>'
        + f'<p style="font-size:12px;margin-top:6px"><b>Vipat/Pratyak/Naidhana Tara Cautions on H1–H6 Lords:</b> {_esc(tara_str)}<br>'
        + f'<b>Dwirdwadasa (2/12) Planet Pairs ({d212["count"]} pairs — {"Elevated" if d212["elevated"] else "Normal"}):</b> {_esc(d212_str)}</p></details>'
        + '<details style="margin-top:10px"><summary><b>4. All 7 Chidra Grahas, Complete 9-Planet Maraka Power Units (Vol. 2 Ch. XII) &amp; Ayurvedic Medical Screening (Vol. 1 Ch. IX)</b></summary>'
        + '<div class="two-col" style="margin-top:8px">'
        + f'<div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Maraka Units</th><th>All Scoring Reasons (Rasi/D-9 Lagna &amp; Moon)</th></tr></thead><tbody>{mk_rows}</tbody></table></div>'
        + f'<div class="item-card" style="font-size:12.5px;line-height:1.55"><b>All 7 Chidra Grahas (Vol. 2 p. 111):</b><br>'
        + f'1. 8th Lord: <b>{_esc(cg["1_eighth_lord"])}</b> | 2. H8 Occupants: {_esc(", ".join(cg["2_eighth_occupants"]) or "None")} | 3. H8 Aspectors: {_esc(", ".join(cg["3_eighth_aspectors"]) or "None")}<br>'
        + f'4. 22nd Drekkana Lord: <b>{_esc(cg["4_22nd_drekkana_lord"])}</b> | 5. L8 Associates: {_esc(", ".join(cg["5_eighth_lord_associates"]) or "None")}<br>'
        + f'6. <b>64th Navamsa from Moon Lord: {_esc(cg["6_64th_navamsa_from_moon_lord"])}</b> | 7. Bitter Enemies of L8: {_esc(", ".join(cg["7_bitter_enemies_of_L8"]) or "None")}<br>'
        + f'<b>Mandi Varga Transit Signs (p. 114):</b> {_esc(mandi_str)}<br>'
        + f'<b>3-Tier Marakas (Vol. 1 Ch. 3):</b> Primary L2/L7={_esc(", ".join(m3["primary"]["lords_of_H2_and_H7"]))} (Mal Assoc: {_esc(", ".join(m3["primary"]["malefic_associates_of_L2_L7_strongest"]) or "None")}, H2/7 Occ: {_esc(", ".join(m3["primary"]["malefic_occupants_of_H2_H7"]) or "None")}) | Secondary L3/L8={_esc(", ".join(m3["secondary"]["lords_of_H3_and_H8"]))} | Tertiary Weakest={_esc(m3["tertiary"]["weakest_planet_in_chart"])}<br>'
        + f'<b>Ayurvedic Constitution &amp; Disease Seat (Ch. 9):</b> {_esc(med1["dominant_planet_constitution"]["strongest_planet"])} ({_esc(med1["dominant_planet_constitution"]["tridosha"])}) | Organ: {_esc(med1["dominant_planet_constitution"]["governed_organ"])} | Seat: {_esc(med1["lagna_disease_seat_ch9"])}<br>'
        + f'<b>Preventive Mental-Stress Patterns:</b> {_esc("; ".join(ms_c9["patterns_triggered"]) or "None triggered")} (Jupiter Protective Antidote: {"Present" if ms_c9["jupiter_antidote_present"] else "Absent"})</div></div></details>'
        + '</div>'
    )


def build_classical_library_tab_html(d: dict, guide_html: str, tip_fn) -> str:
    """Build the complete Classical Library (All 7 Books) tab with Plain-English Synthesis, book filters, live search, and Expand/Collapse All."""
    filter_bar = (
        '<div class="card" style="padding:14px 18px">'
        f'{guide_html}'
        '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">'
        '<div style="display:flex;flex-wrap:wrap;gap:6px">'
        '<button type="button" class="tab-btn active cls-bk-btn" onclick="setClassicalBook(this,\'all\')">All 7 Books</button>'
        '<button type="button" class="tab-btn cls-bk-btn" onclick="setClassicalBook(this,\'synthesis\')">Plain-English Summary</button>'
        '<button type="button" class="tab-btn cls-bk-btn" onclick="setClassicalBook(this,\'bphs\')">BPHS (Vols. 1&ndash;2)</button>'
        '<button type="button" class="tab-btn cls-bk-btn" onclick="setClassicalBook(this,\'pvr\')">PVR Narasimha Rao</button>'
        '<button type="button" class="tab-btn cls-bk-btn" onclick="setClassicalBook(this,\'phaladeepika\')">Phaladeepika</button>'
        '<button type="button" class="tab-btn cls-bk-btn" onclick="setClassicalBook(this,\'brihat_jataka\')">Brihat Jataka</button>'
        '<button type="button" class="tab-btn cls-bk-btn" onclick="setClassicalBook(this,\'raman\')">B.V. Raman (Vols. 1&ndash;2)</button>'
        '</div>'
        '<div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">'
        '<button type="button" class="btn-outline" style="padding:6px 10px;font-size:12px" onclick="toggleClassicalDetails(true)">Expand All</button>'
        '<button type="button" class="btn-outline" style="padding:6px 10px;font-size:12px" onclick="toggleClassicalDetails(false)">Collapse All</button>'
        '<input id="classicalSearch" type="search" placeholder="Search any rule (e.g. Indu, Chandrakriya, Argala, Vastu, Saham)..." oninput="filterClassical()" style="max-width:320px">'
        '</div></div></div>'
    )
    return (
        filter_bar
        + _build_plain_english_synthesis(d)
        + _build_core_mechanics_html(d)
        + _build_bphs_html(d, tip_fn)
        + _build_pvr_html(d, tip_fn)
        + _build_phaladeepika_html(d, tip_fn)
        + _build_brihat_jataka_html(d, tip_fn)
        + _build_raman_html(d, tip_fn)
    )
