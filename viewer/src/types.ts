export interface EnuRect {
  west_m: number;
  south_m: number;
  east_m: number;
  north_m: number;
}

export interface OrthoEntry {
  pilot_slug: string;
  year: number;
  filename: string;
  url: string;
  width_px: number;
  height_px: number;
  tiles_fetched: number;
  tiles_expected: number;
  zoom: number;
  bounds_wgs84: {
    west: number;
    south: number;
    east: number;
    north: number;
  };
  enu_rect: EnuRect;
  license_tier: string;
  license_note: string;
}

export interface EraPreset {
  year: number;
  label: string;
  ortho: number;
}

export interface FrustumSpec {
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

export interface PilotManifest {
  pilot_slug: string;
  r2_subdir: string;
  label: string;
  center_wgs84: [number, number];
  origin_h_ellipsoid_m: number;
  origin_navd88_ft: number;
  tileset_url: string;
  geojson_url: string;
  mesh_count: number;
  total_glb_bytes: number;
  loc_pd_sanborn_count: number;
  orthos: OrthoEntry[];
  era_presets: EraPreset[];
  sample_frustum: FrustumSpec;
}

export interface NaraCitation {
  naid: string;
  title: string;
  license_tier: string;
  url: string;
}

export interface PilotsManifest {
  pilots: PilotManifest[];
  nara_citations: NaraCitation[];
}

export interface TileExtras {
  building_uid: string;
  condition_state: string;
  edtf_raw: string;
  valid_from_iso: string;
  valid_to_iso: string;
  pg_daterange_half_open: string;
  epistemic_tier: number;
  surface_epistemic_tiers?: Record<string, number>;
  license_tier: string;
  export_allowed_public_tiles: boolean;
  height_m?: number;
  narrative?: string;
  bbl?: string;
  bin?: string;
  block?: string;
  address?: string;
  bldgclass?: string;
  year_built?: number;
  stories?: number | null;
  evidence_refs?: string[];
  is_curated_historical?: boolean;
  is_showcase_block?: boolean;
}
