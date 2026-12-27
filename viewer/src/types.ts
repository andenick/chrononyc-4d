export interface OrthoManifest {
  pilot_slug: string;
  year: number;
  filename: string;
  width_px: number;
  height_px: number;
  tiles_fetched: number;
  tiles_expected: number;
  zoom: number;
  bounds_wgs84: { west: number; east: number; north: number; south: number };
  enu_rect: { west_m: number; east_m: number; south_m: number; north_m: number };
  url: string;
  license_tier: string;
  license_note: string;
}

export interface EraPreset {
  year: number;
  label: string;
  ortho: number;
}

export interface SampleFrustum {
  id: string;
  label: string;
  license_tier: string;
  year: number;
  pos_enu_xyz: [number, number, number];
  target_enu_xyz: [number, number, number];
  fov_deg: number;
  aspect: number;
  principal_point_shift_xy: [number, number];
}

export interface DetailReadinessSummary {
  total: number;
  pct_t1_t2_facade: number;
  pct_c1_c2_color: number;
  pct_lod25_or_lod3: number;
}

export interface PilotManifest {
  pilot_slug: string;
  r2_subdir: string;
  label: string;
  center_wgs84: [number, number];
  origin_h_ellipsoid_m: number;
  origin_navd88_ft: number;
  tileset_url: string;
  geojson_url: string;
  trees_url?: string;
  terrain_meta_url?: string;
  maps_manifest_url?: string;
  ornaments_url?: string;
  streetlights_url?: string;
  mesh_count: number;
  total_glb_bytes: number;
  loc_pd_sanborn_count: number;
  detail_readiness?: DetailReadinessSummary;
  orthos: OrthoManifest[];
  era_presets: EraPreset[];
  sample_frustum: SampleFrustum;
}

export interface PilotsManifest {
  pilots: PilotManifest[];
  nara_citations: Array<{ naid: string; title: string; license_tier: string; url: string }>;
}

export interface TileExtras {
  building_uid: string;
  display_name?: string;
  condition_state: string;
  typology?: string;
  structure_category?: string;
  allow_shader_windows?: boolean;
  fenestration_style?: number;
  floor_to_floor_m?: number;
  bay_spacing_m?: number;
  primary_material_id?: string;
  base_material_id?: string;
  accent_material_id?: string;
  roof_material_id?: string;
  architect_name?: string | null;
  architectural_style?: string | null;
  lpc_landmark_id?: string | null;
  historic_district?: string | null;
  evidence_sources?: string[];
  policy_version?: string;
  policy_compliant?: boolean;
  lod_target?: string;
  material_id?: string;
  color_epistemic_tier?: number;
  edtf_raw: string;
  valid_from_iso: string;
  valid_to_iso: string;
  pg_daterange_half_open: string;
  epistemic_tier: number;
  surface_epistemic_tiers?: Record<string, number>;
  license_tier: string;
  export_allowed_public_tiles: boolean;
  height_m: number;
  narrative?: string;
  bbl?: string;
  bin?: string;
  block?: string;
  address?: string;
  bldgclass?: string;
  year_built?: number;
  stories?: number | null;
  has_hero_geometry?: boolean;
  is_curated_historical?: boolean;
  is_showcase_block?: boolean;
}

export interface HistoricalSnapshot {
  snapshot_id: string;
  pilot_slug: string;
  date: string;
  iso_datetime: string;
  year: number;
  doy: number;
  solar_hour: number;
  label: string;
  title: string;
  weather: {
    obs_date: string;
    tmax_c: number | null;
    tmin_c: number | null;
    prcp_mm: number;
    snow_mm: number;
    snwd_observed_mm: number | null;
    snwd_effective_mm: number;
    snwd_is_synthesized: boolean;
    gdd_base10c_cum_ytd: number;
  } | null;
}

export interface WeatherRollup {
  station_id: string;
  station_name: string;
  total_days: number;
  coverage_start: string;
  coverage_end: string;
  snapshots: HistoricalSnapshot[];
  days: Record<string, [number | null, number | null, number, number | null, number | null, number, number | null]>;
}

export interface WeatherState {
  isoDate: string;
  coverage: { start: string; end: string } | null;
  tmaxC: number | null;
  tminC: number | null;
  prcpMm: number | null;
  snowMm: number | null;
  snwdEffMm: number | null;
  snwdSynthesized: boolean;
  gdd10Cum: number | null;
  snowCover: number;
  rainWetness: number;
  coalHaze: number;
  solarAzimuthDeg: number;
  solarElevationDeg: number;
  lampEraLabel: string;
  lampColorHex: string;
  lampKelvin: number;
  nightFactor: number;
  isBlackout: boolean;
}
