import * as THREE from "three";
import type { HistoricalSnapshot, PilotManifest, WeatherRollup, WeatherState } from "../types";
import { doyToMonthDay, computeSolarPosition, isJulyBlackout } from "./SolarClock";
export { doyToMonthDay, computeSolarPosition };

// Generated from the raw station flags by scripts/qa_r1h_weather.py. The legacy
// packed rows discarded NOAA quality flags. Use ONLY with this decoded payload.
const STATION_PAYLOAD_SHA256 = "4c8fe2d665edea243417c02849833a6053f43ade82f08edb3b18d2c0c96a693b";
function maskedDays(ranges: string) {
  const days = new Set<string>();
  const dayMs = (ymd: string) => Date.UTC(+ymd.slice(0, 4), +ymd.slice(4, 6) - 1, +ymd.slice(6));
  for (const range of ranges.trim().split(/\s+/)) {
    const [start, end = start] = range.split("-").map(dayMs);
    for (let ms = start; ms <= end; ms += 86400000) days.add(new Date(ms).toISOString().slice(0, 10));
  }
  return days;
}
const temperatureMask = maskedDays(`
18690502-18690508 18690622 18690714 18700130-18700131 18700220-18700221 18700415-18700416
18700609-18700610 18701118-18701119 18701228-18701229 18710107-18710108 18710426-18710427
18720225-18720226 18731113-18731114 18741230-18741231 18750131-18750201 18750406-18750407
18760522-18760523 18761014-18761015 18770906-18770907 18771105-18771106 18790125-18790126
18791215-18791216 18800323-18800324 18810325-18810326 18811004-18811005 18811109-18811110
18940625-18940626 18940923 18941005 18950304-18950305 18970207 19001108-19001109 19030917-19030918
19410311-19410312 19500118-19500119 19510207-19510208 19511212-19511213
`);
const snowfallMask = maskedDays(`
18770316-18770317 18801231 18821129-18821130 18900302-18900303 18910303-18910304 18920317-18920318
18920414-18920415 18921129-18921130 18930105-18930106 18930109-18930110 18930217-18930218
18930221-18930222 18930224 18931208-18931209 18940126-18940127 18940212-18940215 18940225-18940226
18941226-18941227 18950108-18950109 18950118-18950119 18950128-18950129 18950207-18950208
18950315-18950316 18951208-18951209 18960203-18960204 18960311-18960312 18960315-18960316
18960323-18960324 18961215-18961216 18961222-18961223 18971220-18971221 18980109-18980110 18981029
18981129-18981130 18990207-18990208 18990212-18990213 19010130-19010131 19010203-19010204
19011203-19011204 19020108-19020109 19020129-19020130 19030216-19030217 19040214-19040215 19040306
19040314-19040315 19041212-19041213 19050205-19050206 19060208-19060209 19070129-19070130
19070204-19070205 19080123-19080124 19080205-19080206 19081212 19081222-19081223 19090113-19090114
19091212-19091213 19100211-19100212 19101206-19101207 19110203-19110204 19110206-19110207
19110214-19110215 19120201-19120203 19120205-19120227 19120229-19120303 19120307-19120311
19120313-19120320 19120322 19120324-19120331 19140731 19170327 19320331 19370614 19571111 19860217
20010123
`);
const depthMask = maskedDays(`
19320331 19860216-19860217 20010122-20010123
`);

// The verified JSON has one ordered row per day. Recompute degree days from
// usable pairs so a flagged high cannot alter foliage through the rest of a year.
function screenStation(rollup: WeatherRollup): void {
  let year = "", heat = 0, uncertainPack = false;
  for (const iso in rollup.days) {
    const row = rollup.days[iso];
    if (year !== iso.slice(0, 4)) {
      year = iso.slice(0, 4);
      heat = 0;
    }
    if (temperatureMask.has(iso)) row[0] = row[1] = null;
    if (row[0] === null || row[1] === null) row[6] = null;
    else {
      heat += Math.max(0, (row[0] + row[1]) / 2 - 10);
      row[6] = Math.round(heat * 10) / 10;
    }
    if (snowfallMask.has(iso)) row[3] = null;
    // Quarantine a suspect seed or model input until a new depth anchor
    // or modeled melt-out. Zero depth conflates missing, trace and zero.
    if (!row[5] || !row[4]) uncertainPack = depthMask.has(iso);
    else if (row[3] === null || row[6] === null) uncertainPack = true;
    if (uncertainPack || row[4] === 0) row[4] = null;
  }
}

interface LampAnchor {
  x: number;
  y: number;
  z: number;
}

interface LampEra {
  start: number;
  end: number;
  label: string;
  kelvin: number;
  hex: string;
  intensity: number;
}

const LAMP_ERAS: LampEra[] = [
  { start: 1850, end: 1894, label: "Gas Mantle (Welsbach)", kelvin: 2100, hex: "#f59e0b", intensity: 0.55 },
  { start: 1895, end: 1913, label: "Carbon Arc Mast", kelvin: 4500, hex: "#dbeafe", intensity: 0.95 },
  { start: 1914, end: 1953, label: "Incandescent Tungsten", kelvin: 2700, hex: "#fde68a", intensity: 0.85 },
  { start: 1954, end: 1973, label: "Mercury Vapor", kelvin: 4100, hex: "#bae6fd", intensity: 1.05 },
  { start: 1974, end: 2013, label: "High-Pressure Sodium (HPS)", kelvin: 2100, hex: "#fb923c", intensity: 1.25 },
  { start: 2014, end: 2030, label: "NYC DOT Warm LED", kelvin: 3000, hex: "#fef3c7", intensity: 1.15 },
];

/**
 * Sprint 9: 4D Weather Spine (NOAA USW00094728 gzip), Hydrography Freeze/Plumes,
 * Winter Chimney Steam & 6-Era NYC Street Lighting (incl. 1977-07-13 21:36 Blackout).
 */
export class SeasonalWeatherEngine {
  private group = new THREE.Group();
  private rollup: WeatherRollup | null = null;
  showIllustrations=false;
  get lampCount(){return this.lampPoles?.visible ? this.lampPoles.count : 0}

  private lampPoles: THREE.InstancedMesh | null = null;
  private lampGlobes: THREE.InstancedMesh | null = null;
  private lampGlowMat: THREE.MeshBasicMaterial | null = null;
  private steamMesh: THREE.InstancedMesh | null = null;
  private steamMat: THREE.MeshBasicMaterial | null = null;
  private waterSheet: THREE.Mesh | null = null;
  private dummy = new THREE.Object3D();

  constructor(parent: THREE.Scene) {
    parent.add(this.group);
  }

  async loadWeatherRollup(url = "./data/usw00094728_daily_1869_2026.json.gz"): Promise<HistoricalSnapshot[]> {
    // Weather is optional. Never retain the previous station on failure.
    this.rollup = null;
    try {
      const res = await fetch(url);
      if (!res.ok) return [];
      const bytes = new Uint8Array(await res.arrayBuffer());
      // Some hosts decode Content-Encoding before delivery.
      const plain = bytes[0] === 0x1f && bytes[1] === 0x8b
        ? await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()
        : bytes.buffer;
      const digest = new Uint8Array(await crypto.subtle.digest("SHA-256", plain));
      if (Array.from(digest, b => b.toString(16).padStart(2, "0")).join("") !== STATION_PAYLOAD_SHA256) return [];
      const station = JSON.parse(new TextDecoder().decode(plain)) as WeatherRollup;
      screenStation(station);
      // Keep archived timestamps. Qualify event, reservoir and precipitation
      // claims in the viewer. See docs/program/R1H_PILOTS.md and R1H_WEATHER.md.
      for (const snap of station.snapshots) {
        if (snap.date === "1924-06-15") {
          snap.label = "1924-06-15 Summer";
          snap.title = "Summer day in Brooklyn. Reservoir geometry withheld.";
        } else if (snap.date === "1941-02-01") {
          snap.label = "1941-02-01 Library inspection";
          snap.title = "Central Library public inspection. Limited service began February 3. Central Park snow depth was 51 mm.";
        } else if (snap.date === "1996-10-20") {
          snap.label = "1996-10-20 Precipitation";
          snap.title = "Central Park recorded 3.8 mm of precipitation for the day.";
        }
      }
      this.rollup = station;
      return station.snapshots;
    } catch {
      return [];
    }
  }

  getSnapshots(): HistoricalSnapshot[] {
    return this.rollup?.snapshots ?? [];
  }

  private clearSceneProps(): void {
    for (const obj of [this.lampPoles, this.lampGlobes, this.steamMesh, this.waterSheet]) {
      if (!obj) continue;
      this.group.remove(obj);
      obj.geometry.dispose();
      (obj.material as THREE.Material).dispose();
    }
    this.lampPoles = null;
    this.lampGlobes = null;
    this.lampGlowMat = null;
    this.steamMesh = null;
    this.steamMat = null;
    this.waterSheet = null;
  }

  async loadPilotProps(manifest: PilotManifest): Promise<void> {
    this.clearSceneProps();
    if (manifest.streetlights_url) {
      const res = await fetch(manifest.streetlights_url);
      if (res.ok) {
        const lamps = (await res.json()) as LampAnchor[];
        const pg = new THREE.CylinderGeometry(0.12, 0.2, 7.6, 6);
        pg.translate(0, 3.8, 0);
        const pm = new THREE.MeshStandardMaterial({ color: 0x26292e, roughness: 0.5, metalness: 0.7 });
        this.lampPoles = new THREE.InstancedMesh(pg, pm, lamps.length);

        const gg = new THREE.SphereGeometry(0.65, 8, 8);
        gg.translate(0, 7.8, 0);
        this.lampGlowMat = new THREE.MeshBasicMaterial({ color: 0xfb923c, transparent: true, opacity: 0.9 });
        this.lampGlobes = new THREE.InstancedMesh(gg, this.lampGlowMat, lamps.length);

        lamps.forEach((l, i) => {
          this.dummy.position.set(l.x, l.y, l.z);
          this.dummy.rotation.set(0, 0, 0);
          this.dummy.scale.set(1, 1, 1);
          this.dummy.updateMatrix();
          this.lampPoles!.setMatrixAt(i, this.dummy.matrix);
          this.lampGlobes!.setMatrixAt(i, this.dummy.matrix);
        });
        this.lampPoles.instanceMatrix.needsUpdate = true;
        this.lampGlobes.instanceMatrix.needsUpdate = true;
        this.lampPoles.visible=this.lampGlobes.visible=false;
        this.group.add(this.lampPoles, this.lampGlobes);
      }
    }

    // Brooklyn water, ice and fountain effects share the disputed proxy
    // coordinates. Suppress the entire dependency chain during the hold.
    if (manifest.pilot_slug === "charlotte_st") {
      // Crotona Indian Lake (1888-2026)
      const wg = new THREE.PlaneGeometry(78, 92);
      wg.rotateX(-Math.PI / 2);
      const wm = new THREE.MeshStandardMaterial({ color: 0x1e4656, roughness: 0.16, metalness: 0.30, transparent: true, opacity: 0.85 });
      this.waterSheet = new THREE.Mesh(wg, wm);
      this.waterSheet.position.set(-80, 0.22, -250);
      this.group.add(this.waterSheet);
    }

    // Winter chimney steam puffs
    const sg = new THREE.SphereGeometry(1.4, 7, 7);
    this.steamMat = new THREE.MeshBasicMaterial({ color: 0xe2e8f0, transparent: true, opacity: 0.36 });
    this.steamMesh = new THREE.InstancedMesh(sg, this.steamMat, 32);
    this.steamMesh.count = 0;
    this.group.add(this.steamMesh);
  }

  evaluate(
    year: number,
    doy: number,
    solarHour: number,
    lat: number,
    lon: number,
    pilotSlug: string,
    chimneyAnchors: Array<{ x: number; y: number; z: number }>,
  ): WeatherState {
    const { month, iso } = doyToMonthDay(year, doy);
    const row = this.rollup?.days[iso];
    const tmaxC = row?.[0] ?? null;
    const tminC = row?.[1] ?? null;
    const prcpMm = row?.[2] ?? null;
    const snowMm = row?.[3] ?? null;
    const snwdEffMm = row?.[4] ?? null;
    const snwdSynthesized = snwdEffMm !== null && row?.[5] === 1;
    const gdd10Cum = row?.[6] ?? null;

    const snowCover = Math.min(1, (snwdEffMm ?? 0) / 120);
    // PRCP includes solid precipitation. Illustrate possible wetness only
    // on above-freezing days without measurable snowfall or positive depth.
    const rainWetness = prcpMm !== null && tminC !== null && tminC > 0
        && snowMm === 0 && !snowCover
      ? Math.min(1, prcpMm >= 1 ? 0.55 + prcpMm * 0.08 : prcpMm * 0.2)
      : 0;
    const coalHaze = (year < 1962 && (month <= 3 || month >= 11)) ? 0.38 : 0.08;

    const solar = computeSolarPosition(lat, lon, doy, solarHour, year);
    const nightFactor = Math.max(0, Math.min(1, (-solar.elevationDeg + 4.0) / 14.0));
    const isBlackout = isJulyBlackout(year, doy, solarHour, lon);

    const lampEra = LAMP_ERAS.find((e) => year >= e.start && year <= e.end) ?? LAMP_ERAS[LAMP_ERAS.length - 1];
    if(this.lampPoles)this.lampPoles.visible=this.showIllustrations;
    if (this.lampGlowMat && this.lampGlobes) {
      this.lampGlowMat.color.set(lampEra.hex);
      this.lampGlobes.visible = this.showIllustrations && nightFactor > 0.12 && !isBlackout;
      this.lampGlowMat.opacity = Math.min(0.96, nightFactor * lampEra.intensity);
    }

    // Hydrography freeze/thaw & fountain seasonality
    if (this.waterSheet) {
      const exists = pilotSlug === "charlotte_st" && year >= 1888;
      this.waterSheet.visible = exists;
      const wmat = this.waterSheet.material as THREE.MeshStandardMaterial;
      const frozen = tminC !== null && tminC <= -2.0;
      wmat.color.set(frozen ? 0xcbd5e1 : 0x214a60);
      wmat.roughness = frozen ? 0.65 : 0.14;
    }
    // Winter chimney steam plumes (< 4C)
    if (this.steamMesh) {
      const showSteam = (month <= 3 || month >= 11) && tminC !== null && tminC <= 4.0 && !isBlackout;
      if (showSteam && chimneyAnchors.length > 0) {
        const count = Math.min(32, chimneyAnchors.length);
        for (let i = 0; i < count; i++) {
          const c = chimneyAnchors[i];
          this.dummy.position.set(c.x + 0.8, c.y + 1.1, c.z);
          this.dummy.scale.set(1.1, 1.8, 1.1);
          this.dummy.updateMatrix();
          this.steamMesh.setMatrixAt(i, this.dummy.matrix);
        }
        this.steamMesh.count = count;
        this.steamMesh.instanceMatrix.needsUpdate = true;
      } else {
        this.steamMesh.count = 0;
      }
    }

    return {
      isoDate: iso,
      coverage: this.rollup ? { start: this.rollup.coverage_start, end: this.rollup.coverage_end } : null,
      tmaxC,
      tminC,
      prcpMm,
      snowMm,
      snwdEffMm,
      snwdSynthesized,
      gdd10Cum,
      snowCover,
      rainWetness,
      coalHaze,
      solarAzimuthDeg: solar.azimuthDeg,
      solarElevationDeg: solar.elevationDeg,
      lampEraLabel: isBlackout ? "BLACKOUT (21:36 EDT)" : lampEra.label,
      lampColorHex: isBlackout ? "#1e293b" : lampEra.hex,
      lampKelvin: isBlackout ? 0 : lampEra.kelvin,
      nightFactor,
      isBlackout,
    };
  }

  dispose(): void {
    this.clearSceneProps();
  }
}
