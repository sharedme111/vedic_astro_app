"""
Tier-1 Research & Data-Science Analytics Web UI Builder (v2.25.0).

Renders:
  1. Crisp Inline SVG 2D Planetary Power Quadrant (Horsepower vs. Harmony)
  2. Dedicated Tab 16: Research & Analytics (#t-research):
       - 4 Calibrated Multi-Book Ensemble Scorecards (0-100) + Population Percentiles
       - 2D Planetary Power Quadrant SVG + Planet Percentile Breakdown
       - H.R. Seshadri Iyer Yogi / Duplicate Yogi / Avayogi / Dasha Yogi & Dagdha (Zero) Rasis
       - C.S. Patel 24 Pushkara Navamsas, 12 Pushkara Bhagas & 64th Navamsa (Lagna/Moon/Sun)
       - K.N. Rao Double-Transit Marriage Timing Window Scanner (Vivah Saham + 6 Parameters)
       - Monte Carlo Yoga Rarity & Shannon Information Salience Table
"""

import html


def _esc(v) -> str:
    return html.escape(str(v), quote=True)


def render_power_quadrant_svg(quadrant_planets: list, theme: str = "celestial") -> str:
    """Render an inline vector SVG 2D Planetary Power Quadrant (X=Shadbala Ratio, Y=Harmony 0-100)."""
    dark = (theme == "midnight")
    bg = "#131722" if dark else "#ffffff"
    panel_bg = "#1b2131" if dark else "#fafbfd"
    grid_c = "#2d3548" if dark else "#e2e8f0"
    axis_c = "#64748b" if dark else "#475569"
    txt_c = "#e2e8f0" if dark else "#1e293b"
    sub_c = "#94a3b8" if dark else "#64748b"

    W, H = 560, 350
    ml, mr, mt, mb = 60, 26, 34, 48
    pw, ph = W - ml - mr, H - mt - mb

    # X domain: 0.4 to 1.85 (Shadbala Ratio, split at 1.0)
    x_min, x_max = 0.40, 1.85
    y_min, y_max = 0.0, 100.0

    def sx(val):
        v = max(x_min, min(x_max, float(val)))
        return ml + ((v - x_min) / (x_max - x_min)) * pw

    def sy(val):
        v = max(y_min, min(y_max, float(val)))
        return mt + ph - ((v - y_min) / (y_max - y_min)) * ph

    x10 = sx(1.0)
    y50 = sy(50.0)

    p_colors = {
        "Sun": "#f59e0b", "Moon": "#60a5fa", "Mars": "#ef4444", "Mercury": "#10b981",
        "Jupiter": "#eab308", "Venus": "#ec4899", "Saturn": "#6366f1",
    }

    parts = [
        f'<svg viewBox="0 0 {W} {H}" width="100%" style="max-width:{W}px;height:auto;border-radius:10px;border:1px solid {grid_c};background:{bg}" role="img" aria-label="2D Planetary Power Quadrant">',
        f'<rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="{panel_bg}"/>',
        # Soft quadrant tinting
        f'<rect x="{x10:.1f}" y="{mt}" width="{(ml+pw-x10):.1f}" height="{(y50-mt):.1f}" fill="#10b981" fill-opacity="0.08"/>',
        f'<rect x="{ml}" y="{mt}" width="{(x10-ml):.1f}" height="{(y50-mt):.1f}" fill="#3b82f6" fill-opacity="0.06"/>',
        f'<rect x="{x10:.1f}" y="{y50:.1f}" width="{(ml+pw-x10):.1f}" height="{(mt+ph-y50):.1f}" fill="#f59e0b" fill-opacity="0.08"/>',
        f'<rect x="{ml}" y="{y50:.1f}" width="{(x10-ml):.1f}" height="{(mt+ph-y50):.1f}" fill="#94a3b8" fill-opacity="0.07"/>',
    ]

    # Grid lines
    for xv in (0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8):
        px = sx(xv)
        dash = '' if xv == 1.0 else ' stroke-dasharray="3,3"'
        sw = "1.6" if xv == 1.0 else "0.9"
        col = axis_c if xv == 1.0 else grid_c
        parts.append(f'<line x1="{px:.1f}" y1="{mt}" x2="{px:.1f}" y2="{mt+ph}" stroke="{col}" stroke-width="{sw}"{dash}/>')
        parts.append(f'<text x="{px:.1f}" y="{mt+ph+16}" text-anchor="middle" font-size="10" fill="{sub_c}">{xv:.1f}x</text>')

    for yv in (0, 25, 50, 75, 100):
        py = sy(yv)
        dash = '' if yv == 50 else ' stroke-dasharray="3,3"'
        sw = "1.6" if yv == 50 else "0.9"
        col = axis_c if yv == 50 else grid_c
        parts.append(f'<line x1="{ml}" y1="{py:.1f}" x2="{ml+pw}" y2="{py:.1f}" stroke="{col}" stroke-width="{sw}"{dash}/>')
        parts.append(f'<text x="{ml-8}" y="{py+3.5:.1f}" text-anchor="end" font-size="10" fill="{sub_c}">{yv}</text>')

    # Quadrant corner labels
    parts += [
        f'<text x="{ml+pw-6}" y="{mt+14}" text-anchor="end" font-size="9.5" font-weight="700" fill="#10b981">SUPERSTARS (High Power + High Harmony)</text>',
        f'<text x="{ml+6}" y="{mt+14}" text-anchor="start" font-size="9.5" font-weight="700" fill="#3b82f6">GOOD INTENT (Needs Support)</text>',
        f'<text x="{ml+pw-6}" y="{mt+ph-7}" text-anchor="end" font-size="9.5" font-weight="700" fill="#d97706">INTENSE CHALLENGE (High Power + Friction)</text>',
        f'<text x="{ml+6}" y="{mt+ph-7}" text-anchor="start" font-size="9.5" font-weight="700" fill="{sub_c}">DORMANT / QUIET</text>',
        f'<text x="{ml+pw/2:.1f}" y="20" text-anchor="middle" font-size="12" font-weight="700" fill="{txt_c}">2D Planetary Power Quadrant (Horsepower vs. Harmony)</text>',
        f'<text x="{ml+pw/2:.1f}" y="{H-10}" text-anchor="middle" font-size="10.5" font-weight="600" fill="{txt_c}">Horsepower: Shadbala Strength Ratio (1.0x = BPHS Minimum)</text>',
        f'<text x="16" y="{mt+ph/2:.1f}" text-anchor="middle" font-size="10.5" font-weight="600" fill="{txt_c}" transform="rotate(-90 16 {mt+ph/2:.1f})">Harmony: Dignity Quality (0–100)</text>',
    ]

    # Plot 7 planets with slight anti-collision jitter on text labels
    placed = []
    for item in quadrant_planets:
        p = item["planet"]
        cx, cy = sx(item["horsepower_ratio"]), sy(item["harmony_score"])
        col = p_colors.get(p, "#6366f1")
        dy = -11
        for ox, oy in placed:
            if abs(cx - ox) < 38 and abs(cy - oy) < 20:
                dy = 17
                break
        placed.append((cx, cy))
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="8" fill="{col}" fill-opacity="0.9" stroke="{bg}" stroke-width="1.8">'
            f'<title>{_esc(p)}: Shadbala Ratio={item["horsepower_ratio"]:.2f}x ({item["shadbala_rupas"]:.2f}R), Harmony={item["harmony_score"]:.1f}/100 — {_esc(item["quadrant"])}</title></circle>'
        )
        parts.append(f'<text x="{cx:.1f}" y="{cy+dy:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{txt_c}">{_esc(p[:3])} ({item["harmony_score"]:.0f})</text>')

    parts.append("</svg>")
    return "".join(parts)


def build_research_analytics_tab_html(d: dict, guide_html: str, theme: str = "celestial") -> str:
    """Build Tab 16: Tier-1 Research (Seshadri Iyer, C.S. Patel, K.N. Rao) & Data-Science Analytics."""
    ds = d["data_science_analytics"]
    sesh = d["seshadri_iyer_yogi"]
    push = d["pushkara_patel"]
    knr = d["kn_rao_marriage_timing"]

    # 1. Calibrated Multi-Book Ensemble Scorecards (0-100)
    ens_cards = []
    for e in ds["ensemble_indices"]:
        sc = e["score"]
        cls = "ok" if sc >= 62 else ("info" if sc >= 46 else "warn")
        bar_c = "#10b981" if sc >= 62 else ("#3b82f6" if sc >= 46 else "#f59e0b")
        ens_cards.append(
            f'<div class="item-card"><div class="item-head"><b>{_esc(e["domain"])}</b>'
            f'<span class="badge {cls}">{sc:.0f} / 100 &bull; {_esc(e["band"])}</span></div>'
            f'<div style="height:8px;background:rgba(148,163,184,0.22);border-radius:6px;margin:8px 0 6px;overflow:hidden">'
            f'<div style="width:{sc:.1f}%;height:100%;background:{bar_c};border-radius:6px"></div></div>'
            f'<div class="muted" style="font-size:11.5px"><b>Independent Pillars:</b> {_esc(e["pillars"])}</div></div>'
        )

    # Population Percentile Chips
    pct_chips = "".join(
        f'<div class="cheat-card"><div class="muted" style="font-size:10.5px;text-transform:uppercase;font-weight:700">{_esc(v["label"])}</div>'
        f'<div class="cheat-h" style="font-size:14px">{_esc(v["value"])} <span class="badge info">{v["percentile"]:.0f}th %ile</span></div></div>'
        for v in ds["percentiles"].values()
    )

    # 2. 2D Planetary Power Quadrant SVG + Table
    quad_svg = render_power_quadrant_svg(ds["power_quadrant"], theme=theme)
    quad_rows = "".join(
        f"<tr><td><b>{_esc(x['planet'])}</b></td>"
        f"<td class='mono'>{x['shadbala_rupas']:.2f}R ({x['horsepower_ratio']:.2f}x) <span class='muted'>{x['shadbala_percentile']:.0f}%ile</span></td>"
        f"<td class='mono'>{x['vimsopaka_16']:.1f}/20 <span class='muted'>{x['vimsopaka_percentile']:.0f}%ile</span></td>"
        f"<td class='mono'><b>{x['harmony_score']:.1f}</b>/100</td>"
        f"<td><span class='badge {x['badge_cls']}'>{_esc(x['quadrant'])}</span></td></tr>"
        for x in ds["power_quadrant"]
    )

    # 3. H.R. Seshadri Iyer: Yogi, Duplicate Yogi, Avayogi, Dasha Yogi & Zero Rasis
    dy = sesh.get("dasha_yogi") or {}
    sesh_summary = (
        f'<div class="cheat-grid" style="margin-bottom:10px">'
        f'<div class="cheat-card"><div class="muted" style="font-size:10.5px;font-weight:700">YOGI POINT &amp; PLANET</div><div class="cheat-h">{_esc(sesh["yogi_planet"])} ({_esc(sesh["yogi_point_formatted"])}, {_esc(sesh["yogi_nakshatra"])})</div></div>'
        f'<div class="cheat-card"><div class="muted" style="font-size:10.5px;font-weight:700">DUPLICATE YOGI</div><div class="cheat-h">{_esc(sesh["duplicate_yogi"])} (Lord of {_esc(sesh["yogi_sign"])})</div></div>'
        f'<div class="cheat-card"><div class="muted" style="font-size:10.5px;font-weight:700">AVAYOGI (OBSTACLE / INVERTER)</div><div class="cheat-h">{_esc(sesh["avayogi_planet"])} ({_esc(sesh["avayogi_nakshatra"])})</div></div>'
        f'<div class="cheat-card"><div class="muted" style="font-size:10.5px;font-weight:700">DAGDHA (ZERO) RASIS (TITHI #{sesh["tithi_in_paksha"]})</div><div class="cheat-h">{_esc(", ".join(sesh["zero_rasis"]) or "None (Purnima/Amavasya)")}</div></div>'
        f'<div class="cheat-card"><div class="muted" style="font-size:10.5px;font-weight:700">RUNNING DASHA YOGI</div><div class="cheat-h">{_esc(dy.get("dasha_yogi_planet", "—"))} (for {_esc(dy.get("dasa_lord", "—"))} MD)</div></div>'
        f'</div>'
    )
    sesh_rows = "".join(
        f"<tr><td><b>{p}</b></td><td><span class='house-pill'>H{v['house']}</span> {_esc(v['sign'])}</td>"
        f"<td><span class='badge {'ok' if 'Yogi' in v['status'] or 'Revived' in v['status'] or 'Inverted' in v['status'] else ('warn' if 'Caution' in v['status'] or 'Strained' in v['status'] else 'neutral')}'>{_esc(v['status'])}</span></td>"
        f"<td style='font-size:12px'>{_esc(', '.join(v['roles']) or 'Neutral')}{(' — ' + _esc(v['note'])) if v['note'] else ''}</td></tr>"
        for p, v in sesh["by_planet"].items()
    )

    # 4. C.S. Patel: Pushkara Navamsas, Pushkara Bhagas & 64th Navamsa (Lagna/Moon/Sun)
    p_rows = "".join(
        f"<tr><td><b>{_esc(b)}</b></td><td>{_esc(v['sign'])} {v['degree']:.2f}&deg;</td>"
        f"<td>D-9 #{v['navamsa_part']} ({_esc(v['navamsa_sign'])})</td>"
        f"<td><span class='badge {'ok' if (v['in_pushkara_navamsa'] and not v['dusthana_cancelled']) else ('warn' if v['dusthana_cancelled'] else 'neutral')}'>{_esc(v['status'])}</span></td>"
        f"<td>{('<span class=' + chr(34) + 'badge ok' + chr(34) + '>Pushkara Bhaga (±1°)</span>') if v['in_pushkara_bhaga'] else ('<span class=' + chr(34) + 'muted' + chr(34) + '>—</span>')}</td></tr>"
        for b, v in push["by_body"].items()
    )
    n64 = push["navamsa_64th"]
    n64_html = (
        '<div class="cheat-grid" style="margin-top:10px">'
        + "".join(
            f'<div class="cheat-card"><div class="muted" style="font-size:10.5px;font-weight:700">64TH NAVAMSA ({lbl})</div>'
            f'<div class="cheat-h" style="font-size:12.5px">{_esc(v["rasi_sign"])} D-9 {_esc(v["navamsa_sign"])} (Lord {_esc(v["navamsa_lord"])})</div>'
            f'<div class="muted" style="font-size:11px">Transit sensitive arc: {_esc(v["degree_range"])}</div></div>'
            for lbl, v in [("FROM LAGNA", n64["from_lagna"]), ("FROM MOON", n64["from_moon"]), ("FROM SUN", n64["from_sun"])]
        )
        + '</div>'
    )

    # 5. K.N. Rao Double-Transit Marriage Timing Window Scanner
    kn_rows = "".join(
        f"<tr style='{'background:rgba(16,185,129,0.08)' if 'Peak' in w['tier'] else ('background:rgba(59,130,246,0.06)' if 'Strong' in w['tier'] else '')}'>"
        f"<td class='mono'><b>{w['year']}</b> (Age {w['age']})</td>"
        f"<td class='mono'>{_esc(w['vimshottari'])}</td><td>{_esc(w['chara_md'])}</td>"
        f"<td>Ju:{_esc(w['jupiter_sign'][:2])} / Sa:{_esc(w['saturn_sign'][:2])}</td>"
        f"<td class='mono'><b>{w['score_out_of_6']}/6</b></td>"
        f"<td><span class='badge {'ok' if 'Peak' in w['tier'] else ('info' if 'Strong' in w['tier'] else 'neutral')}'>{_esc(w['tier'])}</span></td>"
        f"<td style='font-size:11.5px'>{_esc(', '.join(w['parameters_met']) or '—')}</td></tr>"
        for w in knr["windows"]
    )

    # 6. Yoga Rarity & Salience Audit (Shannon Bits)
    yr_rows = "".join(
        f"<tr><td><b>{_esc(y['name'])}</b> <span class='muted'>({_esc(y['category'])})</span></td>"
        f"<td><span class='badge {y['badge_cls']}'>{_esc(y['rarity_tier'])}</span></td>"
        f"<td class='mono'>{y['base_rate_pct']:.1f}% of charts</td>"
        f"<td class='mono'>{y['info_bits']:.2f} bits</td></tr>"
        for y in ds["yoga_rarity"]
    )

    return (
        '<div class="card">'
        f'{guide_html}'
        '<div class="sec-bar"><h3 style="margin:0">&#128202; Calibrated Multi-Book Ensemble Indices (0&ndash;100) &amp; Population Percentiles</h3>'
        '<span class="badge ok">Monte Carlo Calibrated (N=400 / N=2,800)</span></div>'
        '<p class="muted" style="margin:4px 0 12px;font-size:12.5px">Because classical indicators across BPHS, Phaladeepika, Brihat Jataka, PVR &amp; B.V. Raman are statistically independent, combining them into calibrated indices dramatically reduces single-rule noise and shows where this chart ranks in the general population.</p>'
        f'<div class="two-col">{"".join(ens_cards)}</div>'
        f'<div class="cheat-grid" style="margin-top:12px">{pct_chips}</div>'
        '</div>'
        '<div class="card">'
        '<div class="sec-bar"><h3 style="margin:0">&#127919; 2D Planetary Power Quadrant: Horsepower vs. Harmony</h3>'
        '<span class="badge info">2 Orthogonal Latent Factors</span></div>'
        '<p class="muted" style="margin:4px 0 12px;font-size:12.5px"><b>How to Read:</b> Shadbala (horizontal axis) measures <i>how loudly/powerfully</i> a planet acts; Harmony (vertical axis: Subhanka + Vimsopaka + Pradeepta) measures <i>how smoothly or favorably</i> it delivers. Top-Right = chart Superstars; Bottom-Right = intense struggle/testing.</p>'
        '<div class="two-col" style="align-items:center">'
        f'<div style="text-align:center">{quad_svg}</div>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Horsepower (Shadbala)</th><th>Vimsopaka-16</th><th>Harmony</th><th>Quadrant</th></tr></thead><tbody>{quad_rows}</tbody></table></div>'
        '</div></div>'
        '<div class="card">'
        '<div class="sec-bar"><h3 style="margin:0">&#128293; H.R. Seshadri Iyer: Yogi, Avayogi &amp; Dagdha (Zero) Rasis</h3>'
        '<span class="badge info">New Techniques of Prediction Vols. I&ndash;II</span></div>'
        '<p class="muted" style="margin:4px 0 10px;font-size:12.5px"><b>Why this matters:</b> Explains why an otherwise strong natal planet sometimes underdelivers in its Dasa — planets placed in or ruling a birth-Tithi <b>Zero (Dagdha) Rasi</b> lose outer force <i>unless retrograde</i>, while the <b>Birth Yogi</b> and <b>Duplicate Yogi</b> catalyze breakthroughs.</p>'
        f'{sesh_summary}'
        f'<div class="tbl-wrap"><table><thead><tr><th>Planet</th><th>Position</th><th>Seshadri Iyer Status</th><th>Roles &amp; Theory Notes</th></tr></thead><tbody>{sesh_rows}</tbody></table></div>'
        '</div>'
        '<div class="card">'
        '<div class="sec-bar"><h3 style="margin:0">&#128142; C.S. Patel: 24 Pushkara Navamsas, Pushkara Bhagas &amp; 64th Navamsa</h3>'
        '<span class="badge info">Navamsa in Astrology / Chandra Kala Nadi</span></div>'
        '<p class="muted" style="margin:4px 0 10px;font-size:12.5px"><b>How to Read:</b> Pushkara Navamsas (22.2% of zodiac) nourish and protect planets — especially the 3 supreme <b>Vargottama-Pushkara</b> slots (2.8% rarity) — unless the Navamsa sign falls in H6/H8/H12 of the Rasi chart. Below are also the <b>64th Navamsa</b> health-caution triggers from Lagna, Moon, and Sun.</p>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Body</th><th>Rasi Position</th><th>Navamsa</th><th>Pushkara Navamsa Status</th><th>Pushkara Bhaga</th></tr></thead><tbody>{p_rows}</tbody></table></div>'
        f'{n64_html}'
        '</div>'
        '<div class="card">'
        '<div class="sec-bar"><h3 style="margin:0">&#128141; K.N. Rao Double-Transit Marriage Timing Window Scanner</h3>'
        f'<span class="badge ok">Vivah Saham: {_esc(knr["vivah_saham"]["formatted"])} &bull; Peak Years: {_esc(", ".join(str(y) for y in knr["peak_years"]) or "Check extended span")}</span></div>'
        f'<p class="muted" style="margin:4px 0 10px;font-size:12.5px">Scans annual windows across K.N. Rao\'s empirical marriage parameters (<i>N=218 study</i>): <b>P1</b> Vimshottari 1/7 D-1/D-9, <b>P2</b> Chara Dasa on DK/DKN/UL, <b>P3</b> Jupiter on Vivah Saham ({_esc(knr["vivah_saham"]["formula"])}), <b>P4</b> Saturn+Jupiter Double Transit, <b>P6</b> Jupiter on natal {_esc(knr["p6_karaka"])}, and <b>O2</b> Saturn on DK ({_esc(knr["darakaraka_7scheme"]["planet"])} in {_esc(knr["darakaraka_7scheme"]["rasi"])}).</p>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Year (Age)</th><th>Vimshottari</th><th>Chara MD</th><th>Ju / Sa Transit</th><th>Score</th><th>Window Tier</th><th>Parameters Triggered</th></tr></thead><tbody>{kn_rows}</tbody></table></div>'
        '</div>'
        '<div class="card">'
        '<div class="sec-bar"><h3 style="margin:0">&#128269; Monte Carlo Yoga Rarity &amp; Salience Audit</h3>'
        '<span class="badge info">Ranked Rarest &rarr; Most Common</span></div>'
        '<p class="muted" style="margin:4px 0 10px;font-size:12.5px">Separates genuinely rare, high-signal yogas (&lt;15% of humans, high Shannon bits) from common combinations (&gt;65% base rate) so you know which yogas truly define this chart.</p>'
        f'<div class="tbl-wrap"><table><thead><tr><th>Detected Yoga</th><th>Rarity Tier</th><th>Population Base Rate</th><th>Information Gain</th></tr></thead><tbody>{yr_rows}</tbody></table></div>'
        '</div>'
    )
