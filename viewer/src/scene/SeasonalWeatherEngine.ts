import * as THREE from "three";
import type { HistoricalSnapshot, PilotManifest, WeatherRollup, WeatherState } from "../types";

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

export function doyToMonthDay(year: number, doy: number): { month: number; day: number; iso: string } {
  const dt = new Date(Date.UTC(year, 0, 1));
  dt.setUTCDate(Math.max(1, Math.min(365, Math.round(doy))));
  const month = dt.getUTCMonth() + 1;
  const day = dt.getUTCDate();
  const iso = `${year}-${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
  return { month, day, iso };
}

/**
 * Simplified NOAA Solar Position Ephemeris for NYC (~40.75N, -73.93W).
 * Returns solar azimuth (0=N, 90=E, 180=S, 270=W) and elevation (degrees).
 */
export function computeSolarPosition(
  latDeg: number,
  lonDeg: number,
  doy: number,
  localHour: number,
): { azimuthDeg: number; elevationDeg: number; dir: THREE.Vector3 } {
  const gamma = ((2 * Math.PI) / 365) * (doy - 1 + (localHour - 12) / 24);
  const eqTime = 229.18 * (0.000075 + 0.001868 * Math.cos(gamma) - 0.032077 * Math.sin(gamma) - 0.014615 * Math.cos(2 * gamma) - 0.040849 * Math.sin(2 * gamma));
  const decl = 0.006918 - 0.399912 * Math.cos(gamma) + 0.070257 * Math.sin(gamma) - 0.006758 * Math.cos(2 * gamma) + 0.000907 * Math.sin(2 * gamma);
  // EST standard meridian -75 deg
  const tst = localHour * 60 + eqTime + 4 * (lonDeg - -75.0);
  const haRad = (((tst / 4) - 180) * Math.PI) / 180;
  const latRad = (latDeg * Math.PI) / 180;

  const sinElev = Math.sin(latRad) * Math.sin(decl) + Math.cos(latRad) * Math.cos(decl) * Math.cos(haRad);
  const elevRad = Math.asin(Math.max(-1, Math.min(1, sinElev)));
  const cosAz = (Math.sin(decl) - Math.sin(latRad) * Math.sin(elevRad)) / (Math.cos(latRad) * Math.cos(elevRad) + 1e-6);
  let azDeg = (Math.acos(Math.max(-1, Math.min(1, cosAz))) * 180) / Math.PI;
  if (Math.sin(haRad) > 0) azDeg = 360 - azDeg;

  const elevDeg = (elevRad * 180) / Math.PI;
  const azRad = (azDeg * Math.PI) / 180;
  // Three.js Y-up (X=East, Y=Up, Z=-North)
  const dir = new THREE.Vector3(
    Math.cos(elevRad) * Math.sin(azRad),
    Math.sin(elevRad),
    -Math.cos(elevRad) * Math.cos(azRad),
  ).normalize();

  return { azimuthDeg: Math.round(azDeg * 10) / 10, elevationDeg: Math.round(elevDeg * 10) / 10, dir };
}

/**
 * Sprint 9: 4D Weather Spine (NOAA USW00094728 gzip), Hydrography Freeze/Plumes,
 * Winter Chimney Steam & 6-Era NYC Street Lighting (incl. 1977-07-13 21:36 Blackout).
 */
export class SeasonalWeatherEngine {
  private group = new THREE.Group();
  private rollup: WeatherRollup | null = null;
  private lampPoles: THREE.InstancedMesh | null = null;
  private lampGlobes: THREE.InstancedMesh | null = null;
  private lampGlowMat: THREE.MeshBasicMaterial | null = null;
  private steamMesh: THREE.InstancedMesh | null = null;
  private steamMat: THREE.MeshBasicMaterial | null = null;
  private fountainPlume: THREE.Mesh | null = null;
  private waterSheet: THREE.Mesh | null = null;
  private dummy = new THREE.Object3D();

  constructor(parent: THREE.Scene) {
    parent.add(this.group);
  }

  async loadWeatherRollup(url = "./data/usw00094728_daily_1869_2026.json.gz"): Promise<HistoricalSnapshot[]> {
    const res = await fetch(url);
    if (!res.ok) {
      throw new Error(`Weather rollup HTTP ${res.status} for ${url}`);
    }
    const buf = new Uint8Array(await res.arrayBuffer());
    const isGzip = buf.length >= 2 && buf[0] === 0x1f && buf[1] === 0x8b;
    let jsonText: string;
    if (isGzip && typeof DecompressionStream !== "undefined") {
      const ds = new DecompressionStream("gzip");
      const stream = new Blob([buf]).stream().pipeThrough(ds);
      jsonText = await new Response(stream).text();
    } else {
      jsonText = new TextDecoder("utf-8").decode(buf);
    }
    this.rollup = JSON.parse(jsonText) as WeatherRollup;
    return this.rollup.snapshots ?? [];
  }

  getSnapshots(): HistoricalSnapshot[] {
    return this.rollup?.snapshots ?? [];
  }

  private clearSceneProps(): void {
    for (const obj of [this.lampPoles, this.lampGlobes, this.steamMesh, this.fountainPlume, this.waterSheet]) {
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
    this.fountainPlume = null;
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
        this.group.add(this.lampPoles, this.lampGlobes);
      }
    }

    // Hydrography basin water/ice plane + Bailey Fountain seasonal plume
    if (manifest.pilot_slug === "eastern_pkwy") {
      // Mount Prospect Reservoir basin (1856-1940) aligned with LoD3 hero centroid
      const wg = new THREE.PlaneGeometry(68, 52);
      wg.rotateX(-Math.PI / 2);
      const wm = new THREE.MeshStandardMaterial({ color: 0x214a60, roughness: 0.14, metalness: 0.35, transparent: true, opacity: 0.88 });
      this.waterSheet = new THREE.Mesh(wg, wm);
      this.waterSheet.position.set(105.7, 3.2, 172.1);
      this.group.add(this.waterSheet);

      // Bailey Fountain plume (Apr-Oct active, dry/winterized Nov-Mar) just north of Soldiers' & Sailors' Arch
      const fg = new THREE.ConeGeometry(2.8, 7.5, 10);
      fg.translate(0, 3.75, 0);
      const fm = new THREE.MeshBasicMaterial({ color: 0xe0f2fe, transparent: true, opacity: 0.62 });
      this.fountainPlume = new THREE.Mesh(fg, fm);
      this.fountainPlume.position.set(-131, 0.3, -102);
      this.group.add(this.fountainPlume);
    } else {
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
    const tmaxC = row?.[0] ?? (month <= 2 || month === 12 ? 3.5 : month >= 6 && month <= 8 ? 28.0 : 16.0);
    const tminC = row?.[1] ?? tmaxC - 7.5;
    const prcpMm = row?.[2] ?? 0.0;
    const snowMm = row?.[3] ?? 0.0;
    const snwdEffMm = row?.[4] ?? 0.0;
    const snwdSynthesized = row ? row[5] === 1 : false;
    const gdd10Cum = row?.[6] ?? Math.max(0, (doy - 95) * 9.5);

    const snowCover = Math.max(0, Math.min(1, snwdEffMm / 120.0));
    const rainWetness = Math.max(0, Math.min(1, prcpMm >= 1.0 ? 0.55 + prcpMm * 0.08 : prcpMm * 0.2));
    const coalHaze = (year < 1962 && (month <= 3 || month >= 11)) ? 0.38 : 0.08;

    const solar = computeSolarPosition(lat, lon, doy, solarHour);
    const nightFactor = Math.max(0, Math.min(1, (-solar.elevationDeg + 4.0) / 14.0));
    const isBlackout = iso === "1977-07-13" && solarHour >= 21.58;

    const lampEra = LAMP_ERAS.find((e) => year >= e.start && year <= e.end) ?? LAMP_ERAS[LAMP_ERAS.length - 1];
    if (this.lampGlowMat && this.lampGlobes) {
      this.lampGlowMat.color.set(lampEra.hex);
      this.lampGlobes.visible = nightFactor > 0.12 && !isBlackout;
      this.lampGlowMat.opacity = Math.min(0.96, nightFactor * lampEra.intensity);
    }

    // Hydrography freeze/thaw & fountain seasonality
    if (this.waterSheet) {
      const exists = pilotSlug === "eastern_pkwy" ? year >= 1856 && year <= 1940 : year >= 1888;
      this.waterSheet.visible = exists;
      const wmat = this.waterSheet.material as THREE.MeshStandardMaterial;
      const frozen = tminC <= -2.0;
      wmat.color.set(frozen ? 0xcbd5e1 : 0x214a60);
      wmat.roughness = frozen ? 0.65 : 0.14;
    }
    if (this.fountainPlume) {
      this.fountainPlume.visible = year >= 1932 && month >= 4 && month <= 10 && tminC > 1.0;
    }

    // Winter chimney steam plumes (< 4C)
    if (this.steamMesh) {
      const showSteam = (month <= 3 || month >= 11) && tminC <= 4.0 && !isBlackout;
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
