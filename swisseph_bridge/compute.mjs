/**
 * Adaptive Node.js subprocess bridge connecting `vedic_astro` (Python) to `swisseph-wasm` (^1.1.0).
 *
 * Protocol:
 *   - `--check`     : Verify package loads & print available methods as JSON.
 *   - `--self-test` : Run Dishant benchmark (1999-12-18 12:45 IST, Morbi) & print JSON.
 *   - (stdin JSON)  : Read request `{ jd_ut, lat, lon, ayanamsa, true_node, include_asc, extra_jds }`,
 *                     write JSON response `{ ok, backend, package_version, ayanamsa, planets, ascendant, extras }`.
 *
 * Note: Because `swisseph-wasm@1.1.0` could not be installed in the build sandbox, this adapter
 * detects both `swe_*`-prefixed and unprefixed method/constant conventions at runtime and returns
 * a detailed diagnostic (including `available_methods`) if a wrapper signature differs.
 */
import fs from "node:fs";
import readline from "node:readline";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

function getInstalledVersion() {
  try {
    const pkgPath = path.resolve(__dirname, "..", "node_modules", "swisseph-wasm", "package.json");
    if (fs.existsSync(pkgPath)) {
      const parsed = JSON.parse(fs.readFileSync(pkgPath, "utf-8"));
      return parsed.version || "unknown";
    }
  } catch {
    // ignore
  }
  return "unknown";
}

function norm360(deg) {
  let x = deg % 360.0;
  if (x < 0) x += 360.0;
  return x;
}

function listMethods(obj) {
  if (!obj) return [];
  const own = Object.keys(obj);
  const proto = Object.getPrototypeOf(obj);
  const pKeys = proto ? Object.getOwnPropertyNames(proto) : [];
  return [...new Set([...own, ...pKeys])].filter((k) => k !== "constructor").sort();
}

function pickFn(obj, names) {
  for (const n of names) {
    if (typeof obj[n] === "function") return obj[n].bind(obj);
  }
  return null;
}

function pickConst(obj, names, fallback) {
  for (const n of names) {
    if (typeof obj[n] === "number") return obj[n];
  }
  return fallback;
}

async function loadSwissEph() {
  let mod;
  try {
    mod = await import("swisseph-wasm");
  } catch (err) {
    throw new Error(
      `Cannot import "swisseph-wasm". Run "npm install" in the app directory. Detail: ${err?.message || err}`
    );
  }

  let swe = null;
  if (typeof mod.default === "function") {
    try {
      swe = new mod.default();
    } catch {
      swe = await mod.default();
    }
  } else if (typeof mod.SwissEph === "function") {
    swe = new mod.SwissEph();
  } else if (mod.default && typeof mod.default === "object") {
    swe = mod.default;
  } else {
    swe = mod;
  }

  if (typeof swe.initSwissEph === "function") {
    await swe.initSwissEph();
  } else if (typeof swe.init === "function") {
    await swe.init();
  }
  return swe;
}

function sidModeConst(swe, mode) {
  const m = String(mode || "lahiri").toLowerCase();
  if (m === "raman") return pickConst(swe, ["SE_SIDM_RAMAN", "SIDM_RAMAN"], 3);
  if (m === "kp") return pickConst(swe, ["SE_SIDM_KRISHNAMURTI", "SIDM_KRISHNAMURTI"], 5);
  if (m === "fagan_bradley") return pickConst(swe, ["SE_SIDM_FAGAN_BRADLEY", "SIDM_FAGAN_BRADLEY"], 0);
  return pickConst(swe, ["SE_SIDM_LAHIRI", "SIDM_LAHIRI"], 1);
}

function extractCalcResult(raw) {
  // Handle common Emscripten / JS wrapper return shapes:
  //   Float64Array / Array: [lon, lat, dist, speedLon, ...]
  //   Object: { longitude, longitudeSpeed, data: [...] }
  if (Array.isArray(raw) || ArrayBuffer.isView(raw)) {
    return { lon: Number(raw[0]), lat: Number(raw[1] ?? 0), speed: Number(raw[3] ?? 0) };
  }
  if (raw && typeof raw === "object") {
    if (Array.isArray(raw.data) || ArrayBuffer.isView(raw.data)) {
      return { lon: Number(raw.data[0]), lat: Number(raw.data[1] ?? 0), speed: Number(raw.data[3] ?? 0) };
    }
    const lon = raw.longitude ?? raw.lon ?? raw.xx?.[0];
    const lat = raw.latitude ?? raw.lat ?? raw.xx?.[1] ?? 0;
    const speed = raw.longitudeSpeed ?? raw.speed ?? raw.xx?.[3] ?? 0;
    if (lon !== undefined) {
      return { lon: Number(lon), lat: Number(lat), speed: Number(speed) };
    }
  }
  throw new Error(`Unexpected calc_ut return shape: ${JSON.stringify(raw)}`);
}

function extractHouses(raw, ayanDeg) {
  // Support swe_houses(jd, lat, lon, hsys) returning { ascmc: [...], cusps: [...] }
  // or { ascendant, mc } or flat array.
  let ascTrop = null;
  let mcTrop = null;
  if (raw && typeof raw === "object") {
    if (raw.ascmc && raw.ascmc.length >= 2) {
      ascTrop = Number(raw.ascmc[0]);
      mcTrop = Number(raw.ascmc[1]);
    } else if (raw.ascendant !== undefined) {
      ascTrop = Number(raw.ascendant);
      mcTrop = Number(raw.mc ?? raw.midheaven ?? 0);
    } else if (raw.asc !== undefined) {
      ascTrop = Number(raw.asc);
      mcTrop = Number(raw.mc ?? 0);
    }
  }
  if (ascTrop === null || Number.isNaN(ascTrop)) {
    throw new Error(`Unexpected houses() return shape: ${JSON.stringify(raw)}`);
  }
  const ascSid = norm360(ascTrop - ayanDeg);
  const mcSid = norm360(mcTrop - ayanDeg);
  return {
    longitude: ascSid,
    tropical_longitude: norm360(ascTrop),
    sign_index: Math.floor(ascSid / 30.0) % 12,
    degree_in_sign: ascSid % 30.0,
    mc_longitude: mcSid,
    mc_tropical: norm360(mcTrop),
  };
}

function computeEpoch(swe, jdUt, ayanMode, trueNode, lat, lon, includeAsc) {
  const setSidMode = pickFn(swe, ["set_sid_mode", "swe_set_sid_mode", "setSidMode"]);
  const calcUt = pickFn(swe, ["calc_ut", "swe_calc_ut", "calcUt"]);
  const getAyanUt = pickFn(swe, ["get_ayanamsa_ut", "swe_get_ayanamsa_ut", "getAyanamsaUt", "get_ayanamsa"]);
  const housesFn = pickFn(swe, ["houses", "swe_houses", "houses_ex", "swe_houses_ex"]);

  if (!calcUt || !getAyanUt) {
    throw new Error(
      `Required Swiss Ephemeris methods not found on swisseph-wasm instance. Available: ${listMethods(swe).join(", ")}`
    );
  }

  if (setSidMode) {
    setSidMode(sidModeConst(swe, ayanMode), 0, 0);
  }

  const FLG_SWIEPH = pickConst(swe, ["SEFLG_SWIEPH"], 2);
  const FLG_MOSEPH = pickConst(swe, ["SEFLG_MOSEPH"], 4);
  const FLG_SPEED = pickConst(swe, ["SEFLG_SPEED"], 256);
  const FLG_SIDEREAL = pickConst(swe, ["SEFLG_SIDEREAL"], 65536);

  const ayan = norm360(Number(getAyanUt(jdUt)));
  const planetIds = {
    Sun: pickConst(swe, ["SE_SUN"], 0),
    Moon: pickConst(swe, ["SE_MOON"], 1),
    Mercury: pickConst(swe, ["SE_MERCURY"], 2),
    Venus: pickConst(swe, ["SE_VENUS"], 3),
    Mars: pickConst(swe, ["SE_MARS"], 4),
    Jupiter: pickConst(swe, ["SE_JUPITER"], 5),
    Saturn: pickConst(swe, ["SE_SATURN"], 6),
    Rahu: trueNode
      ? pickConst(swe, ["SE_TRUE_NODE"], 11)
      : pickConst(swe, ["SE_MEAN_NODE"], 10),
  };

  // Prefer Swiss Ephemeris files (SEFLG_SWIEPH), fallback to Moshier built into Swiss Ephemeris (SEFLG_MOSEPH)
  let epheFlagName = "SEFLG_SWIEPH";
  const calcBody = (pid) => {
    const flagsTrop = FLG_SWIEPH | FLG_SPEED;
    const flagsSid = (setSidMode ? (FLG_SWIEPH | FLG_SPEED | FLG_SIDEREAL) : flagsTrop);
    try {
      const rTrop = extractCalcResult(calcUt(jdUt, pid, flagsTrop));
      const rSid = setSidMode
        ? extractCalcResult(calcUt(jdUt, pid, flagsSid))
        : { lon: norm360(rTrop.lon - ayan), speed: rTrop.speed };
      return { trop: norm360(rTrop.lon), sid: norm360(rSid.lon), lat: rSid.lat ?? rTrop.lat ?? 0, speed: rSid.speed };
    } catch {
      epheFlagName = "SEFLG_MOSEPH";
      const flagsMTrop = FLG_MOSEPH | FLG_SPEED;
      const flagsMSid = (setSidMode ? (FLG_MOSEPH | FLG_SPEED | FLG_SIDEREAL) : flagsMTrop);
      const rTrop = extractCalcResult(calcUt(jdUt, pid, flagsMTrop));
      const rSid = setSidMode
        ? extractCalcResult(calcUt(jdUt, pid, flagsMSid))
        : { lon: norm360(rTrop.lon - ayan), speed: rTrop.speed };
      return { trop: norm360(rTrop.lon), sid: norm360(rSid.lon), lat: rSid.lat ?? rTrop.lat ?? 0, speed: rSid.speed };
    }
  };

  const planets = {};
  for (const name of ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu"]) {
    const { trop, sid, lat: latDeg, speed } = calcBody(planetIds[name]);
    planets[name] = {
      longitude: sid,
      tropical_longitude: trop,
      latitude: Number(latDeg ?? 0),
      sign_index: Math.floor(sid / 30.0) % 12,
      degree_in_sign: sid % 30.0,
      speed,
      retrograde: (name === "Sun" || name === "Moon") ? false : (name === "Rahu" && !trueNode ? true : (speed < 0)),
    };
  }
  const keSid = norm360(planets.Rahu.longitude + 180.0);
  const keTrop = norm360(planets.Rahu.tropical_longitude + 180.0);
  planets.Ketu = {
    longitude: keSid,
    tropical_longitude: keTrop,
    latitude: 0,
    sign_index: Math.floor(keSid / 30.0) % 12,
    degree_in_sign: keSid % 30.0,
    speed: planets.Rahu.speed,
    retrograde: planets.Rahu.retrograde,
  };

  let ascendant = null;
  if (includeAsc && lat !== undefined && lon !== undefined && housesFn) {
    // Whole-sign house system ('W') or Placidus ('P'); Asc & MC are identical across all house systems
    const rawH = housesFn(jdUt, Number(lat), Number(lon), "W");
    ascendant = extractHouses(rawH, ayan);
  }

  return { ayanamsa: ayan, planets, ascendant, ephe_flags_used: epheFlagName };
}

async function readStdin() {
  const chunks = [];
  for await (const ch of process.stdin) chunks.push(ch);
  return Buffer.concat(chunks).toString("utf-8").trim();
}

async function main() {
  const args = process.argv.slice(2);
  const pkgVersion = getInstalledVersion();
  let swe = null;
  try {
    swe = await loadSwissEph();

    if (args.includes("--check")) {
      console.log(JSON.stringify({
        ok: true,
        backend: "swisseph_wasm",
        package_version: pkgVersion,
        methods_count: listMethods(swe).length,
        has_calc_ut: Boolean(pickFn(swe, ["calc_ut", "swe_calc_ut", "calcUt"])),
        has_ayanamsa: Boolean(pickFn(swe, ["get_ayanamsa_ut", "swe_get_ayanamsa_ut", "getAyanamsaUt", "get_ayanamsa"])),
        has_houses: Boolean(pickFn(swe, ["houses", "swe_houses", "houses_ex", "swe_houses_ex"])),
      }));
      return;
    }

    if (args.includes("--worker")) {
      const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
      for await (const line of rl) {
        const trimmed = line.trim();
        if (!trimmed) continue;
        try {
          const req = JSON.parse(trimmed);
          const mainOut = computeEpoch(
            swe,
            Number(req.jd_ut),
            req.ayanamsa || "lahiri",
            Boolean(req.true_node),
            req.lat,
            req.lon,
            Boolean(req.include_asc)
          );
          const extras = [];
          if (Array.isArray(req.extra_jds)) {
            for (const ejd of req.extra_jds) {
              extras.push(computeEpoch(swe, Number(ejd), req.ayanamsa || "lahiri", Boolean(req.true_node), req.lat, req.lon, false));
            }
          }
          process.stdout.write(JSON.stringify({
            ok: true,
            backend: "swisseph_wasm",
            package_version: pkgVersion,
            ...mainOut,
            extras,
          }) + "\n");
        } catch (reqErr) {
          process.stdout.write(JSON.stringify({
            ok: false,
            backend: "swisseph_wasm",
            package_version: pkgVersion,
            error: reqErr?.message || String(reqErr),
          }) + "\n");
        }
      }
      return;
    }

    let req;
    if (args.includes("--self-test")) {
      // Dishant Loriya: 1999-12-18 12:45:00 IST (07:15:00 UT), Morbi (22.81731N, 70.8377E)
      req = {
        jd_ut: 2451530.8020833335,
        lat: 22.81731,
        lon: 70.8377,
        ayanamsa: "lahiri",
        true_node: false,
        include_asc: true,
        extra_jds: [],
      };
    } else {
      const rawIn = await readStdin();
      if (!rawIn) throw new Error("Empty stdin JSON payload.");
      req = JSON.parse(rawIn);
    }

    const mainOut = computeEpoch(
      swe,
      Number(req.jd_ut),
      req.ayanamsa || "lahiri",
      Boolean(req.true_node),
      req.lat,
      req.lon,
      Boolean(req.include_asc)
    );
    const extras = [];
    if (Array.isArray(req.extra_jds)) {
      for (const ejd of req.extra_jds) {
        extras.push(computeEpoch(swe, Number(ejd), req.ayanamsa || "lahiri", Boolean(req.true_node), req.lat, req.lon, false));
      }
    }

    console.log(JSON.stringify({
      ok: true,
      backend: "swisseph_wasm",
      package_version: pkgVersion,
      ...mainOut,
      extras,
    }));
  } catch (err) {
    console.log(JSON.stringify({
      ok: false,
      backend: "swisseph_wasm",
      package_version: pkgVersion,
      error: err?.message || String(err),
      available_methods: swe ? listMethods(swe).slice(0, 80) : [],
    }));
    process.exitCode = 1;
  } finally {
    if (swe && typeof swe.close === "function") {
      try { swe.close(); } catch { /* ignore */ }
    }
  }
}

main();
