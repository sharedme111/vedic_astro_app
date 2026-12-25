"""
Chart Renderers:
  - ASCII South Indian chart with width-aware wrapping (aligned borders even for crowded signs)
  - Clean, XML-escaped, theme-aware SVG South Indian & North Indian Diamond charts
    supporting 'celestial' (new default), 'midnight' (dark cosmos), and 'classic' (parchment).
"""

import html
from .constants import SIGNS, SIGN_SHORT, PLANET_SHORT


SVG_THEMES = {
    "celestial": {
        "bg": "#fcfcff",
        "lagna_bg": "#eef2ff",
        "center_bg": "#f5f3ff",
        "outer_stroke": "#312e81",
        "inner_stroke": "#4f46e5",
        "title": "#1e1b4b",
        "sign_num": "#b45309",
        "planet": "#0f172a",
        "asc": "#be123c",
        "center_sub": "#4338ca",
    },
    "midnight": {
        "bg": "#0f172a",
        "lagna_bg": "#1e1b4b",
        "center_bg": "#172036",
        "outer_stroke": "#f59e0b",
        "inner_stroke": "#b45309",
        "title": "#f8fafc",
        "sign_num": "#fbbf24",
        "planet": "#e2e8f0",
        "asc": "#fb7185",
        "center_sub": "#fcd34d",
    },
    "classic": {
        "bg": "#fffdf7",
        "lagna_bg": "#fef3c7",
        "center_bg": "#fffbeb",
        "outer_stroke": "#92400e",
        "inner_stroke": "#b45309",
        "title": "#1e293b",
        "sign_num": "#b45309",
        "planet": "#1e293b",
        "asc": "#991b1b",
        "center_sub": "#92400e",
    },
}


def _svg_palette(theme: str) -> dict:
    return SVG_THEMES.get((theme or "celestial").lower().strip(), SVG_THEMES["celestial"])


def _group_by_sign(asc_sign: int, planet_signs: dict, retro_map: dict = None) -> dict:
    """Group short planet labels (and 'Asc') by 0-indexed sign."""
    retro_map = retro_map or {}
    buckets = {i: [] for i in range(12)}
    buckets[asc_sign].append("Asc")
    for p, s_idx in planet_signs.items():
        tag = PLANET_SHORT.get(p, p[:2])
        if retro_map.get(p) and p not in ("Sun", "Moon"):
            tag += "(R)"
        buckets[s_idx].append(tag)
    return buckets


def _wrap_tokens(items: list, max_width: int, max_lines: int) -> list:
    """Greedy width-aware word wrapper so ASCII cell lines never exceed max_width."""
    lines = []
    cur = ""
    for tok in items:
        cand = f"{cur} {tok}".strip()
        if len(cand) <= max_width:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = tok[:max_width]
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = (lines[-1][: max(0, max_width - 2)] + "..")[:max_width]
    while len(lines) < max_lines:
        lines.append("")
    return lines


def render_south_indian_ascii(title: str, asc_sign: int, planet_signs: dict, retro_map: dict = None) -> str:
    """Render a classic South Indian 4x4 grid chart in plain ASCII with guaranteed aligned borders."""
    buckets = _group_by_sign(asc_sign, planet_signs, retro_map)
    cell_w = 14

    def cell_lines(s_idx):
        hdr = f"{SIGN_SHORT[s_idx]}"
        body = _wrap_tokens(buckets[s_idx], cell_w, 3)
        return [f"{hdr:<{cell_w}}"] + [f"{ln:<{cell_w}}" for ln in body]

    col_dash = "-" * (cell_w + 2)
    center_w = 2 * (cell_w + 2) + 1
    border = "+" + "+".join([col_dash] * 4) + "+"
    mid_border = f"+{col_dash}+{' ' * center_w}+{col_dash}+"
    lines = [border]

    def row_str(sign_list):
        cols = [cell_lines(s) for s in sign_list]
        out = []
        for r in range(4):
            out.append("| " + " | ".join(cols[c][r] for c in range(4)) + " |")
        return out

    lines.extend(row_str([11, 0, 1, 2]))
    lines.append(border)

    c10, c3 = cell_lines(10), cell_lines(3)
    inner_cw = center_w - 2
    center_r1 = [
        f"{title[:inner_cw]:^{inner_cw}}",
        f"{'South Indian Chart':^{inner_cw}}",
        f"{('Lagna: ' + SIGNS[asc_sign])[:inner_cw]:^{inner_cw}}",
        " " * inner_cw,
    ]
    for r in range(4):
        lines.append(f"| {c10[r]} | {center_r1[r]} | {c3[r]} |")
    lines.append(mid_border)

    c9, c4 = cell_lines(9), cell_lines(4)
    for r in range(4):
        lines.append(f"| {c9[r]} | {' ' * inner_cw} | {c4[r]} |")
    lines.append(border)

    lines.extend(row_str([8, 7, 6, 5]))
    lines.append(border)
    return "\n".join(lines)


def render_north_indian_svg(
    title: str,
    asc_sign: int,
    planet_signs: dict,
    retro_map: dict = None,
    size: int = 360,
    theme: str = "celestial",
) -> str:
    """Render a classic North Indian Diamond Chart as standalone crisp XML-escaped SVG."""
    buckets = _group_by_sign(asc_sign, planet_signs, retro_map)
    pal = _svg_palette(theme)
    S = size
    M = S / 2.0
    Q1 = S / 4.0
    Q3 = 3.0 * S / 4.0
    safe_title = html.escape(str(title))

    house_centers = {
        1:  (M, Q1),
        2:  (Q1, S * 0.105),
        3:  (S * 0.105, Q1),
        4:  (Q1, M),
        5:  (S * 0.105, Q3),
        6:  (Q1, S * 0.895),
        7:  (M, Q3),
        8:  (Q3, S * 0.895),
        9:  (S * 0.895, Q3),
        10: (Q3, M),
        11: (S * 0.895, Q1),
        12: (Q3, S * 0.105),
    }

    sign_num_pos = {
        1:  (M, M - 14),
        2:  (Q1, S * 0.215),
        3:  (S * 0.205, Q1 + 4),
        4:  (M - 18, M + 4),
        5:  (S * 0.205, Q3 + 4),
        6:  (Q1, S * 0.785),
        7:  (M, M + 21),
        8:  (Q3, S * 0.785),
        9:  (S * 0.795, Q3 + 4),
        10: (M + 18, M + 4),
        11: (S * 0.795, Q1 + 4),
        12: (Q3, S * 0.215),
    }

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S + 26}" width="{S}" height="{S + 26}" style="width:100%;max-width:{S}px;height:auto;display:block;margin:0 auto;font-family:system-ui,-apple-system,sans-serif;">',
        f'<text x="{M}" y="17" text-anchor="middle" font-size="13" font-weight="700" fill="{pal["title"]}">{safe_title} (North Indian)</text>',
        '<g transform="translate(0,24)">',
        f'<rect x="2" y="2" width="{S-4}" height="{S-4}" fill="{pal["bg"]}" stroke="{pal["outer_stroke"]}" stroke-width="2" rx="8" ry="8"/>',
        # Highlight House 1 (top center diamond) subtly so beginners spot Lagna immediately
        f'<polygon points="{M},2 {Q3},{Q1} {M},{M} {Q1},{Q1}" fill="{pal["lagna_bg"]}" stroke="none"/>',
        f'<line x1="2" y1="2" x2="{S-2}" y2="{S-2}" stroke="{pal["inner_stroke"]}" stroke-width="1.3"/>',
        f'<line x1="{S-2}" y1="2" x2="2" y2="{S-2}" stroke="{pal["inner_stroke"]}" stroke-width="1.3"/>',
        f'<polygon points="{M},2 {S-2},{M} {M},{S-2} 2,{M}" fill="none" stroke="{pal["inner_stroke"]}" stroke-width="1.5"/>',
    ]

    for h in range(1, 13):
        s_idx = (asc_sign + h - 1) % 12
        sx, sy = sign_num_pos[h]
        parts.append(f'<text x="{sx:.1f}" y="{sy:.1f}" text-anchor="middle" font-size="9.5" font-weight="700" fill="{pal["sign_num"]}">{s_idx + 1}</text>')

        cx, cy = house_centers[h]
        items = [x for x in buckets[s_idx] if x != "Asc"]
        if h == 1:
            items = ["Asc"] + items
        if items:
            scale = S / 360.0
            per_row = 3 if len(items) >= 5 else 2
            base_fs = 8.8 if len(items) >= 5 else (9.6 if len(items) >= 3 else 11.0)
            font_sz = max(7.5, round(base_fs * max(0.82, scale), 1))
            line_h = font_sz + 2.2
            rows = [" ".join(items[i:i + per_row]) for i in range(0, len(items), per_row)]
            start_y = cy - (len(rows) - 1) * (line_h / 2.0) + 3.0
            for r_i, txt in enumerate(rows):
                fill = pal["asc"] if "Asc" in txt else pal["planet"]
                parts.append(
                    f'<text x="{cx:.1f}" y="{start_y + r_i * line_h:.1f}" text-anchor="middle" '
                    f'font-size="{font_sz:.1f}" font-weight="600" fill="{fill}">{html.escape(txt)}</text>'
                )

    parts.append("</g></svg>")
    return "\n".join(parts)


def render_south_indian_svg(
    title: str,
    asc_sign: int,
    planet_signs: dict,
    retro_map: dict = None,
    size: int = 360,
    theme: str = "celestial",
) -> str:
    """Render a classic South Indian 4x4 Chart as standalone crisp XML-escaped SVG."""
    buckets = _group_by_sign(asc_sign, planet_signs, retro_map)
    pal = _svg_palette(theme)
    S = size
    C = (S - 4) / 4.0
    safe_title = html.escape(str(title))

    grid_pos = {
        11: (0, 0), 0: (1, 0), 1: (2, 0), 2: (3, 0),
        10: (0, 1),                       3: (3, 1),
        9:  (0, 2),                       4: (3, 2),
        8:  (0, 3), 7: (1, 3), 6: (2, 3), 5: (3, 3),
    }

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S + 26}" width="{S}" height="{S + 26}" style="width:100%;max-width:{S}px;height:auto;display:block;margin:0 auto;font-family:system-ui,-apple-system,sans-serif;">',
        f'<text x="{S/2}" y="17" text-anchor="middle" font-size="13" font-weight="700" fill="{pal["title"]}">{safe_title} (South Indian)</text>',
        '<g transform="translate(0,24)">',
        f'<rect x="2" y="2" width="{S-4}" height="{S-4}" fill="{pal["bg"]}" stroke="{pal["outer_stroke"]}" stroke-width="2" rx="8" ry="8"/>',
    ]

    for s_idx, (col, row) in grid_pos.items():
        x = 2 + col * C
        y = 2 + row * C
        bg = pal["lagna_bg"] if s_idx == asc_sign else pal["bg"]
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{C:.1f}" height="{C:.1f}" fill="{bg}" stroke="{pal["inner_stroke"]}" stroke-width="1.2"/>')
        if s_idx == asc_sign:
            parts.append(f'<line x1="{x:.1f}" y1="{y+14:.1f}" x2="{x+14:.1f}" y2="{y:.1f}" stroke="{pal["inner_stroke"]}" stroke-width="1.4"/>')
        parts.append(f'<text x="{x + C - 4:.1f}" y="{y + 12:.1f}" text-anchor="end" font-size="9" font-weight="700" fill="{pal["sign_num"]}">{SIGN_SHORT[s_idx]}</text>')

        items = buckets[s_idx]
        if items:
            scale = S / 360.0
            per_row = 3 if len(items) >= 5 else 2
            base_fs = 8.8 if len(items) >= 5 else (9.6 if len(items) >= 3 else 11.0)
            font_sz = max(7.5, round(base_fs * max(0.82, scale), 1))
            line_h = font_sz + 2.5
            rows = [" ".join(items[i:i + per_row]) for i in range(0, len(items), per_row)]
            body_cy = y + 14.0 + (C - 16.0) / 2.0
            start_y = body_cy - (len(rows) - 1) * (line_h / 2.0) + 3.0
            for r_i, txt in enumerate(rows):
                fill = pal["asc"] if "Asc" in txt else pal["planet"]
                parts.append(
                    f'<text x="{x + C/2:.1f}" y="{start_y + r_i * line_h:.1f}" text-anchor="middle" '
                    f'font-size="{font_sz:.1f}" font-weight="600" fill="{fill}">{html.escape(txt)}</text>'
                )

    parts.append(f'<rect x="{2 + C:.1f}" y="{2 + C:.1f}" width="{2*C:.1f}" height="{2*C:.1f}" fill="{pal["center_bg"]}" stroke="{pal["inner_stroke"]}" stroke-width="1.4"/>')
    parts.append(f'<text x="{S/2}" y="{S/2 - 8}" text-anchor="middle" font-size="13.5" font-weight="700" fill="{pal["title"]}">{safe_title}</text>')
    parts.append(f'<text x="{S/2}" y="{S/2 + 12}" text-anchor="middle" font-size="11" fill="{pal["center_sub"]}">Lagna: {html.escape(SIGNS[asc_sign])}</text>')
    parts.append("</g></svg>")
    return "\n".join(parts)
