/**
 * Inspects the exact runtime API exported by the installed `swisseph-wasm` package.
 * Run after `npm install`:
 *   npm run inspect:swisseph
 */
import * as mod from "swisseph-wasm";

async function main() {
  const topKeys = Object.keys(mod);
  console.log("=== swisseph-wasm top-level exports ===");
  console.log(topKeys);

  const candidates = [];
  if (typeof mod.default === "function") candidates.push(["default", mod.default]);
  if (typeof mod.SwissEph === "function") candidates.push(["SwissEph", mod.SwissEph]);
  if (mod.default && typeof mod.default === "object") {
    console.log("default export object keys:", Object.keys(mod.default));
  }

  for (const [label, Fn] of candidates) {
    console.log(`\n--- Inspecting ${label} (${Fn.prototype ? "class/fn" : "fn"}) ---`);
    try {
      let inst;
      try {
        inst = new Fn();
      } catch {
        inst = await Fn();
      }
      if (inst && typeof inst.initSwissEph === "function") {
        await inst.initSwissEph();
      } else if (inst && typeof inst.init === "function") {
        await inst.init();
      }
      const ownKeys = inst ? Object.keys(inst) : [];
      const proto = inst ? Object.getPrototypeOf(inst) : null;
      const protoKeys = proto ? Object.getOwnPropertyNames(proto).filter((k) => k !== "constructor") : [];
      const interesting = [...new Set([...ownKeys, ...protoKeys])].filter((k) =>
        /calc|house|ayan|sid|jul|node|sun|moon|flag|init|close|free|version|se_|SE/i.test(k)
      );
      console.log("Own keys count:", ownKeys.length, "| Proto methods count:", protoKeys.length);
      console.log("Relevant keys/methods:", interesting.sort());
      if (inst && typeof inst.close === "function") inst.close();
      break;
    } catch (err) {
      console.log(`Could not initialize ${label}:`, err?.message || err);
    }
  }
}

main().catch((err) => {
  console.error("Inspect failed:", err);
  process.exit(1);
});
