/**
 * Browser-side example using `"swisseph-wasm": "^1.1.0"` with Vite / Next.js / Webpack
 * and sending precomputed Swiss Ephemeris longitudes to the Python backend (`POST /api/chart/external`).
 *
 * NOTE: Verify exact method names against your installed `swisseph-wasm@1.1.0` via:
 *   npm install && npm run inspect:swisseph
 */
import SwissEph from "swisseph-wasm";

export async function calculateChartWithBrowserSwissEph({
  name = "Dishant",
  gender = "M",
  date = "1999-12-18",
  time = "12:45:00",
  place = "Morbi, India",
  lat = 22.81731,
  lon = 70.8377,
  tzName = "Asia/Kolkata",
  ayanamsa = "lahiri",
  jdUt = 2451530.8020833335,
  apiBase = "http://127.0.0.1:8080",
}) {
  const swe = new SwissEph();
  if (typeof swe.initSwissEph === "function") await swe.initSwissEph();
  if (typeof swe.set_sid_mode === "function") swe.set_sid_mode(swe.SE_SIDM_LAHIRI ?? 1, 0, 0);

  const ayan = Number(swe.get_ayanamsa_ut(jdUt));
  const flgTrop = (swe.SEFLG_SWIEPH ?? 2) | (swe.SEFLG_SPEED ?? 256);
  const flgSid = flgTrop | (swe.SEFLG_SIDEREAL ?? 65536);

  const bodyIds = {
    Sun: swe.SE_SUN ?? 0,
    Moon: swe.SE_MOON ?? 1,
    Mars: swe.SE_MARS ?? 4,
    Mercury: swe.SE_MERCURY ?? 2,
    Jupiter: swe.SE_JUPITER ?? 5,
    Venus: swe.SE_VENUS ?? 3,
    Saturn: swe.SE_SATURN ?? 6,
    Rahu: swe.SE_MEAN_NODE ?? 10,
  };

  const planets = {};
  for (const [key, pid] of Object.entries(bodyIds)) {
    const trop = swe.calc_ut(jdUt, pid, flgTrop);
    const sid = swe.calc_ut(jdUt, pid, flgSid);
    planets[key] = {
      longitude: sid[0],
      tropical_longitude: trop[0],
      latitude: sid[1] ?? 0,
      speed: sid[3],
      retrograde: (key === "Sun" || key === "Moon") ? false : sid[3] < 0,
    };
  }
  planets.Ketu = {
    longitude: (planets.Rahu.longitude + 180) % 360,
    tropical_longitude: (planets.Rahu.tropical_longitude + 180) % 360,
    speed: planets.Rahu.speed,
    retrograde: planets.Rahu.retrograde,
  };

  const houses = swe.houses(jdUt, lat, lon, "W");
  const ascTrop = houses.ascmc[0];
  const mcTrop = houses.ascmc[1];

  const payload = {
    name, gender, date, time, place, lat, lon, tzName, ayanamsa,
    external_ephemeris: {
      source: "swisseph_wasm_browser",
      ayanamsa: ayan,
      planets,
      ascendant: {
        longitude: ((ascTrop - ayan) % 360 + 360) % 360,
        tropical_longitude: ascTrop,
        mc_longitude: ((mcTrop - ayan) % 360 + 360) % 360,
      },
    },
  };

  const resp = await fetch(`${apiBase}/api/chart/external`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return resp.json();
}
