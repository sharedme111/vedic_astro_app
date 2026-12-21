"""
Chart Renderers:
  - ASCII South Indian & North Indian charts for CLI / terminal output
  - Clean, crisp SVG South Indian & North Indian Diamond charts for Web UI & HTML reports
"""

from .constants import SIGNS, SIGN_SHORT, PLANET_SHORT


def _group_by_sign(asc_sign: int, planet_signs: dict, retro_map: dict = None) -> dict:
    """Group short planet labels (and 'Asc') by 0-indexed sign."""
    retro_map = retro_map or {}
    buckets = {i: [] for i in range(12)}
    buckets[asc_sign].append("Asc")
    for p, s_idx in planet_signs.items():
        tag = PLANET_SHORT.get(p, p[:2])
        if retro_map.get(p) and p not in ("Rahu", "Ketu"):
            tag += "(R)"
        buckets[s_idx].append(tag)
    return buckets


def render_south_indian_ascii(title: str, asc_sign: int, planet_signs: dict, retro_map: dict = None) -> str:
    """Render a classic South Indian 4x4 grid chart in plain ASCII."""
    buckets = _group_by_sign(asc_sign, planet_signs, retro_map)

    def cell_lines(s_idx):
        hdr = f"{SIGN_SHORT[s_idx]}"
        items = buckets[s_idx]
        line1 = " ".join(items[:3])
        line2 = " ".join(items[3:6])
        line3 = " ".join(items[6:9])
        return [f"{hdr:<12}", f"{line1:<12}", f"{line2:<12}", f"{line3:<12}"]

    # South Indian fixed sign grid:
    # Row 0: Pi(11) Ar(0) Ta(1) Ge(2)
    # Row 1: Aq(10) [   center   ] Cn(3)
    # Row 2: Cp(9)  [   center   ] Le(4)
    # Row 3: Sg(8)  Sc(7) Li(6) Vi(5)
    border = "+" + "+".join(["-" * 14] * 4) + "+"
    mid_border = "+" + "-" * 14 + "+" + " " * 29 + "+" + "-" * 14 + "+"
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
    center_r1 = [
        f"{title:^27}",
        f"{'South Indian Chart':^27}",
        f"{'Lagna: ' + SIGNS[asc_sign]:^27}",
        " " * 27,
    ]
    for r in range(4):
        lines.append(f"| {c10[r]} | {center_r1[r]} | {c3[r]} |")
    lines.append(mid_border)

    c9, c4 = cell_lines(9), cell_lines(4)
    for r in range(4):
        lines.append(f"| {c9[r]} | {' ' * 27} | {c4[r]} |")
    lines.append(border)

    lines.extend(row_str([8, 7, 6, 5]))
    lines.append(border)
    return "\n".join(lines)


def render_north_indian_svg(title: str, asc_sign: int, planet_signs: dict, retro_map: dict = None, size: int = 360) -> str:
    """Render a classic North Indian Diamond Chart as standalone crisp SVG."""
    buckets = _group_by_sign(asc_sign, planet_signs, retro_map)
    S = size
    M = S / 2.0
    Q1 = S / 4.0
    Q3 = 3.0 * S / 4.0

    # House centers (1..12) in North Indian diamond layout (House 1 = top center diamond)
    house_centers = {
        1:  (M, Q1),
        2:  (Q1, S * 0.11),
        3:  (S * 0.11, Q1),
        4:  (Q1, M),
        5:  (S * 0.11, Q3),
        6:  (Q1, S * 0.89),
        7:  (M, Q3),
        8:  (Q3, S * 0.89),
        9:  (S * 0.89, Q3),
        10: (Q3, M),
        11: (S * 0.89, Q1),
        12: (Q3, S * 0.11),
    }

    # Sign number label positions (slightly offset inside each house)
    sign_num_pos = {
        1:  (M, M - 16),
        2:  (Q1, S * 0.21),
        3:  (S * 0.20, Q1 + 4),
        4:  (M - 20, M + 4),
        5:  (S * 0.20, Q3 + 4),
        6:  (Q1, S * 0.79),
        7:  (M, M + 22),
        8:  (Q3, S * 0.79),
        9:  (S * 0.80, Q3 + 4),
        10: (M + 20, M + 4),
        11: (S * 0.80, Q1 + 4),
        12: (Q3, S * 0.21),
    }

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S + 26}" width="{S}" height="{S + 26}" style="font-family:system-ui,-apple-system,sans-serif;">',
        f'<text x="{M}" y="17" text-anchor="middle" font-size="13" font-weight="700" fill="#1e293b">{title} (North Indian)</text>',
        f'<g transform="translate(0,24)">',
        f'<rect x="2" y="2" width="{S-4}" height="{S-4}" fill="#fffdf7" stroke="#92400e" stroke-width="2" rx="4"/>',
        # Diagonals
        f'<line x1="2" y1="2" x2="{S-2}" y2="{S-2}" stroke="#b45309" stroke-width="1.3"/>',
        f'<line x1="{S-2}" y1="2" x2="2" y2="{S-2}" stroke="#b45309" stroke-width="1.3"/>',
        # Inner Diamond
        f'<polygon points="{M},2 {S-2},{M} {M},{S-2} 2,{M}" fill="none" stroke="#b45309" stroke-width="1.5"/>',
    ]

    for h in range(1, 13):
        s_idx = (asc_sign + h - 1) % 12
        sx, sy = sign_num_pos[h]
        parts.append(f'<text x="{sx:.1f}" y="{sy:.1f}" text-anchor="middle" font-size="10" font-weight="600" fill="#b45309">{s_idx + 1}</text>')

        cx, cy = house_centers[h]
        items = [x for x in buckets[s_idx] if x != "Asc"]
        if h == 1:
            items = ["Asc"] + items
        if items:
            # Wrap 2 items per line
            rows = [" ".join(items[i:i+2]) for i in range(0, len(items), 2)]
            start_y = cy - (len(rows) - 1) * 6.5
            for r_i, txt in enumerate(rows):
                fill = "#991b1b" if "Asc" in txt else "#1e293b"
                parts.append(f'<text x="{cx:.1f}" y="{start_y + r_i * 13:.1f}" text-anchor="middle" font-size="11" font-weight="600" fill="{fill}">{txt}</text>')

    parts.append("</g></svg>")
    return "\n".join(parts)


def render_south_indian_svg(title: str, asc_sign: int, planet_signs: dict, retro_map: dict = None, size: int = 360) -> str:
    """Render a classic South Indian 4x4 Chart as standalone crisp SVG."""
    buckets = _group_by_sign(asc_sign, planet_signs, retro_map)
    S = size
    C = (S - 4) / 4.0

    # Sign -> (col, row) in South Indian fixed grid
    grid_pos = {
        11: (0, 0), 0: (1, 0), 1: (2, 0), 2: (3, 0),
        10: (0, 1),                       3: (3, 1),
        9:  (0, 2),                       4: (3, 2),
        8:  (0, 3), 7: (1, 3), 6: (2, 3), 5: (3, 3),
    }

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S + 26}" width="{S}" height="{S + 26}" style="font-family:system-ui,-apple-system,sans-serif;">',
        f'<text x="{S/2}" y="17" text-anchor="middle" font-size="13" font-weight="700" fill="#1e293b">{title} (South Indian)</text>',
        f'<g transform="translate(0,24)">',
        f'<rect x="2" y="2" width="{S-4}" height="{S-4}" fill="#fffdf7" stroke="#92400e" stroke-width="2" rx="4"/>',
    ]

    for s_idx, (col, row) in grid_pos.items():
        x = 2 + col * C
        y = 2 + row * C
        bg = "#fef3c7" if s_idx == asc_sign else "#fffdf7"
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{C:.1f}" height="{C:.1f}" fill="{bg}" stroke="#b45309" stroke-width="1.2"/>')
        if s_idx == asc_sign:
            # Diagonal Lagna marker in top-left corner
            parts.append(f'<line x1="{x:.1f}" y1="{y+16:.1f}" x2="{x+16:.1f}" y2="{y:.1f}" stroke="#b45309" stroke-width="1.2"/>')
        parts.append(f'<text x="{x + C - 5:.1f}" y="{y + 13:.1f}" text-anchor="end" font-size="9.5" font-weight="600" fill="#b45309">{SIGN_SHORT[s_idx]}</text>')

        items = buckets[s_idx]
        rows = [" ".join(items[i:i+2]) for i in range(0, len(items), 2)]
        for r_i, txt in enumerate(rows):
            fill = "#991b1b" if "Asc" in txt else "#1e293b"
            parts.append(f'<text x="{x + C/2:.1f}" y="{y + 30 + r_i * 14:.1f}" text-anchor="middle" font-size="11" font-weight="600" fill="{fill}">{txt}</text>')

    # Center info box
    parts.append(f'<rect x="{2 + C:.1f}" y="{2 + C:.1f}" width="{2*C:.1f}" height="{2*C:.1f}" fill="#fffbeb" stroke="#b45309" stroke-width="1.4"/>')
    parts.append(f'<text x="{S/2}" y="{S/2 - 8}" text-anchor="middle" font-size="14" font-weight="700" fill="#78350f">{title}</text>')
    parts.append(f'<text x="{S/2}" y="{S/2 + 12}" text-anchor="middle" font-size="11" fill="#92400e">Lagna: {SIGNS[asc_sign]}</text>')
    parts.append("</g></svg>")
    return "\n".join(parts)
