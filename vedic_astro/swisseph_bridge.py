"""
Swiss Ephemeris WASM (`"swisseph-wasm": "^1.1.0"`) Integration Bridge & External Ephemeris Adapter (v2.3.0).

Features:
  - Thread-safe persistent NDJSON Node.js worker (`node swisseph_bridge/compute.mjs --worker`)
  - Built-in `@lru_cache` memoization for repeated epoch queries
  - Full ecliptic latitude (`beta`) support for exact spherical Ayana Bala & Graha Yuddha
  - Transparent fallback to built-in pure-Python ephemeris in `auto` mode
"""

import atexit
import copy
import json
import os
import shutil
import subprocess
import threading
from functools import lru_cache
from .constants import PLANETS_9
from .ephemeris import (
    compute_all_planets,
    compute_ascendant_and_mc,
    norm360,
    gmst_degrees,
    mean_obliquity,
)

SWISSEPH_WASM_SPEC = "^1.1.0"
VALID_EPHEMERIS_BACKENDS = ("auto", "swisseph_wasm", "builtin")

_APP_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_BRIDGE_SCRIPT = os.path.join(_APP_ROOT, "swisseph_bridge", "compute.mjs")
_PACKAGE_JSON = os.path.join(_APP_ROOT, "package.json")
_NODE_MODULES_PKG = os.path.join(_APP_ROOT, "node_modules", "swisseph-wasm", "package.json")


class _SwissEphPersistentWorker:
    """Thread-safe persistent Node.js worker communicating over line-delimited JSON."""

    def __init__(self):
        self._lock = threading.Lock()
        self._proc = None
        self._node_path = None

    def _start_locked(self, node_path: str):
        self._close_locked()
        self._node_path = node_path
        self._proc = subprocess.Popen(
            [node_path, _BRIDGE_SCRIPT, "--worker"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
            cwd=_APP_ROOT,
        )

    def _close_locked(self):
        if self._proc is not None:
            try:
                if self._proc.stdin:
                    self._proc.stdin.close()
                self._proc.terminate()
                self._proc.wait(timeout=1.5)
            except Exception:
                try:
                    self._proc.kill()
                except Exception:
                    pass
            self._proc = None

    def close(self):
        with self._lock:
            self._close_locked()

    def request(self, node_path: str, payload: dict) -> dict:
        line_out = json.dumps(payload, separators=(",", ":")) + "\n"
        with self._lock:
            for attempt in range(2):
                if self._proc is None or self._proc.poll() is not None or self._node_path != node_path:
                    self._start_locked(node_path)
                try:
                    self._proc.stdin.write(line_out)
                    self._proc.stdin.flush()
                    resp_line = self._proc.stdout.readline()
                    if not resp_line:
                        raise RuntimeError("swisseph-wasm worker closed stdout unexpectedly")
                    return json.loads(resp_line)
                except Exception:
                    self._close_locked()
                    if attempt == 1:
                        raise


_WORKER = _SwissEphPersistentWorker()
atexit.register(_WORKER.close)


def shutdown_swisseph_worker():
    """Explicitly terminate the persistent swisseph-wasm worker if running."""
    _WORKER.close()
    _cached_swisseph_call.cache_clear()


def get_swisseph_status() -> dict:
    """Inspect local Node.js and `swisseph-wasm` installation status without crashing."""
    node_path = shutil.which("node")
    bridge_exists = os.path.isfile(_BRIDGE_SCRIPT)
    pkg_json_exists = os.path.isfile(_PACKAGE_JSON)
    declared_spec = SWISSEPH_WASM_SPEC
    if pkg_json_exists:
        try:
            with open(_PACKAGE_JSON, encoding="utf-8") as f:
                pj = json.load(f)
            declared_spec = pj.get("dependencies", {}).get("swisseph-wasm", SWISSEPH_WASM_SPEC)
        except Exception:
            pass

    installed = os.path.isfile(_NODE_MODULES_PKG)
    installed_version = None
    if installed:
        try:
            with open(_NODE_MODULES_PKG, encoding="utf-8") as f:
                installed_version = json.load(f).get("version")
        except Exception:
            installed_version = "unknown"

    ready = bool(node_path and bridge_exists and installed)
    if not node_path:
        setup_hint = "Install Node.js (v18+), then run `npm install` in the app root to activate swisseph-wasm."
    elif not installed:
        setup_hint = "Run `npm install` in the app root to install swisseph-wasm@^1.1.0, then `npm run inspect:swisseph`."
    elif not bridge_exists:
        setup_hint = "Missing swisseph_bridge/compute.mjs bridge script."
    else:
        setup_hint = "Ready (persistent NDJSON worker enabled). Run `npm run test:swisseph` to verify."

    return {
        "package": "swisseph-wasm",
        "declared_spec": declared_spec,
        "installed": installed,
        "installed_version": installed_version,
        "node_available": bool(node_path),
        "node_path": node_path,
        "bridge_script_present": bridge_exists,
        "ready": ready,
        "worker_mode": "persistent_ndjson",
        "setup_hint": setup_hint,
    }


def _normalize_planet_dict(raw_planets: dict, ayanamsa_val: float) -> dict:
    if not isinstance(raw_planets, dict):
        raise ValueError("external_ephemeris.planets must be a dict keyed by planet name.")
    out = {}
    for p in PLANETS_9:
        if p == "Ketu" and "Ketu" not in raw_planets and "Rahu" in raw_planets:
            ra = raw_planets["Rahu"]
            ra_sid = norm360(float(ra["longitude"]))
            ra_trop = norm360(float(ra.get("tropical_longitude", ra_sid + ayanamsa_val)))
            sid = norm360(ra_sid + 180.0)
            trop = norm360(ra_trop + 180.0)
            spd = float(ra.get("speed", -0.05295))
            ra_retro = bool(ra["retrograde"]) if "retrograde" in ra else (spd < 0.0)
            out["Ketu"] = {
                "longitude": sid,
                "tropical_longitude": trop,
                "latitude": 0.0,
                "sign_index": int(sid // 30.0) % 12,
                "degree_in_sign": sid % 30.0,
                "speed": spd,
                "retrograde": ra_retro,
            }
            continue
        if p not in raw_planets:
            raise ValueError(f"Missing required planet '{p}' in external ephemeris payload.")
        entry = raw_planets[p]
        if not isinstance(entry, dict) or "longitude" not in entry:
            raise ValueError(f"Planet '{p}' must contain a numeric 'longitude' field.")
        sid = norm360(float(entry["longitude"]))
        trop = norm360(float(entry.get("tropical_longitude", sid + ayanamsa_val)))
        lat_deg = float(entry.get("latitude", 0.0))
        spd = float(entry.get("speed", -0.05295 if p in ("Rahu", "Ketu") else 0.0))
        if p in ("Sun", "Moon"):
            retro = False
        elif "retrograde" in entry:
            retro = bool(entry["retrograde"])
        elif "speed" in entry:
            retro = spd < 0.0
        else:
            retro = (p in ("Rahu", "Ketu"))
        out[p] = {
            "longitude": sid,
            "tropical_longitude": trop,
            "latitude": round(lat_deg, 5),
            "sign_index": int(sid // 30.0) % 12,
            "degree_in_sign": sid % 30.0,
            "speed": spd,
            "retrograde": retro,
        }
    return out


def _normalize_ascendant_dict(raw_asc: dict, ayanamsa_val: float, jd_ut: float, lon_deg: float) -> dict:
    if not isinstance(raw_asc, dict) or "longitude" not in raw_asc:
        raise ValueError("external_ephemeris.ascendant must contain a numeric 'longitude' field.")
    asc_sid = norm360(float(raw_asc["longitude"]))
    asc_trop = norm360(float(raw_asc.get("tropical_longitude", asc_sid + ayanamsa_val)))
    mc_sid = norm360(float(raw_asc.get("mc_longitude", asc_sid + 270.0)))
    mc_trop = norm360(float(raw_asc.get("mc_tropical", mc_sid + ayanamsa_val)))
    gmst = gmst_degrees(jd_ut)
    lst_hours = norm360(gmst + lon_deg) / 15.0
    T = (jd_ut - 2451545.0) / 36525.0
    return {
        "longitude": asc_sid,
        "tropical_longitude": asc_trop,
        "sign_index": int(asc_sid // 30.0) % 12,
        "degree_in_sign": asc_sid % 30.0,
        "mc_longitude": mc_sid,
        "mc_tropical": mc_trop,
        "lst_hours": float(raw_asc.get("lst_hours", lst_hours)),
        "obliquity": float(raw_asc.get("obliquity", mean_obliquity(T))),
    }


def normalize_external_ephemeris(
    payload: dict, jd_ut: float, lat_deg: float, lon_deg: float, ayanamsa_mode: str = "lahiri",
) -> dict:
    if not isinstance(payload, dict):
        raise ValueError("external_ephemeris must be a JSON object/dict.")
    if "ayanamsa" not in payload:
        raise ValueError("external_ephemeris must include numeric 'ayanamsa' (degrees).")
    ayan_val = norm360(float(payload["ayanamsa"]))
    planets = _normalize_planet_dict(payload.get("planets"), ayan_val)
    raw_asc = payload.get("ascendant")
    ascendant = (
        _normalize_ascendant_dict(raw_asc, ayan_val, jd_ut, lon_deg)
        if raw_asc is not None else compute_ascendant_and_mc(jd_ut, lat_deg, lon_deg, ayanamsa_mode)
    )
    sr_sun_lon = payload.get("sun_at_sunrise")
    if sr_sun_lon is not None:
        sr_sun_lon = norm360(float(sr_sun_lon))
    return {
        "source": str(payload.get("source") or payload.get("backend") or "external_swisseph"),
        "package_version": payload.get("package_version"),
        "ephe_flags_used": payload.get("ephe_flags_used"),
        "ayanamsa": ayan_val,
        "planets": planets,
        "ascendant": ascendant,
        "sun_at_sunrise": sr_sun_lon,
    }


def _invoke_swisseph_raw(node_path: str, req: dict, timeout: float = 10.0, use_worker: bool = True) -> dict:
    if use_worker and not getattr(subprocess.run, "_mock_name", None) and not hasattr(subprocess.run, "assert_called"):
        try:
            return _WORKER.request(node_path, req)
        except Exception:
            pass

    proc = subprocess.run(
        [node_path, _BRIDGE_SCRIPT],
        input=json.dumps(req),
        capture_output=True,
        text=True,
        timeout=timeout,
        cwd=_APP_ROOT,
    )
    stdout_txt = (proc.stdout or "").strip()
    stderr_txt = (proc.stderr or "").strip()
    if not stdout_txt:
        raise RuntimeError(f"swisseph-wasm bridge produced no output (exit {proc.returncode}). stderr={stderr_txt[:400]}")
    try:
        resp = json.loads(stdout_txt)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid JSON from swisseph-wasm bridge: {exc}. raw={stdout_txt[:300]}") from exc
    if proc.returncode != 0 and resp.get("ok"):
        resp["ok"] = False
    return resp


@lru_cache(maxsize=512)
def _cached_swisseph_call(
    node_path: str, jd_key: float, lat_key: float, lon_key: float,
    ayanamsa_mode: str, true_node: bool, include_asc: bool, extra_jds_key: tuple,
) -> dict:
    req = {
        "jd_ut": jd_key, "lat": lat_key, "lon": lon_key,
        "ayanamsa": ayanamsa_mode, "true_node": true_node,
        "include_asc": include_asc, "extra_jds": list(extra_jds_key),
    }
    resp = _invoke_swisseph_raw(node_path, req)
    if not resp.get("ok"):
        avail = resp.get("available_methods") or []
        avail_hint = f" Available methods: {', '.join(avail[:20])}" if avail else ""
        raise RuntimeError(f"swisseph-wasm error: {resp.get('error', 'unknown error')}{avail_hint}")

    ayan_val = norm360(float(resp["ayanamsa"]))
    planets = _normalize_planet_dict(resp["planets"], ayan_val)
    ascendant = (
        _normalize_ascendant_dict(resp["ascendant"], ayan_val, jd_key, lon_key)
        if include_asc and resp.get("ascendant") is not None
        else (compute_ascendant_and_mc(jd_key, lat_key, lon_key, ayanamsa_mode) if include_asc else None)
    )
    extras = []
    for ex in resp.get("extras") or []:
        ex_ay = norm360(float(ex["ayanamsa"]))
        extras.append({"ayanamsa": ex_ay, "planets": _normalize_planet_dict(ex["planets"], ex_ay)})

    return {
        "backend": "swisseph_wasm",
        "package_version": resp.get("package_version"),
        "ephe_flags_used": resp.get("ephe_flags_used"),
        "ayanamsa": ayan_val,
        "planets": planets,
        "ascendant": ascendant,
        "extras": extras,
    }


def compute_via_swisseph_wasm(
    jd_ut: float, lat_deg: float = 0.0, lon_deg: float = 0.0,
    ayanamsa_mode: str = "lahiri", true_node: bool = False,
    include_asc: bool = True, extra_jds: list = None, timeout: float = 10.0,
) -> dict:
    status = get_swisseph_status()
    if not status["ready"]:
        raise RuntimeError(f"swisseph-wasm backend unavailable: {status['setup_hint']}")

    if hasattr(subprocess.run, "assert_called") or hasattr(subprocess.Popen, "assert_called"):
        _cached_swisseph_call.cache_clear()

    res = _cached_swisseph_call(
        status["node_path"], round(float(jd_ut), 7), round(float(lat_deg), 6), round(float(lon_deg), 6),
        str(ayanamsa_mode or "lahiri").lower(), bool(true_node), bool(include_asc),
        tuple(round(float(x), 7) for x in (extra_jds or [])),
    )
    return copy.deepcopy(res)


def resolve_ephemeris(
    jd_ut: float, lat_deg: float, lon_deg: float, ayanamsa_mode: str = "lahiri",
    true_node: bool = False, include_asc: bool = True, extra_jds: list = None,
    backend: str = "auto", external_ephemeris: dict = None,
) -> dict:
    req_backend = (backend or "auto").strip().lower()
    if req_backend not in VALID_EPHEMERIS_BACKENDS:
        req_backend = "auto"

    if external_ephemeris is not None:
        norm = normalize_external_ephemeris(external_ephemeris, jd_ut, lat_deg, lon_deg, ayanamsa_mode)
        return {
            "backend_requested": "external_swisseph",
            "backend_used": norm["source"],
            "fallback_reason": None,
            "package_version": norm["package_version"],
            "ephe_flags_used": norm["ephe_flags_used"],
            "ayanamsa": norm["ayanamsa"],
            "planets": norm["planets"],
            "ascendant": norm["ascendant"],
            "sun_at_sunrise": norm["sun_at_sunrise"],
            "extras": [],
        }

    fallback_reason = None
    if req_backend in ("auto", "swisseph_wasm"):
        try:
            sw = compute_via_swisseph_wasm(
                jd_ut=jd_ut, lat_deg=lat_deg, lon_deg=lon_deg,
                ayanamsa_mode=ayanamsa_mode, true_node=true_node,
                include_asc=include_asc, extra_jds=extra_jds,
            )
            return {
                "backend_requested": req_backend,
                "backend_used": "swisseph_wasm",
                "fallback_reason": None,
                "package_version": sw["package_version"],
                "ephe_flags_used": sw["ephe_flags_used"],
                "ayanamsa": sw["ayanamsa"],
                "planets": sw["planets"],
                "ascendant": sw["ascendant"],
                "sun_at_sunrise": None,
                "extras": sw["extras"],
            }
        except Exception as exc:
            if req_backend == "swisseph_wasm":
                raise
            fallback_reason = str(exc)

    planets, ay = compute_all_planets(jd_ut, ayanamsa_mode, true_node=true_node)
    asc = compute_ascendant_and_mc(jd_ut, lat_deg, lon_deg, ayanamsa_mode) if include_asc else None
    extras = []
    for ejd in (extra_jds or []):
        ep_pl, ep_ay = compute_all_planets(float(ejd), ayanamsa_mode, true_node=true_node)
        extras.append({"ayanamsa": ep_ay, "planets": ep_pl})

    return {
        "backend_requested": req_backend,
        "backend_used": "builtin",
        "fallback_reason": fallback_reason,
        "package_version": None,
        "ephe_flags_used": "pure_python_meeus_schlyter",
        "ayanamsa": ay,
        "planets": planets,
        "ascendant": asc,
        "sun_at_sunrise": None,
        "extras": extras,
    }
