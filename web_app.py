"""
Zero-Dependency Pure-Python Web Application for Vedic Astrology (Jyotish).
Features the Celestial Indigo & Gold theme (plus Midnight Dark & Classic Parchment),
built-in plain-English Guidance Mode, interactive tooltips, and a searchable Jyotish Glossary.

Run with:
    python web_app.py
Then open http://127.0.0.1:8080 in your browser (or run with --open to launch automatically).
"""

import datetime
import html
import json
import os
import re
import signal
import secrets
import socket
import subprocess
import tempfile
import sys
import threading
import time
import urllib.parse
import urllib.request
import webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

from vedic_astro import (
    VedicHoroscope, WORLD_CITIES, DEFAULT_CHART, __version__,
    find_city, search_cities, SIGNS, PLANETS_9, PLANETS_7,
    get_swisseph_status, SWISSEPH_WASM_SPEC,
    GLOSSARY, TAB_GUIDES, HOUSE_QUICK_GUIDE, TOOLTIPS, build_personalized_walkthrough,
)
from vedic_astro.ephemeris import parse_birth_datetime
from vedic_astro.vargas import SHODASHAVARGA_KEYS
from vedic_astro.web_assets import build_css, build_js
from vedic_astro.web_classical import build_classical_library_tab_html
from vedic_astro.web_predictions import render_tab_predictions
from vedic_astro.web_analytics import build_research_analytics_tab_html, render_power_quadrant_svg
from vedic_astro.web_sections import (
    build_strengths_extras_html, build_advanced_dasas_html,
    build_transits_tab_html, build_varshaphal_tab_html,
    build_compatibility_tab_html, build_remedies_tab_html, build_candid_tab_html,
)

VALID_THEMES = ("celestial", "midnight", "classic")
VALID_STYLES = ("north", "south")
VALID_AYANAMSAS = ("lahiri", "raman", "kp", "fagan_bradley")
VALID_GENDERS = ("M", "F", "O")
DEFAULT_THEME = "celestial"
DEFAULT_PORT = 8080


def _shutdown_token_path(port: int) -> str:
    return os.path.join(tempfile.gettempdir(), f"vedic_astro_shutdown_{int(port)}.token")


def _write_shutdown_token(port: int, token: str):
    path = _shutdown_token_path(port)
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(token)
    except OSError:
        pass


def _read_shutdown_token(port: int) -> str:
    path = _shutdown_token_path(port)
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def _remove_shutdown_token(port: int):
    try:
        os.remove(_shutdown_token_path(port))
    except OSError:
        pass


class ReusableHTTPServer(ThreadingHTTPServer):
    """
    Multi-threaded HTTP server that prevents silent port-8080 double-binding on Windows
    and generates a per-instance random CSRF token for local POST /api/shutdown.
    """
    daemon_threads = True
    allow_reuse_address = (os.name != "nt")

    def server_bind(self):
        if os.name == "nt" and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            try:
                self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            except OSError:
                pass
        super().server_bind()
        self.shutdown_token = secrets.token_hex(24)
        self._bound_port = self.server_address[1]
        _write_shutdown_token(self._bound_port, self.shutdown_token)

    def server_close(self):
        if getattr(self, "_bound_port", None):
            _remove_shutdown_token(self._bound_port)
        super().server_close()


def _port_is_listening(host: str, port: int, timeout: float = 0.4) -> bool:
    """Return True if any process is actively accepting TCP connections on host:port."""
    probe_host = "127.0.0.1" if host in ("0.0.0.0", "", "::") else host
    try:
        with socket.create_connection((probe_host, port), timeout=timeout):
            return True
    except OSError:
        return False


def _probe_existing_server(host: str, port: int) -> dict:
    """Inspect whatever HTTP server is currently listening on host:port."""
    probe_host = "127.0.0.1" if host in ("0.0.0.0", "", "::") else host
    base = f"http://{probe_host}:{port}"
    info = {"is_vedic_astro": False, "has_shutdown": False, "version": "unknown"}
    try:
        with urllib.request.urlopen(f"{base}/api/health", timeout=0.8) as resp:
            if resp.status == 200 and "json" in (resp.headers.get("Content-Type", "").lower()):
                data = json.loads(resp.read().decode("utf-8", errors="ignore"))
                if data.get("app") == "vedic_astro":
                    info["is_vedic_astro"] = True
                    info["has_shutdown"] = bool(data.get("supports_shutdown", True))
                    info["version"] = str(data.get("version", "unknown"))
                    info["pid"] = data.get("pid")
                    return info
    except Exception:
        pass
    try:
        with urllib.request.urlopen(f"{base}/", timeout=1.0) as resp:
            body = resp.read(4096).decode("utf-8", errors="ignore")
            if "Vedic Astrology" in body or "Jyotish" in body:
                info["is_vedic_astro"] = True
                m = re.search(r"v(\d+\.\d+\.\d+)", body)
                if m:
                    info["version"] = m.group(1)
    except Exception:
        pass
    return info


def _find_listening_pids(port: int) -> list:
    """Best-effort lookup of local PIDs listening on TCP `port` (Windows / macOS / Linux)."""
    pids = set()
    my_pid = os.getpid()
    try:
        if os.name == "nt":
            out = subprocess.run(
                ["netstat", "-ano", "-p", "TCP"],
                capture_output=True, text=True, timeout=3,
            ).stdout
            for ln in out.splitlines():
                if f":{port} " in ln and "LISTENING" in ln.upper():
                    parts = ln.split()
                    if parts and parts[-1].isdigit():
                        pid = int(parts[-1])
                        if pid != my_pid and pid > 0:
                            pids.add(pid)
        else:
            res = subprocess.run(
                ["lsof", "-t", f"-iTCP:{port}", "-sTCP:LISTEN"],
                capture_output=True, text=True, timeout=3,
            )
            if res.returncode == 0:
                for tok in res.stdout.split():
                    if tok.isdigit() and int(tok) != my_pid:
                        pids.add(int(tok))
    except Exception:
        pass
    return sorted(pids)


def _is_python_pid(pid: int) -> bool:
    """Verify a PID belongs to a Python process before terminating it."""
    try:
        if os.name == "nt":
            out = subprocess.run(
                ["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"],
                capture_output=True, text=True, timeout=3,
            ).stdout.lower()
            return "python" in out or "py.exe" in out
        else:
            out = subprocess.run(
                ["ps", "-p", str(pid), "-o", "comm="],
                capture_output=True, text=True, timeout=3,
            ).stdout.lower()
            return "python" in out
    except Exception:
        return False


def _stop_old_vedic_server(host: str, port: int) -> bool:
    """Gracefully stop an older Vedic Astrology server occupying host:port."""
    probe_host = "127.0.0.1" if host in ("0.0.0.0", "", "::") else host
    info = _probe_existing_server(probe_host, port)
    if not info["is_vedic_astro"]:
        return False

    print(f"[Startup] Detected older Vedic Astrology server (v{info['version']}) on {probe_host}:{port}. Stopping it...")

    # 1. Try clean /api/shutdown first (v1.6.0+ servers)
    if info["has_shutdown"]:
        try:
            tok = _read_shutdown_token(port)
            hdrs = {"X-Shutdown-Token": tok} if tok else {}
            req = urllib.request.Request(f"http://{probe_host}:{port}/api/shutdown", method="POST", data=b"", headers=hdrs)
            with urllib.request.urlopen(req, timeout=1.0):
                pass
        except Exception:
            pass
        for _ in range(15):
            if not _port_is_listening(probe_host, port, timeout=0.15):
                return True
            time.sleep(0.15)

    # 2. Fallback: terminate verified Python PID listening on that port (older v1.0-v1.5 servers)
    pids = _find_listening_pids(port)
    if info.get("pid") and info["pid"] != os.getpid():
        pids = sorted(set(pids + [int(info["pid"])]))
    for pid in pids:
        if not _is_python_pid(pid):
            continue
        try:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, timeout=3)
            else:
                os.kill(pid, signal.SIGTERM)
        except Exception:
            pass

    for _ in range(20):
        if not _port_is_listening(probe_host, port, timeout=0.15):
            return True
        time.sleep(0.15)
    return not _port_is_listening(probe_host, port, timeout=0.2)


def _esc(val) -> str:
    return html.escape(str(val), quote=True)


def _tip(label: str, key: str) -> str:
    """Render a column header or label with an accessible pure-CSS hover tooltip."""
    txt = TOOLTIPS.get(key, "")
    if not txt:
        return _esc(label)
    return (
        f'<span class="tip-wrap" tabindex="0" data-tip="{_esc(txt)}">'
        f'{_esc(label)} <span class="tip-q">?</span></span>'
    )


def _guide_banner(tab_key: str) -> str:
    """Render a toggleable plain-English 'What am I looking at?' banner for any tab."""
    g = TAB_GUIDES.get(tab_key)
    if not g:
        return ""
    lis = "".join(f"<li>{_esc(b)}</li>" for b in g["bullets"])
    return (
        '<div class="guide-box">'
        '<div class="guide-head">'
        '<span class="guide-icon">&#9733;</span>'
        f'<div><div class="guide-title">{_esc(g["title"])}</div>'
        f'<div class="guide-sub">{_esc(g["summary"])}</div></div>'
        '</div>'
        f'<ul class="guide-list">{lis}</ul>'
        '</div>'
    )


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


from vedic_astro.web_assets import _theme_css_vars  # re-exported for backward compatibility


def render_html_report(
    chart: VedicHoroscope,
    chart_style: str = "north",
    embed_form: bool = False,
    theme: str = DEFAULT_THEME,
    transit_dt: datetime.datetime = None,
    vp_year: int = None,
    match_res: dict = None,
    partner_defaults: dict = None,
) -> str:
    """Render a complete, guided, theme-aware, self-contained HTML page (Web UI & HTML export)."""
    active_theme = theme if theme in VALID_THEMES else DEFAULT_THEME
    d = chart.to_dict()
    meta = d["meta"]
    panch = d["panchanga"]
    asc = d["ascendant"]
    walkthrough = build_personalized_walkthrough(d)

    # Primary SVGs (D-1, D-9, D-10) styled to match active theme
    svg_d1 = chart.get_svg_chart("D-1", chart_style, size=340, theme=active_theme)
    svg_d9 = chart.get_svg_chart("D-9", chart_style, size=340, theme=active_theme)
    svg_d10 = chart.get_svg_chart("D-10", chart_style, size=340, theme=active_theme)

    # 4-Step Personalized Walkthrough cards
    step_cards = "".join(
        f'<div class="step-card">'
        f'<div class="step-top"><span class="step-num">Step {st["step"]}</span>'
        f'<span class="badge indigo">{_esc(st["badge"])}</span></div>'
        f'<div class="step-title">{_esc(st["title"])}</div>'
        f'<p class="step-text">{_esc(st["text"])}</p>'
        f'</div>'
        for st in walkthrough["steps"]
    )
    walkthrough_html = (
        '<details class="card walkthrough-card" open>'
        f'<summary class="walkthrough-sum"><span>&#10024; <b>{_esc(walkthrough["headline"])}</b> '
        f'<span class="muted" style="font-weight:400;font-size:12.5px">&mdash; {_esc(walkthrough["subtitle"])}</span></span></summary>'
        f'<div class="steps-grid">{step_cards}</div>'
        '</details>'
    )

    # Precompute Gandanta & Mrityu Bhaga flags so Planetary Positions table surfaces every critical indicator
    from vedic_astro.candid_analysis import compute_mrityu_bhaga_and_gandanta, build_candid_astrologer_report
    mb_gand_map = compute_mrityu_bhaga_and_gandanta(asc, d["planets"])
    gand_by_body = {g["body"]: g for g in mb_gand_map["gandanta"]}
    mb_by_body = {m["body"]: m for m in mb_gand_map["mrityu_bhaga"]}
    chalit_map = d["bhava_chalit"]["planet_houses"]

    planet_rows = []
    for pl in PLANETS_9:
        pd = d["planets"][pl]
        av = d["avasthas"][pl]
        vim = d["vimsopaka"][pl]
        d60_i = pd["shashtiamsa"]
        d60_cls = "ok" if d60_i["nature"] == "Benefic" else "danger"
        d60_tag = "B" if d60_i["nature"] == "Benefic" else "M"
        d60_cell = (
            f'{_esc(d60_i["deity"])} '
            f'<span class="badge {d60_cls} tip-wrap" data-tip="D-60 #{d60_i["part"]}: {_esc(d60_i["deity"])} ({_esc(d60_i["nature"])} Shashtiamsa — BPHS Ch. 6)">{d60_tag}</span>'
        )

        # Dignity badge with node-friendship nuance tooltip for Rahu/Ketu
        dig_html = _dignity_badge(pd["dignity"])
        if pl in ("Rahu", "Ketu"):
            node_tip = (
                "Compound (Panchadha) dignity. Note: BPHS Ch. 3 v.55 defines natural friendships strictly for Sun-Saturn; "
                "node friendships vary by school (e.g. Kujavat Ketu treats Saturn as enemy -> Neutral in Capricorn)."
            )
            dig_html = f'<span class="tip-wrap" tabindex="0" data-tip="{_esc(node_tip)}">{dig_html}</span>'

        flags = []
        ms = pd.get("motion_state") or {}
        if pd["retrograde"]:
            if pl in ("Rahu", "Ketu"):
                node_ret_tip = (
                    f"{ms.get('label', 'Vakra (Retrograde Node)')} | Speed: {pd.get('speed', 0.0):+.4f}°/day. "
                    "Mean Lunar Nodes are always retrograde; True Nodes are retrograde ~80% of the time (marked [R] in AstroSage / Astro Guide). Nodes do not have Shadbala Chesta Bala."
                )
                flags.append(f'<span class="badge warn tip-wrap" data-tip="{_esc(node_ret_tip)}">Retro (Node)</span>')
            else:
                ret_tip = f"{ms.get('label', 'Vakra (Retrograde)')} | Speed: {pd.get('speed', 0.0):+.4f}°/day. {TOOLTIPS['retrograde']}"
                flags.append(f'<span class="badge warn tip-wrap" data-tip="{_esc(ret_tip)}">Retro</span>')
        elif ms.get("is_stationary") and pl not in ("Sun", "Moon", "Rahu", "Ketu"):
            st_tip = f"{ms.get('label', 'Stationary')} | Speed: {pd.get('speed', 0.0):+.4f}°/day."
            flags.append(f'<span class="badge warn tip-wrap" data-tip="{_esc(st_tip)}">Stationary</span>')
        elif pl in ("Rahu", "Ketu"):
            flags.append('<span class="badge info tip-wrap" data-tip="True Lunar Node is moving directly (forward) at this exact birth moment.">Direct Node</span>')
        if pd["combustion"]["combust"]:
            flags.append(f'<span class="badge danger tip-wrap" data-tip="{_esc(TOOLTIPS["combust"])}">Combust</span>')
        if vim["vargottama"]:
            flags.append(f'<span class="badge indigo tip-wrap" data-tip="{_esc(TOOLTIPS["vargottama"])}">Vargottama</span>')
        if pl in gand_by_body:
            g_info = gand_by_body[pl]
            flags.append(f'<span class="badge danger tip-wrap" data-tip="{_esc(g_info["note"])}">Gandanta</span>')
        if pl in mb_by_body:
            m_info = mb_by_body[pl]
            flags.append(f'<span class="badge danger tip-wrap" data-tip="{_esc(m_info["note"])}">Mrityu Bhaga</span>')
        ch_inf = chalit_map.get(pl, {})
        if ch_inf.get("shifted"):
            ch_tip = f"In Bhava Chalit ({d['bhava_chalit']['system']}), {pl} shifts from House {ch_inf['rasi_house']} to House {ch_inf['chalit_house']}."
            flags.append(f'<span class="badge info tip-wrap" data-tip="{_esc(ch_tip)}">Ch&rarr;H{ch_inf["chalit_house"]}</span>')

        flags_html = " ".join(flags) if flags else '<span class="muted">—</span>'
        planet_rows.append(
            f"<tr>"
            f"<td><b>{pl}</b></td>"
            f"<td class='mono'>{_esc(pd['formatted'])}</td>"
            f"<td><span class='house-pill'>H{pd['house']}</span></td>"
            f"<td>{_esc(pd['nakshatra'])} <span class='muted'>P{pd['pada']}</span></td>"
            f"<td>{dig_html}</td>"
            f"<td>{_esc(av['baladi'])}</td>"
            f"<td>{_esc(av['deeptadi'])}</td>"
            f"<td>{d60_cell}</td>"
            f"<td>{flags_html}</td>"
            f"</tr>"
        )

    # All 16 Vargas grid
    varga_cards = []
    for vk in SHODASHAVARGA_KEYS:
        vc = d["vargas"][vk]
        v_svg = chart.get_svg_chart(vk, chart_style, size=270, theme=active_theme)
        varga_cards.append(
            f'<div class="varga-card" data-varga="{_esc(vk.lower())} {_esc(vc["name"].lower())} {_esc(vc["purpose"].lower())}">'
            f'{v_svg}'
            f'<div class="varga-cap"><b>{_esc(vk)} {_esc(vc["name"])}</b> &bull; Lagna: {_esc(vc["asc_sign_name"])}</div>'
            f'<div class="muted" style="font-size:11.5px;margin-top:2px">{_esc(vc["purpose"])}</div>'
            f'</div>'
        )

    # Shadbala rows
    shadbala_rows = []
    for pl in PLANETS_7:
        sb = d["shadbala"][pl]
        vim = d["vimsopaka"][pl]
        pct = max(8, min(100, int(round(sb["strength_ratio"] * 68))))
        bar_cls = "bar-ok" if sb["is_strong"] else "bar-warn"
        status = '<span class="badge ok">Strong</span>' if sb["is_strong"] else '<span class="badge warn">Below Min</span>'
        kb = sb.get("kala_breakdown", {})
        kala_tip = (
            f"Nathonnatha {kb.get('nathonnatha', 0)}, Paksha {kb.get('paksha', 0)}, "
            f"Tribhaga {kb.get('tribhaga', 0)}, Abda/Masa/Vara/Hora {kb.get('abda_masa_vara_hora', 0)}, "
            f"Ayana {kb.get('ayana', 0)}"
        )
        shadbala_rows.append(
            f"<tr><td><b>{pl}</b></td><td>{sb['sthana_bala']}</td><td>{sb['dig_bala']}</td>"
            f"<td><span class='tip-wrap' data-tip='{_esc(kala_tip)}'>{sb['kala_bala']}</span></td>"
            f"<td>{sb['chesta_bala']}</td><td>{sb['naisargika_bala']}</td>"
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
    if "lagna_bav" in d["ashtakavarga"]:
        lag_cells = "".join(f"<td>{v}</td>" for v in d["ashtakavarga"]["lagna_bav"])
        av_rows.append(
            f'<tr><td><b>Lagna BAV</b></td>{lag_cells}<td><b>{d["ashtakavarga"]["lagna_bav_total"]}</b></td><td>—</td></tr>'
        )
    sav_house_chips = "".join(
        f'<div class="sav-chip {_sav_cell_class(pts)} tip-wrap" data-tip="House {h}: {_esc(HOUSE_QUICK_GUIDE[h-1]["title"])} — {pts} Bindus">'
        f'<div class="k">H{h}</div><div class="v">{pts}</div>'
        f'<div class="lbl">{_esc(HOUSE_QUICK_GUIDE[h-1]["title"].split()[0])}</div></div>'
        for h, pts in d["ashtakavarga"]["sav_by_house"].items()
    )

    # Yogas list
    yoga_cards = []
    for y in d["yogas"]:
        nat_key = y["nature"] if y["nature"] in ("Benefic", "Challenging") else "Mixed"
        cls = "ok" if nat_key == "Benefic" else ("danger" if nat_key == "Challenging" else "info")
        search_txt = f"{y['name']} {y['category']} {' '.join(y['planets'])} {y['description']}".lower()
        yoga_cards.append(
            f'<div class="item-card yoga-card" data-nature="{nat_key}" data-text="{_esc(search_txt)}">'
            f'<div class="item-head"><b>{_esc(y["name"])}</b> '
            f'<span class="badge {cls}">{_esc(y["category"])}</span></div>'
            f'<div class="muted" style="font-size:12px;margin-top:2px">Planets: {_esc(", ".join(y["planets"]))}</div>'
            f'<p style="margin:6px 0 0;font-size:13.5px">{_esc(y["description"])}</p></div>'
        )
    kd = d["kuja_dosha"]
    kd_nat = "Benefic" if "No " in kd["verdict"] else ("Mixed" if "Cancelled" in kd["verdict"] else "Challenging")
    kd_cls = "ok" if kd_nat == "Benefic" else ("warn" if kd_nat == "Mixed" else "danger")
    kd_canc = f"<div class='muted' style='font-size:12px;margin-top:4px'>Cancellations: {_esc('; '.join(kd['cancellations']))}</div>" if kd["cancellations"] else ""
    yoga_cards.append(
        f'<div class="item-card yoga-card" data-nature="{kd_nat}" data-text="kuja dosha manglik mars {_esc(kd["verdict"].lower())}">'
        f'<div class="item-head"><b>Kuja Dosha (Manglik Check)</b> '
        f'<span class="badge {kd_cls}">{_esc(kd["verdict"])}</span></div>'
        f'<p style="margin:6px 0 0;font-size:13.5px">Mars is in House {kd["mars_house_from_lagna"]} from Lagna, '
        f'House {kd["mars_house_from_moon"]} from Moon, House {kd["mars_house_from_venus"]} from Venus.</p>{kd_canc}</div>'
    )

    top_yogas_pills = "".join(
        f'<span class="badge ok" style="margin:2px 4px 2px 0">{_esc(y["name"])}</span>'
        for y in d["yogas"] if y["nature"] == "Benefic"
    ) or '<span class="muted">See Yogas tab</span>'

    # Vimshottari Dasa accordion
    vim_blocks = []
    run_md = d["running_dasa"].get("mahadasa")
    run_ad = d["running_dasa"].get("antardasa")
    for md in d["vimshottari"]["mahadasas"]:
        is_curr = (md["lord"] == run_md and md["start"] <= d["running_dasa"]["date"] <= md["end"])
        open_attr = " open" if is_curr else ""
        curr_tag = ' <span class="badge ok">Running Now</span>' if is_curr else ""
        rem_tag = ' <span class="badge neutral">Remainder</span>' if md.get("is_remainder") else ""
        ad_rows = []
        for ad in md["antardasas"]:
            ad_cls = ' class="highlight-row"' if (is_curr and ad["lord"] == run_ad) else ""
            pads = ad.get("pratyantardasas") or []
            pad_html = ""
            if pads:
                pad_items = " &bull; ".join(f"<b>{p['lord']}</b> ({p['start']}..{p['end']})" for p in pads)
                pad_html = f'<details class="sub-details"><summary class="muted">Pratyantar Dashas ({len(pads)})</summary><div style="margin-top:4px;line-height:1.55">{pad_items}</div></details>'
            ad_rows.append(
                f"<tr{ad_cls}><td>{md['lord']} &rarr; <b>{ad['lord']}</b>{pad_html}</td><td class='mono'>{ad['start']}</td>"
                f"<td class='mono'>{ad['end']}</td><td class='mono'>{ad['years']:.2f} yrs</td></tr>"
            )
        vim_blocks.append(
            f'<details class="vim-md{" vim-current" if is_curr else ""}"{open_attr}><summary><b>{md["lord"]} Mahadasa</b> '
            f'<span class="mono muted">({md["start"]} to {md["end"]}, {md.get("effective_years", md["full_years"]):.2f}y)</span>'
            f'{curr_tag}{rem_tag}</summary>'
            f'<table><thead><tr><th>Sub-Period (Antardasa)</th><th>Start</th><th>End</th><th>Duration</th></tr></thead>'
            f'<tbody>{"".join(ad_rows)}</tbody></table></details>'
        )

    yog_row_list = []
    for p in d["yogini_dasa"]["periods"][:16]:
        y_ads = p.get("antardasas") or []
        ad_html = ""
        if y_ads:
            ad_items = " &bull; ".join(f"<b>{a['yogini']}</b> ({a['start']}..{a['end']})" for a in y_ads)
            ad_html = f'<details class="sub-details"><summary class="muted">Antardasas ({len(y_ads)})</summary><div style="margin-top:3px;line-height:1.5">{ad_items}</div></details>'
        yog_row_list.append(
            f"<tr><td><b>{p['yogini']}</b>{ad_html}</td><td>{p['lord']}</td><td class='mono'>{p['years']}y</td>"
            f"<td class='mono'>{p['start']}</td><td class='mono'>{p['end']}</td></tr>"
        )
    yogini_rows = "".join(yog_row_list)
    chara_row_list = []
    for p in d["chara_dasa"]["periods"] + d["chara_dasa"].get("second_cycle", []):
        c2_tag = ' <span class="muted">(C2)</span>' if p.get("cycle") == 2 else ""
        c_ads = p.get("antardasas") or []
        ad_html = ""
        if c_ads:
            ad_items = " &bull; ".join(f"<b>{a['sign'][:3]}</b> ({a['start']}..{a['end']})" for a in c_ads)
            ad_html = f'<details class="sub-details"><summary class="muted">Antardasas (12)</summary><div style="margin-top:3px;line-height:1.5">{ad_items}</div></details>'
        chara_row_list.append(
            f"<tr><td><b>{p['sign']}</b>{c2_tag}{ad_html}</td><td>{p['lord']}</td><td class='mono'>{p['years']}y</td>"
            f"<td class='mono'>{p['start']}</td><td class='mono'>{p['end']}</td></tr>"
        )
    chara_rows = "".join(chara_row_list)

    run_amd = d["running_ashtottari"].get("mahadasa")
    asht_row_list = []
    for m in d["ashtottari"]["mahadasas"]:
        is_run_a = (m["lord"] == run_amd and m["start"] <= d["running_ashtottari"]["date"] <= m["end"])
        row_cls = ' class="highlight-row"' if is_run_a else ""
        asht_row_list.append(
            f"<tr{row_cls}><td><b>{m['lord']}</b></td>"
            f"<td class='mono'>{m.get('effective_years', m['full_years']):.2f}y</td>"
            f"<td class='mono'>{m['start']}</td><td class='mono'>{m['end']}</td></tr>"
        )
    asht_rows = "".join(asht_row_list)
    asht_app = d["ashtottari"]["applicability"]
    asht_badge = '<span class="badge ok">Applicable</span>' if asht_app["applicable"] else '<span class="badge neutral">Conditional</span>'
    asht_note = "; ".join(asht_app["reasons"]) if asht_app.get("reasons") else "Shown for reference (BPHS Ch. 46 conditions not met)"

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

    # Dedicated Learn & Glossary tab content
    house_cheat_cards = "".join(
        f'<div class="cheat-card"><div class="cheat-h">H{hq["house"]} &bull; {_esc(hq["title"])}</div>'
        f'<div class="muted" style="font-size:12px;margin-top:2px">{_esc(hq["short"])}</div></div>'
        for hq in HOUSE_QUICK_GUIDE
    )
    glossary_cats = ["All", "Basics", "Charts", "Strengths", "Dasas", "Yogas", "Special Points"]
    gloss_cat_btns = "".join(
        f'<button type="button" class="city-pill gloss-cat{" active" if c == "All" else ""}" onclick="setGlossCat(this,\'{_esc(c)}\')">{_esc(c)}</button>'
        for c in glossary_cats
    )
    glossary_cards = "".join(
        f'<div class="item-card gloss-item" data-cat="{_esc(g["category"])}" data-text="{_esc((g["term"] + " " + g["meaning"] + " " + g["category"]).lower())}">'
        f'<div class="item-head"><b>{_esc(g["term"])}</b>'
        f'<div><span class="badge indigo">{_esc(g["category"])}</span> '
        f'<span class="muted" style="font-size:11px">{_esc(g["source"])}</span></div></div>'
        f'<p style="margin:5px 0 0;font-size:13.5px">{_esc(g["meaning"])}</p></div>'
        for g in GLOSSARY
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
            "avSchool": chart.ashtakavarga_school,
            "charaMode": chart.chara_mode,
            "drigSchool": chart.drig_school,
            "bhavaSys": chart.bhava_system,
            "ephemeris": chart.ephemeris_backend,
            "dasaYear": chart.dasa_year_type,
            "kalavelaSchool": chart.kalavela_school,
            "ashtottariMode": chart.ashtottari_mode,
            "rahuLatta": str(chart.rahu_latta_offset),
            "style": chart_style,
            "theme": active_theme,
        }
        if transit_dt is not None:
            base_params["trDate"] = transit_dt.strftime("%Y-%m-%d")
        if vp_year is not None:
            base_params["vpYear"] = str(vp_year)
        if partner_defaults and match_res is not None:
            base_params.update({
                "pName": partner_defaults["name"], "pDate": partner_defaults["date"],
                "pTime": partner_defaults["time"], "pLat": str(partner_defaults["lat"]),
                "pLon": str(partner_defaults["lon"]), "pTz": str(partner_defaults["tz"]),
            })
        qs = urllib.parse.urlencode(base_params)
        alt_style = "south" if chart_style == "north" else "north"
        alt_qs = urllib.parse.urlencode({**base_params, "style": alt_style})
        def_qs = urllib.parse.urlencode({"theme": active_theme, "style": chart_style})

        t_cel = urllib.parse.urlencode({**base_params, "theme": "celestial"})
        t_mid = urllib.parse.urlencode({**base_params, "theme": "midnight"})
        t_cls = urllib.parse.urlencode({**base_params, "theme": "classic"})

        header_actions = (
            '<div class="hdr-actions">'
            '<button type="button" id="formToggleBtn" class="hdr-btn" onclick="toggleBirthForm()" title="Toggle birth input form">Hide Inputs</button>'
            '<button type="button" id="guideToggleBtn" class="hdr-btn guide-on" onclick="toggleGuideMode()">Guide: ON</button>'
            '<div class="theme-switch" role="group" aria-label="Theme switcher">'
            f'<a class="ts-opt{" active" if active_theme == "celestial" else ""}" href="/?{t_cel}" title="Celestial Indigo &amp; Gold">Celestial</a>'
            f'<a class="ts-opt{" active" if active_theme == "midnight" else ""}" href="/?{t_mid}" title="Midnight Dark Cosmos">Midnight</a>'
            f'<a class="ts-opt{" active" if active_theme == "classic" else ""}" href="/?{t_cls}" title="Classic Parchment">Classic</a>'
            '</div>'
            f'<a class="hdr-btn primary" href="/?{def_qs}">Dishant (Default)</a>'
            f'<a class="hdr-btn" href="/?{alt_qs}">{alt_style.title()} Chart</a>'
            f'<a class="hdr-btn" href="/export/html?{qs}">Download HTML</a>'
            f'<a class="hdr-btn" href="/api/chart?{qs}" target="_blank">JSON</a>'
            '<button type="button" class="hdr-btn" onclick="window.print()">Print</button>'
            '</div>'
        )

        matched_cur = find_city(chart.place)
        matched_cur_name = matched_cur["name"] if matched_cur else ""
        city_select_opts = [f'<option value="">-- Browse All {len(WORLD_CITIES)} World Cities --</option>']
        for idx, c in enumerate(WORLD_CITIES):
            sel = " selected" if c["name"] == matched_cur_name else ""
            al_txt = f" ({', '.join(c['aliases'])})" if c.get("aliases") else ""
            city_select_opts.append(f'<option value="{idx}"{sel}>{_esc(c["name"])}{_esc(al_txt)}</option>')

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
            f'<input type="hidden" name="theme" value="{_esc(active_theme)}">'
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
            f'<summary>Coordinates, Timezone &amp; Calculation Settings <span id="coordSummary" class="mono muted">({chart.latitude:.5f}, {chart.longitude:.5f} &bull; {_esc(chart.tz_name or "Custom")} &bull; {chart.ayanamsa_mode.title()})</span></summary>'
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
            f'<div><label>Ashtakavarga School</label><select name="avSchool">'
            f'<option value="parasara"{" selected" if chart.ashtakavarga_school=="parasara" else ""}>Parasara / PVR (Default)</option>'
            f'<option value="phaladeepika"{" selected" if chart.ashtakavarga_school!="parasara" else ""}>Phaladeepika / AstroSage</option></select></div>'
            f'<div><label>Chara Dasa Mode</label><select name="charaMode">'
            f'<option value="parasara"{" selected" if chart.chara_mode=="parasara" else ""}>BPHS (+1/-1 Exalt)</option>'
            f'<option value="knrao"{" selected" if chart.chara_mode=="knrao" else ""}>K.N. Rao / AstroSage</option></select></div>'
            f'<div><label>Shadbala Drig Mode</label><select name="drigSchool">'
            f'<option value="bphs"{" selected" if chart.drig_school=="bphs" else ""}>BPHS (Extra Ju/Me)</option>'
            f'<option value="standard"{" selected" if chart.drig_school!="bphs" else ""}>Standard (&plusmn;1/4 AstroSage)</option></select></div>'
            f'<div><label>Bhava Chalit System</label><select name="bhavaSys">'
            f'<option value="sripati"{" selected" if chart.bhava_system!="equal" else ""}>Sripati (Porphyry)</option>'
            f'<option value="equal"{" selected" if chart.bhava_system=="equal" else ""}>Equal Mid-Cusp</option></select></div>'
            f'<div><label>Ephemeris Engine</label><select name="ephemeris">'
            f'<option value="auto"{" selected" if chart.ephemeris_backend=="auto" else ""}>Auto (swisseph-wasm &rarr; Built-in)</option>'
            f'<option value="swisseph_wasm"{" selected" if chart.ephemeris_backend=="swisseph_wasm" else ""}>swisseph-wasm (Strict)</option>'
            f'<option value="builtin"{" selected" if chart.ephemeris_backend=="builtin" else ""}>Built-in Pure Python</option></select></div>'
            f'<div><label>Dasa Year Length</label><select name="dasaYear">'
            f'<option value="gregorian"{" selected" if chart.dasa_year_type=="gregorian" else ""}>Gregorian (365.2425d)</option>'
            f'<option value="sidereal"{" selected" if chart.dasa_year_type=="sidereal" else ""}>Sidereal Solar (365.2564d)</option>'
            f'<option value="savana"{" selected" if chart.dasa_year_type=="savana" else ""}>Savana (360d)</option></select></div>'
            f'<div><label>Gulika / Mandi</label><select name="kalavelaSchool">'
            f'<option value="standard"{" selected" if chart.kalavela_school=="standard" else ""}>Standard (Gul Start / Man Mid)</option>'
            f'<option value="bphs_equated"{" selected" if chart.kalavela_school=="bphs_equated" else ""}>BPHS Equated (Both Start)</option>'
            f'<option value="pvr"{" selected" if chart.kalavela_school=="pvr" else ""}>PVR (Man Start / Gul Mid)</option></select></div>'
            f'<div><label>Ashtottari Mode</label><select name="ashtottariMode">'
            f'<option value="27_star"{" selected" if chart.ashtottari_mode=="27_star" else ""}>27 Stars (PVR / Modern)</option>'
            f'<option value="28_abhijit"{" selected" if chart.ashtottari_mode=="28_abhijit" else ""}>28 Stars (+Abhijit, BPHS)</option></select></div>'
            f'<div><label>Rahu Latta</label><select name="rahuLatta">'
            f'<option value="8"{" selected" if chart.rahu_latta_offset==8 else ""}>8th Back (Phaladeepika)</option>'
            f'<option value="9"{" selected" if chart.rahu_latta_offset==9 else ""}>9th Back (PVR)</option></select></div>'
            '</div></details>'
            '</form>'
        )

    lon_tp = d["longevity"]["three_pairs"]
    lon_sy = d["longevity"].get("synthesized", {})
    func = d["interpretations"]["functional_nature"]
    tz_disp = f"{meta['tz_name']} (UTC{meta['tz_offset']:+.2f})" if meta.get("tz_name") else f"UTC{meta['tz_offset']:+.2f}"
    ep_used = meta.get("ephemeris_backend_used", "builtin")
    ephem_badge_label = (
        f"swisseph-wasm {meta.get('swisseph_wasm_version') or ''}".strip() if ep_used == "swisseph_wasm"
        else ("External SwissEphem" if ep_used != "builtin"
              else ("Built-in (swisseph-wasm not installed)" if meta.get("ephemeris_fallback_reason") else "Built-in Pure Python"))
    )
    run_vim_label = (
        f"{d['running_dasa']['mahadasa']} / {d['running_dasa']['antardasa']}"
        if d["running_dasa"].get("antardasa") else d["running_dasa"]["mahadasa"]
    )
    run_ash_label = (
        f"{d['running_ashtottari']['mahadasa']} / {d['running_ashtottari']['antardasa']}"
        if d["running_ashtottari"].get("antardasa") else d["running_ashtottari"]["mahadasa"]
    )

    css = build_css(active_theme)
    js = build_js(cities_js_blob)

    # Compute v1.7.0 tab payloads (Transits, Sade Sati, Varshaphal, Compatibility, Remedies/Muhurta/Rectification)
    eff_tr_dt = transit_dt if transit_dt is not None else datetime.datetime.now()
    tr_data = chart.get_transits(eff_tr_dt)
    ss_timeline = chart.get_sade_sati_timeline(100)
    vp_data = chart.get_varshaphal(vp_year)
    muh_data = chart.get_muhurta(eff_tr_dt.date())
    sens_data = chart.get_birthtime_sensitivity()

    if embed_form:
        bdt_cur = chart.birth_dt
        base_hidden_map = {
            "name": chart.name, "gender": chart.gender,
            "date": bdt_cur.strftime("%Y-%m-%d"), "time": bdt_cur.strftime("%H:%M:%S"),
            "place": chart.place, "lat": str(chart.latitude), "lon": str(chart.longitude),
            "tzName": chart.tz_name, "tzOverride": chart.tz_override,
            "ayanamsa": chart.ayanamsa_mode, "trueNode": "1" if chart.true_node else "0",
            "avSchool": chart.ashtakavarga_school, "charaMode": chart.chara_mode,
            "drigSchool": chart.drig_school, "bhavaSys": chart.bhava_system,
            "ephemeris": chart.ephemeris_backend, "dasaYear": chart.dasa_year_type, "kalavelaSchool": chart.kalavela_school, "ashtottariMode": chart.ashtottari_mode, "rahuLatta": str(chart.rahu_latta_offset), "style": chart_style, "theme": active_theme,
        }
        if transit_dt is not None:
            base_hidden_map["trDate"] = transit_dt.strftime("%Y-%m-%d")
        if vp_year is not None:
            base_hidden_map["vpYear"] = str(vp_year)
        if partner_defaults and match_res is not None:
            base_hidden_map.update({
                "pName": partner_defaults["name"], "pDate": partner_defaults["date"],
                "pTime": partner_defaults["time"], "pLat": str(partner_defaults["lat"]),
                "pLon": str(partner_defaults["lon"]), "pTz": str(partner_defaults["tz"]),
            })

        def _hidden_excluding(exclude_keys):
            return "".join(
                f'<input type="hidden" name="{_esc(k)}" value="{_esc(v)}">'
                for k, v in base_hidden_map.items() if k not in exclude_keys
            )

        hidden_for_tr = _hidden_excluding({"trDate"})
        hidden_for_vp = _hidden_excluding({"vpYear"})
        hidden_for_match = _hidden_excluding({"pName", "pDate", "pTime", "pLat", "pLon", "pTz"})
    else:
        hidden_for_tr = hidden_for_vp = hidden_for_match = None

    p_def = partner_defaults or {
        "name": "Partner", "date": "2001-05-15", "time": "10:30:00",
        "lat": chart.latitude, "lon": chart.longitude, "tz": chart.tz_offset,
    }

    strengths_extras_html = build_strengths_extras_html(d, _tip)
    adv_dasas_html = build_advanced_dasas_html(chart, d, theme=active_theme)
    transits_tab_html = build_transits_tab_html(
        chart, tr_data, ss_timeline, hidden_for_tr, _guide_banner("transits"), _tip, eff_tr_dt.strftime("%Y-%m-%d")
    )
    varshaphal_tab_html = build_varshaphal_tab_html(
        vp_data, chart_style, active_theme, hidden_for_vp, _guide_banner("varshaphal"), _tip
    )
    compat_tab_html = build_compatibility_tab_html(
        d, match_res, p_def, hidden_for_match, _guide_banner("compatibility"), _tip
    )
    remedies_tab_html = build_remedies_tab_html(
        d, muh_data, sens_data, _guide_banner("remedies"), _tip
    )
    candid_data = build_candid_astrologer_report(d, transit_dict=tr_data)
    candid_tab_html = build_candid_tab_html(candid_data, _guide_banner("candid"), _tip)
    classical_tab_html = build_classical_library_tab_html(d, _guide_banner("classical"), _tip)
    _all_preds = chart.get_book_predictions(transit_dict=tr_data, varshaphal_dict=vp_data, match_res=match_res)
    pred_panels = render_tab_predictions(_all_preds)
    research_tab_html = build_research_analytics_tab_html(d, _guide_banner("research"), theme=active_theme)
    power_quad_card_html = (
        '<div class="card"><h3>&#127919; 2D Planetary Power Quadrant (Horsepower vs. Harmony)</h3>'
        '<p class="muted" style="margin-top:0;font-size:12.5px">Plots the 2 empirically independent strength factors: <b>Shadbala Ratio</b> (engine power) vs. <b>Composite Dignity</b> (Subhanka + Vimsopaka + Pradeepta).</p>'
        f'<div style="text-align:center">{render_power_quadrant_svg(d["data_science_analytics"]["power_quadrant"], theme=active_theme)}</div></div>'
    )

    # Companion Key Challenges & Cautions strip for Overview (zero sugarcoating!)
    caution_pills_list = []
    for y in d["yogas"]:
        if y["nature"] == "Challenging":
            caution_pills_list.append(f'<span class="badge danger">{_esc(y["name"])}</span>')
    for grp in candid_data["conjunctions"]:
        for pr in grp["pairs"]:
            if any(k in pr["title"] for k in ("Punarphoo", "Vish", "Grahan", "Angarak", "Chandal", "Shrapit", "Kujavat", "Shani-Mangal", "Surya-Shani")):
                caution_pills_list.append(f'<span class="badge danger tip-wrap" data-tip="{_esc(pr["reading"])}">{_esc(pr["title"])}</span>')
    if candid_data["gandanta"]:
        gb_txt = ", ".join(f"{g['body']} ({g['degree']}° {g['sign'][:3]})" for g in candid_data["gandanta"])
        caution_pills_list.append(f'<span class="badge warn tip-wrap" data-tip="Gandanta planets: {_esc(gb_txt)}">Gandanta ({len(candid_data["gandanta"])})</span>')
    if candid_data["mrityu_bhaga"]:
        mb_txt = ", ".join(f"{m['body']} ({m['degree']}° {m['sign'][:3]})" for m in candid_data["mrityu_bhaga"])
        caution_pills_list.append(f'<span class="badge warn tip-wrap" data-tip="Mrityu Bhaga hits: {_esc(mb_txt)}">Mrityu Bhaga ({len(candid_data["mrityu_bhaga"])})</span>')
    badh = candid_data["badhaka"]
    caution_pills_list.append(
        f'<span class="badge warn tip-wrap" data-tip="{_esc(badh["summary"])}">Badhaka H{badh["badhaka_house"]} ({_esc(badh["badhakesh"])})</span>'
    )
    rf_wk = candid_data["quick_risk_flags"]["weak_shadbala"]
    if rf_wk:
        caution_pills_list.append(f'<span class="badge danger">Weak Shadbala: {_esc(", ".join(rf_wk))}</span>')
    cautions_strip_html = (
        '<div class="cautions-strip">'
        '<b style="font-size:12px;color:var(--danger-ink);margin-right:4px">Key Challenges &amp; Cautions:</b> '
        + " ".join(caution_pills_list)
        + ' <button type="button" class="city-pill" onclick="activateTab(\'t-candid\')" style="margin-left:auto">Open Full Unfiltered Audit &rarr;</button>'
        '</div>'
    )

    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/>'
        '<meta name="viewport" content="width=device-width, initial-scale=1"/>'
        f'<title>Vedic Astrology (Jyotish) — {_esc(chart.name)}</title>'
        f'<style>{css}</style></head><body data-theme="{_esc(active_theme)}">'
        '<header><div class="hdr-inner">'
        f'<div><h1><span class="brand-mark" aria-hidden="true">&#9733;</span>Vedic Astrology (Jyotish) Workstation <span class="ver-tag">v{__version__}</span> <span class="eng-pill{" sw" if ep_used == "swisseph_wasm" else ""}">{_esc(ephem_badge_label)}</span></h1>'
        f'<p>Active Chart: <b>{_esc(meta["name"])} ({_esc(meta["gender"])})</b> &bull; {_esc(meta["birth_datetime"])} &bull; {_esc(meta["place"])} &bull; {_esc(tz_disp)}</p></div>'
        f'{header_actions}'
        '</div></header>'
        f'<div class="container">{form_html}'
        '<div class="summary-grid">'
        f'<div class="stat"><div class="k">Native &amp; Birth</div><div class="v">{_esc(meta["name"])} ({_esc(meta["gender"])})</div><div class="s">{_esc(meta["birth_datetime"])} &bull; {_esc(meta["place"])}</div></div>'
        f'<div class="stat"><div class="k">{_tip("Lagna (Ascendant)", "lagna")}</div><div class="v">{_esc(asc["formatted"])}</div><div class="s">{_esc(asc["sign"])} &bull; {_esc(asc["nakshatra"])} P{asc["pada"]}</div></div>'
        f'<div class="stat"><div class="k">{_tip("Janma Rasi & Star", "nakshatra")}</div><div class="v">{_esc(d["planets"]["Moon"]["sign"])}</div><div class="s">{_esc(panch["nakshatra"]["name"])} Pada {panch["nakshatra"]["pada"]} (Lord: {_esc(panch["nakshatra"]["lord"])})</div></div>'
        f'<div class="stat"><div class="k">{_tip("Running Vimshottari", "vimshottari")}</div><div class="v">{_esc(run_vim_label)}</div><div class="s">Ayanamsa: {_esc(meta["ayanamsa_dms"])} ({_esc(meta["ayanamsa_mode"].title())})</div></div>'
        f'<div class="stat"><div class="k">{_tip("Panchanga", "panchanga")}</div><div class="v">{_esc(panch["tithi"]["name"])}</div><div class="s">{_esc(panch["vara"]["name"])} &bull; {_esc(panch["yoga"]["name"])} &bull; SR {panch["sunrise"]}</div></div>'
        '</div>'
        f'{walkthrough_html}'
        '<div class="tabs" role="tablist" aria-label="Horoscope sections">'
        '<button type="button" class="tab-btn active" data-tab="t-overview" onclick="openTab(event,\'t-overview\')">&#10022; Charts &amp; Planets</button>'
        '<button type="button" class="tab-btn" data-tab="t-candid" onclick="openTab(event,\'t-candid\')">&#9878; Unfiltered Audit</button>'
        '<button type="button" class="tab-btn" data-tab="t-vargas" onclick="openTab(event,\'t-vargas\')">&#8862; 16 Divisional Charts</button>'
        '<button type="button" class="tab-btn" data-tab="t-strength" onclick="openTab(event,\'t-strength\')">&#9672; Shadbala &amp; Strengths</button>'
        '<button type="button" class="tab-btn" data-tab="t-ashtaka" onclick="openTab(event,\'t-ashtaka\')">&#9638; Ashtakavarga (SAV)</button>'
        '<button type="button" class="tab-btn" data-tab="t-dasas" onclick="openTab(event,\'t-dasas\')">&#9719; Dasas &amp; Sudarshana</button>'
        f'<button type="button" class="tab-btn" data-tab="t-yogas" onclick="openTab(event,\'t-yogas\')">&#9733; Yogas &amp; Doshas ({len(d["yogas"])})</button>'
        '<button type="button" class="tab-btn" data-tab="t-special" onclick="openTab(event,\'t-special\')">&#9678; Special Points &amp; Arudhas</button>'
        '<button type="button" class="tab-btn" data-tab="t-interp" onclick="openTab(event,\'t-interp\')">&#8962; 12-House Judgment</button>'
        '<button type="button" class="tab-btn" data-tab="t-transits" onclick="openTab(event,\'t-transits\')">&#8635; Transits &amp; Sade Sati</button>'
        '<button type="button" class="tab-btn" data-tab="t-varshaphal" onclick="openTab(event,\'t-varshaphal\')">&#9728; Varshaphal (Annual)</button>'
        '<button type="button" class="tab-btn" data-tab="t-compat" onclick="openTab(event,\'t-compat\')">&#9825; Compatibility</button>'
        '<button type="button" class="tab-btn" data-tab="t-remedies" onclick="openTab(event,\'t-remedies\')">&#9784; Remedies &amp; Muhurta</button>'
        '<button type="button" class="tab-btn" data-tab="t-research" onclick="openTab(event,\'t-research\')">&#128202; Research &amp; Analytics</button>'
        '<button type="button" class="tab-btn" data-tab="t-classical" onclick="openTab(event,\'t-classical\')">&#128218; Classical Library (7 Books)</button>'
        '<button type="button" class="tab-btn guide-tab" data-tab="t-guide" onclick="openTab(event,\'t-guide\')">&#128214; Learn &amp; Glossary</button>'
        '</div>'
        f'<div id="t-overview" class="tab-pane active"><div class="card">{_guide_banner("overview")}'
        '<div style="display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px">'
        '<button type="button" class="btn-outline" style="padding:6px 12px;font-size:12px" onclick="activateTab(\'t-classical\',true)">&#10024; Read Plain-English 7-Book Summary &rarr;</button>'
        '<button type="button" class="btn-outline" style="padding:6px 12px;font-size:12px" onclick="activateTab(\'t-research\',true)">&#128202; View 0&ndash;100 Scores, Power Quadrant &amp; Timing &rarr;</button>'
        '</div>'
        f'<div class="charts-grid"><div class="chart-box">{svg_d1}<div class="muted" style="font-size:11.5px;margin-top:4px">D-1 Rasi &bull; Overall Life &amp; Body</div></div><div class="chart-box">{svg_d9}<div class="muted" style="font-size:11.5px;margin-top:4px">D-9 Navamsa &bull; Marriage, Dharma &amp; Inner Strength</div></div><div class="chart-box">{svg_d10}<div class="muted" style="font-size:11.5px;margin-top:4px">D-10 Dasamsa &bull; Career, Authority &amp; Status</div></div></div><div class="zoom-hint" style="text-align:right;margin:-12px 0 10px">Tip: Click any SVG chart to open full-size inspector &bull; Alt+&larr;/&rarr; switches tabs</div>'
        '<h3>Planetary Positions (Sidereal / Nirayana)</h3><div style="overflow-x:auto"><table>'
        f'<thead><tr><th>Planet</th><th>Longitude</th><th>House</th><th>{_tip("Nakshatra", "nakshatra")}</th><th>{_tip("Dignity", "dignity")}</th><th>{_tip("Baladi", "baladi")}</th><th>{_tip("Deeptadi", "deeptadi")}</th><th>{_tip("D-60 Deity", "d60")}</th><th>Flags</th></tr></thead>'
        f'<tbody>{"".join(planet_rows)}</tbody></table></div>'
        f'<div class="yogas-strip"><b style="font-size:12px;color:var(--ok-ink);margin-right:6px">Key Benefic Yogas:</b> {top_yogas_pills}</div>{cautions_strip_html}'
        '</div>'
        f'{pred_panels["overview"]}</div>'
        f'<div id="t-vargas" class="tab-pane"><div class="card">{_guide_banner("vargas")}'
        '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:12px">'
        '<h3 style="margin:0">Complete Shodashavarga (16 Divisional Charts — BPHS Ch. 6)</h3>'
        '<input type="search" placeholder="Filter by code, name, or topic (e.g. D-10, career, marriage)..." oninput="filterVargas(this.value)" style="max-width:340px">'
        f'</div><div class="varga-grid">{"".join(varga_cards)}</div></div>'
        f'{pred_panels["vargas"]}</div>'
        f'<div id="t-strength" class="tab-pane"><div class="card">{_guide_banner("strength")}'
        '<h3>Shadbala (Six-Fold Strength in Virupas &amp; Rupas) &amp; Vimsopaka Bala</h3><div style="overflow-x:auto"><table>'
        f'<thead><tr><th>Planet</th><th>{_tip("Sthana", "sthana")}</th><th>{_tip("Dig", "dig")}</th><th>{_tip("Kala", "kala")}</th><th>{_tip("Chesta", "chesta")}</th><th>{_tip("Naisargika", "naisargika")}</th><th>{_tip("Drig", "drig")}</th><th>Total Rupas</th><th>Strength Ratio</th><th>{_tip("Vimsopaka", "vimsopaka")}</th></tr></thead>'
        f'<tbody>{"".join(shadbala_rows)}</tbody></table></div></div>{strengths_extras_html}{power_quad_card_html}{pred_panels["strength"]}</div>'
        f'<div id="t-ashtaka" class="tab-pane"><div class="card">{_guide_banner("ashtakavarga")}'
        f'<h3>{_tip("Sarvashtakavarga by House", "sav")} (SAV Total = {d["ashtakavarga"]["sav_total"]})</h3>'
        f'<div class="sav-chips">{sav_house_chips}</div>'
        f'<h3>{_tip("Bhinna Ashtakavarga (BAV)", "bav")}, SAV by Sign &amp; {_tip("Sodhya Pinda", "sodhya_pinda")}</h3><div style="overflow-x:auto"><table>'
        f'<thead><tr><th>Planet</th>{av_hdr}<th>Total</th><th>Sodhya Pinda</th></tr></thead><tbody>{"".join(av_rows)}</tbody></table></div></div>'
        f'{pred_panels["ashtaka"]}</div>'
        f'<div id="t-dasas" class="tab-pane"><div class="card">{_guide_banner("dasas")}'
        f'<div class="dasa-banner"><h3 style="margin-bottom:4px">Running Period Analysis</h3><p style="margin:0;font-size:13.5px">{_esc(d["interpretations"]["dasa_reading"])}</p></div>'
        f'<div class="sec-bar"><h3 style="margin:0">{_tip("Vimshottari Mahadasa & Antardasa (120 Years)", "vimshottari")}</h3>'
        '<div class="toolbar">'
        '<button type="button" class="btn-sm" onclick="jumpRunningVim()">Jump to Running</button>'
        '<button type="button" class="btn-sm" onclick="setVimDetails(true)">Expand All</button>'
        '<button type="button" class="btn-sm" onclick="setVimDetails(false)">Collapse All</button>'
        '</div></div>'
        f'<p class="muted" style="margin-top:0">Birth Balance: <b>{_esc(d["vimshottari"]["birth_balance_lord"])}</b> ({d["vimshottari"]["birth_balance_years"]:.2f} years) &bull; Span: {d["vimshottari"]["span_start"]} to {d["vimshottari"]["span_end"]}</p>{"".join(vim_blocks)}</div>'
        f'<div class="card"><h3>{_tip("Ashtottari Dasa (108-Year Cycle)", "ashtottari")} {asht_badge}</h3>'
        f'<p class="muted" style="margin-top:0;font-size:12.5px">{_esc(asht_note)} &bull; Running: <b>{_esc(run_ash_label)}</b></p>'
        f'<table><thead><tr><th>Mahadasa Lord</th><th>Duration</th><th>Start</th><th>End</th></tr></thead><tbody>{asht_rows}</tbody></table></div>'
        f'<div class="two-col"><div class="card"><h3>{_tip("Yogini Dasa (36-Year Cycle)", "yogini")}</h3><table><thead><tr><th>Yogini</th><th>Lord</th><th>Yrs</th><th>Start</th><th>End</th></tr></thead><tbody>{yogini_rows}</tbody></table></div>'
        f'<div class="card"><h3>{_tip("Chara Dasa", "chara_dasa")} ({_esc(d["chara_dasa"]["direction"])})</h3><table><thead><tr><th>Sign</th><th>Lord</th><th>Yrs</th><th>Start</th><th>End</th></tr></thead><tbody>{chara_rows}</tbody></table></div></div>{adv_dasas_html}{pred_panels["dasas"]}</div>'
        f'<div id="t-yogas" class="tab-pane"><div class="card">{_guide_banner("yogas")}'
        f'<div class="sec-bar"><h3 style="margin:0">Classical Yogas &amp; Doshas Detected ({len(d["yogas"])})</h3>'
        '<div class="toolbar">'
        '<button type="button" class="btn-sm yoga-filter-btn active" onclick="setYogaNat(this,\'All\')">All</button>'
        '<button type="button" class="btn-sm yoga-filter-btn" onclick="setYogaNat(this,\'Benefic\')">Benefic</button>'
        '<button type="button" class="btn-sm yoga-filter-btn" onclick="setYogaNat(this,\'Challenging\')">Challenging</button>'
        '<button type="button" class="btn-sm yoga-filter-btn" onclick="setYogaNat(this,\'Mixed\')">Mixed</button>'
        '<input id="yogaSearch" type="search" placeholder="Filter yogas..." oninput="filterYogas()" style="width:170px;padding:5px 9px;font-size:12px">'
        f'</div></div>{"".join(yoga_cards)}</div>'
        f'{pred_panels["yogas"]}</div>'
        f'<div id="t-special" class="tab-pane"><div class="card">{_guide_banner("special")}<h3>{_tip("Chara Karakas (8-Karaka Parasari Scheme)", "karaka")}</h3><div style="overflow-x:auto"><table><thead><tr><th>Code</th><th>Karaka</th><th>Planet</th><th>Sign</th><th>Advancement</th><th>Signification</th></tr></thead><tbody>{karaka_rows}</tbody></table></div></div>'
        f'<div class="two-col"><div class="card"><h3>{_tip("Arudha Padas (AL, UL, A2-A11)", "arudha")}</h3><table><thead><tr><th>Pada</th><th>Source</th><th>Lord</th><th>Sign</th><th>House</th></tr></thead><tbody>{arudha_rows}</tbody></table></div>'
        f'<div class="card"><h3>Special Lagnas</h3><table><thead><tr><th>Point</th><th>Sign</th><th>Longitude</th></tr></thead><tbody>{sl_rows}</tbody></table>'
        f'<h3 style="margin-top:18px">Upagrahas &amp; Kalavelas (Gulika / Mandi)</h3><table><thead><tr><th>Point</th><th>Sign</th><th>Longitude</th></tr></thead><tbody>{up_rows}</tbody></table></div></div>{pred_panels["special"]}</div>'
        f'<div id="t-interp" class="tab-pane"><div class="card">{_guide_banner("interp")}<h3>Ascendant, Functional Nature &amp; Longevity</h3>'
        f'<p style="margin-top:0"><b>{_esc(d["interpretations"]["ascendant_profile"])}</b></p>'
        f'<p style="font-size:13.5px"><b>Functional Benefics:</b> {_esc(", ".join(func["benefics"])) or "None"} &bull; <b>Yogakaraka:</b> {_esc(", ".join(func["yogakaraka"])) or "None"} &bull; <b>Functional Malefics:</b> {_esc(", ".join(func["malefics"])) or "None"} &bull; <b>{_tip("Marakas", "maraka")}:</b> {_esc(", ".join(d["longevity"]["marakas"]["all_marakas"]))}</p>'
        f'<p style="font-size:13.5px;margin-bottom:4px"><b>Synthesized Longevity:</b> {_esc(lon_sy.get("compartment", lon_tp["compartment"]))} ({_esc(lon_sy.get("range", lon_tp["range"]))}) &bull; <b>Three-Pairs:</b> {_esc(lon_tp["compartment"])} &bull; <b>{_tip("Pindayurdaya", "pindayurdaya")}:</b> {d["longevity"]["pindayurdaya_estimate"]["total_years"]} yrs &bull; <b>Amsayurdaya:</b> {d["longevity"]["amsayurdaya_estimate"]["total_years"]} yrs &bull; <b>Naisargayurdaya:</b> {d["longevity"]["naisargayurdaya_estimate"]["total_years"]} yrs</p>'
        f'<p class="muted" style="font-size:12px;margin:0">Primary Method: <b>{_esc(lon_sy.get("primary_method", "Pindayurdaya"))}</b> &mdash; {_esc(lon_sy.get("explanation", ""))}</p></div>'
        f'<div class="card"><h3>Systematic 12-House Judgment</h3><div class="two-col">{house_cards}</div></div>'
        f'{pred_panels["houses"]}</div>'
        f'<div id="t-candid" class="tab-pane">{candid_tab_html}{pred_panels["candid"]}</div>'
        f'<div id="t-transits" class="tab-pane">{transits_tab_html}{pred_panels["transits"]}</div>'
        f'<div id="t-varshaphal" class="tab-pane">{varshaphal_tab_html}{pred_panels["varshaphal"]}</div>'
        f'<div id="t-compat" class="tab-pane">{compat_tab_html}{pred_panels["compat"]}</div>'
        f'<div id="t-remedies" class="tab-pane">{remedies_tab_html}{pred_panels["remedies"]}</div>'
        f'<div id="t-research" class="tab-pane">{research_tab_html}</div>'
        f'<div id="t-classical" class="tab-pane">{classical_tab_html}</div>'
        '<div id="t-guide" class="tab-pane">'
        '<div class="card"><h3>How to Read Vedic Charts in 30 Seconds</h3>'
        '<div class="two-col">'
        '<div class="item-card"><b>North Indian (Diamond Style)</b><p style="margin:6px 0 0;font-size:13px"><b>Houses stay fixed:</b> House 1 (Ascendant/Lagna) is always the top-center diamond (shaded). Count houses counter-clockwise (H2 top-left triangle, H4 left diamond, H7 bottom diamond, H10 right diamond). The small gold numbers inside each house tell you which <b>Zodiac Sign</b> (1=Aries ... 12=Pisces) sits in that house.</p></div>'
        '<div class="item-card"><b>South Indian (Square Style)</b><p style="margin:6px 0 0;font-size:13px"><b>Zodiac Signs stay fixed:</b> Aries (Ar) is always row 1, column 2, counting clockwise around the border. The shaded box with the diagonal corner line marks your <b>Lagna (House 1)</b>. Count clockwise from that shaded box to find Houses 2 through 12.</p></div>'
        '</div>'
        '<h3 style="margin-top:16px">The 12 Houses (Bhavas) at a Glance</h3>'
        f'<div class="cheat-grid">{house_cheat_cards}</div>'
        '</div>'
        '<div class="card">'
        '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:10px">'
        f'<h3 style="margin:0">Searchable Jyotish Glossary ({len(GLOSSARY)} Core Concepts)</h3>'
        '<input id="glossSearch" type="search" placeholder="Search any term (e.g. Navamsa, Dasa, SAV, Yoga, Combust)..." oninput="filterGlossary()" style="max-width:340px">'
        '</div>'
        f'<div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px">{gloss_cat_btns}</div>'
        f'<div class="two-col">{glossary_cards}</div>'
        '</div>'
        '<div class="card"><h3>Cross-Book Classical Consensus &amp; Resolved School Differences (All 90 Audit Conflicts Resolved)</h3>'
        '<p class="muted" style="margin-top:0;font-size:12.5px">When classics differ (BPHS, Brihat Jataka, Phaladeepika, Jataka Parijata, Saravali, Jataka Chandrika, Uttara Kalamrita, Sripati, PVR &amp; B.V. Raman), this app applies the verified multi-classic consensus by default and provides live switches for major school choices:</p>'
        '<div class="tbl-wrap"><table><thead><tr><th>Topic</th><th>Classical Schools Compared</th><th>Canonical App Resolution</th></tr></thead><tbody>'
        '<tr><td><b>Ashtakavarga BAV</b></td><td>Parasara (BPHS) vs. Varahamihira (Brihat Jataka / Phaladeepika — 4-cell Moon/Venus diff)</td><td>Selectable <b>AV School</b> switch (verified 56/56 cells against Brihat Jataka Ch. 9).</td></tr>'
        '<tr><td><b>Gulika &amp; Mandi</b></td><td>Uttara Kalamrita/Kerala (Gulika start, Mandi mid) vs. BPHS/Phaladeepika (equated at start) vs. PVR (swapped)</td><td>Selectable <b>Gulika / Mandi</b> switch (<code>standard</code>, <code>bphs_equated</code>, <code>pvr</code>).</td></tr>'
        '<tr><td><b>Ashtottari Dasa</b></td><td>27-Star arcs (PVR/Modern) vs. 28-Star +Abhijit (BPHS Vol. 2 p. 514 / Jataka Parijata)</td><td>Selectable <b>Ashtottari Mode</b> switch (<code>27_star</code> or <code>28_abhijit</code>).</td></tr>'
        '<tr><td><b>Rahu Latta</b></td><td>8th star backward (Phaladeepika Ch. 26 v.44) vs. 9th star backward (PVR Ch. 26.7)</td><td>Selectable <b>Rahu Latta</b> switch (<code>8</code> or <code>9</code>).</td></tr>'
        '<tr><td><b>Virgo Rasi Multiplier &amp; Ekadhipatya</b></td><td>Brihat Jataka Ch. 26 + Phaladeepika Ch. 24 + Jataka Parijata + PVR Ex. 22 vs. BPHS Kapoor slip</td><td><b>Virgo = 5</b> &amp; 4-classic Ekadhipatya rule (occupied &lt; empty &rarr; replace empty with occupied).</td></tr>'
        '<tr><td><b>Yogas vs. Bhava Chalit</b></td><td>P.S. Sastri / Sripati / B.V. Raman vs. Whole-Sign-only</td><td>All Yogas judged strictly in <b>Rasi</b>; <b>Bhava Chalit</b> (Sripati/Equal switch) refines house delivery.</td></tr>'
        '<tr><td><b>Sankhya Nabhasa Yogas</b></td><td>Unanimous 4-classic rule (BPHS Ch. 35, Brihat Jataka Ch. 12, Saravali, Jataka Parijata)</td><td>Flags when earlier Asraya/Dala Nabhasa Yogas supersede Sankhya Yogas.</td></tr>'
        '<tr><td><b>Kalachakra Revati Group</b></td><td>BPHS Vol. 2 Ch. 46 + Phaladeepika Ch. 22 vs. PVR Table 45 print typo</td><td><b>Revati = Savya-1 (Aswini group)</b>; Uttarabhadrapada = Savya-2 (Bharani group).</td></tr>'
        '</tbody></table></div></div>'
        f'{pred_panels["guide"]}'
        '</div>'
        '</div>'
        f'<footer class="app-footer"><div><b>Vedic Astrology (Jyotish) Workstation v{__version__}</b> &bull; Classical Sources: BPHS Vols. 1&ndash;2, Phaladeepika, Brihat Jataka, P.V.R. Narasimha Rao &amp; B.V. Raman</div>'
        f'<div>Engine: {_esc(ephem_badge_label)} &bull; Ayanamsa: {_esc(meta["ayanamsa_mode"].title())} ({_esc(meta["ayanamsa_dms"])}) &bull; Dasa Year: {_esc(meta.get("dasa_year_type", "gregorian").title())} ({meta.get("dasa_year_days", 365.2425)}d)</div></footer>'
        '<div id="chartModal" role="dialog" aria-modal="true" aria-labelledby="chartModalTitle"><div class="modal-card"><div class="modal-hdr"><b id="chartModalTitle">Chart Inspector</b><button type="button" class="btn-sm" onclick="closeChartModal()">&times; Close (Esc)</button></div><div id="chartModalBody" class="modal-body"></div></div></div>'
        '<button type="button" id="backToTop" onclick="window.scrollTo({top:0,behavior:\'smooth\'})">&uarr; Top</button>'
        f'<div id="floatingTip" role="tooltip"></div><script>{js}</script></body></html>'
    )


def _extract_theme(params: dict) -> str:
    raw = (params.get("theme", [DEFAULT_THEME])[0] or DEFAULT_THEME).strip().lower()
    return raw if raw in VALID_THEMES else DEFAULT_THEME


def _build_chart_from_params(params: dict):
    dc = DEFAULT_CHART
    name = (params.get("name", [dc["name"]])[0] or dc["name"]).strip() or dc["name"]
    raw_gender = (params.get("gender", [dc["gender"]])[0] or dc["gender"]).strip().upper()
    gender = raw_gender if raw_gender in VALID_GENDERS else dc["gender"]
    date_s = (params.get("date", [dc["dob"]])[0] or dc["dob"]).strip()
    time_s = (params.get("time", [dc["tob"]])[0] or dc["tob"]).strip()
    bdt = parse_birth_datetime(date_s, time_s)

    place = (params.get("place", [dc["place"]])[0] or dc["place"]).strip() or dc["place"]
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
    raw_ayan = (params.get("ayanamsa", ["lahiri"])[0] or "lahiri").strip().lower()
    ayanamsa = raw_ayan if raw_ayan in VALID_AYANAMSAS else "lahiri"
    true_node = (params.get("trueNode", ["0"])[0] or "0").strip().lower() in ("1", "true", "yes")
    raw_style = (params.get("style", ["north"])[0] or "north").strip().lower()
    style = raw_style if raw_style in VALID_STYLES else "north"

    raw_av = (params.get("avSchool", ["parasara"])[0] or "parasara").strip().lower()
    av_school = "phaladeepika" if raw_av in ("phaladeepika", "astrosage", "raman") else "parasara"
    raw_cm = (params.get("charaMode", ["parasara"])[0] or "parasara").strip().lower()
    chara_mode = "knrao" if raw_cm == "knrao" else "parasara"
    raw_ds = (params.get("drigSchool", ["bphs"])[0] or "bphs").strip().lower()
    drig_school = "standard" if raw_ds in ("standard", "astrosage", "raman") else "bphs"
    raw_bs = (params.get("bhavaSys", ["sripati"])[0] or "sripati").strip().lower()
    bhava_sys = "equal" if raw_bs == "equal" else "sripati"

    raw_ep = (params.get("ephemeris", ["auto"])[0] or "auto").strip().lower()
    ephem_backend = raw_ep if raw_ep in ("auto", "swisseph_wasm", "builtin") else "auto"
    raw_dy = (params.get("dasaYear", ["gregorian"])[0] or "gregorian").strip().lower()
    dasa_year_type = raw_dy if raw_dy in ("gregorian", "sidereal", "savana") else "gregorian"
    raw_ks = (params.get("kalavelaSchool", ["standard"])[0] or "standard").strip().lower()
    kalavela_school = raw_ks if raw_ks in ("standard", "bphs_equated", "pvr") else "standard"
    raw_am = (params.get("ashtottariMode", ["27_star"])[0] or "27_star").strip().lower()
    ashtottari_mode = raw_am if raw_am in ("27_star", "28_abhijit") else "27_star"
    try:
        rahu_latta_offset = 9 if int(params.get("rahuLatta", ["8"])[0] or 8) == 9 else 8
    except Exception:
        rahu_latta_offset = 8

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
        ashtakavarga_school=av_school,
        chara_mode=chara_mode,
        drig_school=drig_school,
        bhava_system=bhava_sys,
        ephemeris_backend=ephem_backend,
        dasa_year_type=dasa_year_type,
        kalavela_school=kalavela_school,
        ashtottari_mode=ashtottari_mode,
        rahu_latta_offset=rahu_latta_offset,
    )
    return chart, style


class VedicHandler(BaseHTTPRequestHandler):
    def _send_nocache(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        self.send_header("X-Vedic-App-Version", __version__)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/shutdown":
            origin = (self.headers.get("Origin") or "").strip()
            expected_tok = getattr(self.server, "shutdown_token", "")
            provided_tok = (self.headers.get("X-Shutdown-Token") or "").strip()
            is_local = self.client_address[0] in ("127.0.0.1", "::1")
            origin_ok = (not origin) or origin.startswith("http://127.0.0.1:") or origin.startswith("http://localhost:")
            tok_ok = bool(expected_tok) and secrets.compare_digest(provided_tok, expected_tok)
            if not (is_local and origin_ok and tok_ok):
                err = json.dumps({"ok": False, "error": "Forbidden: missing or invalid X-Shutdown-Token / Origin"}).encode("utf-8")
                self.send_response(403)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_nocache()
                self.end_headers()
                self.wfile.write(err)
                return
            payload = json.dumps({"status": "shutting_down", "version": __version__, "pid": os.getpid()}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self._send_nocache()
            self.end_headers()
            self.wfile.write(payload)
            threading.Thread(target=self.server.shutdown, daemon=True).start()
            return
        if parsed.path == "/api/chart/external":
            try:
                content_len = int(self.headers.get("Content-Length", "0"))
                if content_len <= 0 or content_len > 2_000_000:
                    raise ValueError("Invalid Content-Length for JSON payload.")
                body = json.loads(self.rfile.read(content_len).decode("utf-8"))
                dc = DEFAULT_CHART
                bdt = parse_birth_datetime(str(body.get("date", dc["dob"])), str(body.get("time", dc["tob"])))
                ext_eph = body.get("external_ephemeris")
                if not isinstance(ext_eph, dict):
                    raise ValueError("Request JSON must contain an 'external_ephemeris' object.")
                chart = VedicHoroscope(
                    birth_dt=bdt,
                    tz_offset=float(body["tz"]) if "tz" in body and body["tz"] not in ("", None) else None,
                    latitude=float(body.get("lat", dc["lat"])),
                    longitude=float(body.get("lon", dc["lon"])),
                    name=str(body.get("name", dc["name"])).strip() or dc["name"],
                    gender=str(body.get("gender", dc["gender"])).strip().upper(),
                    place=str(body.get("place", dc["place"])).strip() or dc["place"],
                    tz_name=str(body.get("tzName", dc["tzName"])).strip(),
                    tz_override=str(body.get("tzOverride", "")).strip(),
                    ayanamsa=str(body.get("ayanamsa", "lahiri")).strip().lower(),
                    true_node=bool(body.get("trueNode", False)),
                    ashtakavarga_school=str(body.get("avSchool", "parasara")).strip().lower(),
                    chara_mode=str(body.get("charaMode", "parasara")).strip().lower(),
                    drig_school=str(body.get("drigSchool", "bphs")).strip().lower(),
                    bhava_system=str(body.get("bhavaSys", "sripati")).strip().lower(),
                    dasa_year_type=str(body.get("dasaYear", "gregorian")).strip().lower(),
                    kalavela_school=str(body.get("kalavelaSchool", "standard")).strip().lower(),
                    ashtottari_mode=str(body.get("ashtottariMode", "27_star")).strip().lower(),
                    rahu_latta_offset=int(body.get("rahuLatta", 8) or 8),
                    external_ephemeris=ext_eph,
                )
                payload = chart.to_json().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_nocache()
                self.end_headers()
                self.wfile.write(payload)
            except Exception as exc:
                err = json.dumps({"ok": False, "error": str(exc)}).encode("utf-8")
                self.send_response(400)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_nocache()
                self.end_headers()
                self.wfile.write(err)
            return
        self.send_response(404)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if parsed.path == "/api/health":
            payload = json.dumps({
                "app": "vedic_astro",
                "version": __version__,
                "default_theme": DEFAULT_THEME,
                "pid": os.getpid(),
                "supports_shutdown": True,
                "swisseph_wasm": get_swisseph_status(),
            }).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self._send_nocache()
            self.end_headers()
            self.wfile.write(payload)
            return
        params = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
        params = {k: v for k, v in params.items() if k == "tzOverride" or (v and v[0].strip() != "")}
        try:
            if parsed.path == "/api/ephemeris/status":
                payload = json.dumps(get_swisseph_status(), indent=2).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_nocache()
                self.end_headers()
                self.wfile.write(payload)
                return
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
            theme = _extract_theme(params)

            # Optional transit date, varshaphal year, & partner match parameters
            tr_dt = None
            if "trDate" in params:
                tr_dt = parse_birth_datetime(params["trDate"][0], "12:00:00")
            vp_year = None
            if "vpYear" in params:
                vp_year = int(params["vpYear"][0])
                if not (1800 <= vp_year <= 2200):
                    raise ValueError(f"vpYear must be between 1800 and 2200 (got {vp_year}).")
            match_res = None
            partner_defaults = None
            if "pDate" in params:
                p_name = (params.get("pName", ["Partner"])[0] or "Partner").strip()
                p_date = params["pDate"][0].strip()
                p_time = (params.get("pTime", ["12:00:00"])[0] or "12:00:00").strip()
                p_lat = float(params.get("pLat", [str(chart.latitude)])[0])
                p_lon = float(params.get("pLon", [str(chart.longitude)])[0])
                p_tz = float(params.get("pTz", [str(chart.tz_offset)])[0])
                partner_defaults = {"name": p_name, "date": p_date, "time": p_time, "lat": p_lat, "lon": p_lon, "tz": p_tz}
                partner_chart = VedicHoroscope(
                    birth_dt=parse_birth_datetime(p_date, p_time),
                    tz_offset=p_tz, latitude=p_lat, longitude=p_lon,
                    name=p_name, ayanamsa=chart.ayanamsa_mode, true_node=chart.true_node,
                    include_pratyantardasa=False,
                )
                match_res = chart.match_with(partner_chart)

            if parsed.path == "/api/chart":
                payload = chart.to_json().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_nocache()
                self.end_headers()
                self.wfile.write(payload)
            elif parsed.path == "/api/candid":
                payload = json.dumps(chart.get_candid_report(tr_dt), indent=2, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_nocache()
                self.end_headers()
                self.wfile.write(payload)
            elif parsed.path == "/api/transits":
                payload = json.dumps({
                    "transits": chart.get_transits(tr_dt),
                    "sade_sati": chart.get_sade_sati_timeline(100),
                }, indent=2, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_nocache()
                self.end_headers()
                self.wfile.write(payload)
            elif parsed.path == "/api/varshaphal":
                payload = json.dumps(chart.get_varshaphal(vp_year), indent=2, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_nocache()
                self.end_headers()
                self.wfile.write(payload)
            elif parsed.path == "/api/match":
                if match_res is None:
                    raise ValueError("Provide pDate (YYYY-MM-DD), pTime, pLat, pLon, pTz to compute Ashtakoota match.")
                payload = json.dumps(match_res, indent=2, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_nocache()
                self.end_headers()
                self.wfile.write(payload)
            elif parsed.path == "/export/html":
                page = render_html_report(
                    chart, chart_style=style, embed_form=False, theme=theme,
                    transit_dt=tr_dt, vp_year=vp_year, match_res=match_res, partner_defaults=partner_defaults,
                ).encode("utf-8")
                safe_fn = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in chart.name).strip("_") or "horoscope"
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Disposition", f'attachment; filename="{safe_fn}_jyotish_report.html"')
                self._send_nocache()
                self.end_headers()
                self.wfile.write(page)
            else:
                page = render_html_report(
                    chart, chart_style=style, embed_form=True, theme=theme,
                    transit_dt=tr_dt, vp_year=vp_year, match_res=match_res, partner_defaults=partner_defaults,
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self._send_nocache()
                self.end_headers()
                self.wfile.write(page)
        except Exception as exc:
            if parsed.path.startswith("/api/"):
                err = json.dumps({"ok": False, "error": str(exc)}).encode("utf-8")
                self.send_response(400)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_nocache()
                self.end_headers()
                self.wfile.write(err)
            else:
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


def run_server(
    host: str = "127.0.0.1",
    port: int = DEFAULT_PORT,
    open_browser: bool = False,
    replace_existing: bool = True,
):
    if _port_is_listening(host, port):
        if replace_existing:
            freed = _stop_old_vedic_server(host, port)
            if not freed:
                pids = _find_listening_pids(port)
                pid_msg = f" (PID(s): {', '.join(str(p) for p in pids)})" if pids else ""
                raise SystemExit(
                    f"ERROR: Port {port} is already in use by another process{pid_msg} and could not be replaced.\n"
                    f"Stop that process first (Windows: 'taskkill /PID <pid> /F' | macOS/Linux: 'kill <pid>'),\n"
                    f"or launch on another port: python web_app.py --port {port + 1} --open"
                )
        else:
            raise SystemExit(
                f"ERROR: Port {port} is already in use. Stop the existing server or run without --no-replace."
            )

    server = ReusableHTTPServer((host, port), VedicHandler)
    url = f"http://{host}:{port}"
    open_url = f"{url}/?v={__version__}"
    print(f"Vedic Astrology (Jyotish) Workstation v{__version__} running at {url} (PID {os.getpid()})")
    print(f"Theme: Celestial Indigo & Gold (switchable to Midnight / Classic in header)")
    sw_st = get_swisseph_status()
    print(f"Ephemeris: swisseph-wasm {sw_st['declared_spec']} ready={sw_st['ready']} ({sw_st['setup_hint']})")
    print(f"Default Chart: {DEFAULT_CHART['name']} ({DEFAULT_CHART['gender']}, {DEFAULT_CHART['dob']} {DEFAULT_CHART['tob']}, {DEFAULT_CHART['place']})")
    print(f"Loaded {len(WORLD_CITIES)} world cities ([0]={WORLD_CITIES[0]['name']}, [1]={WORLD_CITIES[1]['name']}).")
    print("Press Ctrl+C to stop.")
    if open_browser:
        webbrowser.open(open_url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Run the pure-Python Vedic Astrology Web UI (default port 8080)")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT)
    ap.add_argument("--open", action="store_true", help="Automatically open the UI in your default browser")
    ap.add_argument("--no-replace", action="store_true", help="Do not automatically stop an older Vedic Astrology server already using the port")
    args = ap.parse_args()
    run_server(args.host, args.port, open_browser=args.open, replace_existing=(not args.no_replace))
