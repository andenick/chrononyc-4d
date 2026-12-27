// Offline behavior replay. Use the actual TypeScript engine and THREE scene without starting Chromium.
const { createRequire } = require("node:module");
const fs = require("node:fs");
const path = require("node:path");
const { gunzipSync } = require("node:zlib");
const { deepStrictEqual, ok } = require("node:assert/strict");
const viewer = createRequire(path.resolve(__dirname, "../viewer/package.json"));
const ts = viewer("typescript");
require.extensions[".ts"] = (mod, filename) => mod._compile(ts.transpileModule(
  fs.readFileSync(filename, "utf8"),
  { compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS } }
).outputText, filename);
const THREE = viewer("three");
const { SeasonalWeatherEngine } = viewer("./src/scene/SeasonalWeatherEngine.ts");
const { updateWeatherBadge } = viewer("./src/ui/ChronoClockControls.ts");
const gzip = fs.readFileSync(viewer.resolve("./public/data/usw00094728_daily_1869_2026.json.gz"));
const plain = gunzipSync(gzip);
const scene = new THREE.Scene();
const engine = new SeasonalWeatherEngine(scene);
const url = "https://weather.invalid/local";
const cases = [];
let failed = 0;
const check = (test, condition, evidence) => {
  cases.push({ test, passed: !!condition, evidence });
  if (!condition) failed++;
};
const load = async (data, status = 200) => {
  global.fetch = async target => {
    deepStrictEqual(target, url);
    return new Response(data, {status});
  };
  return engine.loadWeatherRollup(url);
};

function sample(iso, hour = 12) {
  const date = new Date(iso);
  const year = date.getUTCFullYear();
  const doy = 1 + (date.getTime() - Date.UTC(year, 0, 1)) / 86400000;
  const s = engine.evaluate(year, doy, hour, 40.83, -73.89, "charlotte_st", [{x: 0,y: 12,z: 0}]);
  const hud = {}, details = {};
  updateWeatherBadge(hud, s, details);
  const children = scene.children[0].children;
  const steam = children.find(o => o.isInstancedMesh).count;
  const ice = children.find(o => o.geometry.type === "PlaneGeometry").material.roughness > .5;
  const { tminC, tmaxC, prcpMm, snowMm, snwdEffMm, gdd10Cum, snowCover, rainWetness, isBlackout } = s;
  return { iso, tminC, tmaxC, prcpMm, snowMm, snwdEffMm, gdd10Cum, snowCover, rainWetness,
    isBlackout, steam, ice, badge: hud.textContent, details: details.textContent };
}
const missing = r => [r.tminC,r.tmaxC,r.prcpMm,r.snowMm,r.snwdEffMm,r.gdd10Cum].every(x => x === null)
  && !r.snowCover && !r.rainWetness && !r.steam && !r.ice && !r.badge.includes("°C")
  && /unavailable|no data/i.test(r.badge);

async function run() {
  const snapshots = await load(gzip);
  ok(snapshots.length === 6);
  check("Preset evidence qualifications", snapshots[1].label.endsWith("Summer") &&
    snapshots[5].label.endsWith("Precipitation"), snapshots.map(s => s.label));
  const library = snapshots.find(s => s.date === "1941-02-01");
  check("Library public inspection and station scope", library.label === "1941-02-01 Library inspection"
    && library.title.includes("public inspection") && library.title.includes("Limited service began February 3")
    && library.title.includes("Central Park snow depth was 51 mm") && !/opening/i.test(library.title),
    { label: library.label, title: library.title });
  await engine.loadPilotProps({pilot_slug: "charlotte_st"});
  const cold = sample("1941-02-01");
  check("Library inspection · measured depth", cold.tminC === -6.1 && cold.tmaxC === 2.2
    && cold.snwdEffMm === 51 && cold.snowCover === .425 && !cold.rainWetness
    && cold.ice && cold.steam === 1 && /depth 51 mm/i.test(cold.badge), cold);
  const future = sample("2026-12-17");
  check("After cutoff · no residual ice or steam", missing(future), future);
  deepStrictEqual(sample(cold.iso), cold);
  const blizzard = sample("1888-03-13", 9);
  check("Synthesized depth distinguished", blizzard.snwdEffMm === 330 && blizzard.snowMm === 76
    && /estimat/i.test(blizzard.badge) && blizzard.snowCover === 1, blizzard);
  const warm = sample("1996-10-20", 15.5);
  check("Warm · precip is a daily total", warm.prcpMm === 3.8 && warm.rainWetness > 0 && !warm.ice
    && !warm.steam && !warm.snowCover && /precip/i.test(warm.badge) && !/rain/i.test(warm.badge), warm);
  const before = sample("1856-01-01");
  check("Before coverage · no lingering wetness", missing(before), before);
  deepStrictEqual(sample(warm.iso, 15.5), warm);
  const gap = sample("1869-05-02");
  check("Missing temperature with independent PRCP", gap.tminC === null && gap.tmaxC === null
    && gap.prcpMm === 17.8 && !gap.rainWetness && !gap.badge.includes("°C"), gap);
  const bad = sample("1897-02-07");
  check("Flagged daily range withheld", bad.tminC === null && !bad.rainWetness && !bad.steam && !bad.ice, bad);
  const rejected = sample("2001-01-23");
  check("Flagged positive snow depth withheld", rejected.snwdEffMm === null && !rejected.snowCover, rejected);
  const withheld = sample("1875-02-03");
  check("Suspect model seed excluded on later date", withheld.snwdEffMm === null
    && !withheld.snowCover && withheld.tmaxC === 11.1, withheld);
  const mixed = sample("1888-03-12");
  check("Mixed precipitation does not assert rain", mixed.prcpMm === 36.8 && mixed.snowMm === 419
    && mixed.snwdEffMm === 254 && !mixed.rainWetness && !/rain/i.test(mixed.badge), mixed);
  const questionable = sample("1937-06-14");
  check("Quality-flagged positive summer snowfall withheld", questionable.snowMm === null &&
    !questionable.rainWetness && /unavailable/i.test(questionable.details), questionable);
  const blackout = sample("1977-07-13", 1235/60);
  check("Blackout lighting separate from weather", blackout.isBlackout && blackout.tmaxC === 33.9
    && /blackout/i.test(blackout.badge) && !blackout.rainWetness, blackout);
  const last = sample("2026-12-16");
  check("Coverage includes final daily row", last.tminC === 2.8 && last.prcpMm === 2.8
    && /1869-01-01/.test(last.details) && /2026-12-16/.test(last.details), last);
  const end = sample("2026-12-31");
  check("Year end has no data", missing(end), end);
  const totals = { dates: 0, missingTemperature: 0, missingSnowfall: 0,
    snowfall: 0, observedDepth: 0, modelDepth: 0, wet: 0 };
  for (const [iso, raw] of Object.entries(JSON.parse(plain).days)) {
    const row = sample(iso);
    totals.dates++;
    totals.missingTemperature += Number(row.tminC === null);
    totals.missingSnowfall += Number(row.snowMm === null);
    totals.snowfall += Number(row.snowMm > 0);
    totals.observedDepth += Number(row.snwdEffMm > 0 && !raw[5]);
    totals.modelDepth += Number(row.snwdEffMm > 0 && raw[5] === 1);
    totals.wet += Number(row.rainWetness > 0);
    ok(row.badge.startsWith(iso) && !/undefined|NaN|null/.test(row.badge), iso);
    ok((row.tminC === null) === (row.tmaxC === null), iso);
    if (row.tminC === null) ok(!row.ice && !row.steam && !row.rainWetness && row.gdd10Cum === null, iso);
    if (row.rainWetness) ok(!row.snowCover && row.snowMm === 0 && row.tminC > 0 && row.prcpMm > 0, iso);
    if (row.snwdEffMm > 0) ok(/estimated/i.test(row.badge) === Boolean(raw[5]), iso);
    if (row.tminC !== null) ok(row.tminC <= row.tmaxC, iso);
  }
  check("All station dates screened", totals.dates === 57693 && totals.missingTemperature === 74
    && totals.missingSnowfall === 178 && totals.snowfall === 2151 && totals.observedDepth === 2638
    && totals.modelDepth === 1575 && totals.wet === 15315, totals);
  for (const [name, bytes, status] of [["HTTP failure","missing",503], ["Truncated gzip",gzip.subarray(0, 20),200],
      ["Wrong station",plain.toString().replace("USW00094728","USW00094729"),200],
      ["Altered day",plain.toString().replace('"1941-02-01":[2.2','"1941-02-01":[9.2'),200]]) {
    const snapshots = await load(bytes, status);
    const unavailable = sample(cold.iso);
    check(name, !snapshots.length && missing(unavailable) && /unavailable/i.test(unavailable.details), unavailable);
    ok((await load(plain)).length === 6);
    deepStrictEqual(sample(cold.iso), cold);
  }
  engine.dispose();
}
run().catch(error => { failed++; console.error(error); }).finally(() => {
  console.log(JSON.stringify({failed, cases}, null, 2));
  process.exitCode = failed ? 1 : 0;
});
