// R1 spatial audit, research/r1/pilots. Keep contested records inspectable
// in the explicit comparison layer, off the ordinary pilot and minimap.
export const withheld = new Set([
  "bldg_bx_charlotte_1565_tenement_1924",
  "bldg_bx_charlotte_1565_ruin_1977",
  "bldg_bx_charlotte_1565_ranch_1985",
  "bldg_bk_mt_prospect_reservoir_1856",
  "bldg_bk_gap_mckim_columns_1901",
  "bldg_bk_gap_bailey_fountain_1932",
  "bldg_bx_b2965_2117970", // 1996 roof conflicts with 2024 outdoor courts
  "bldg_bx_b2977_2088011", // 1988 inventory vs 2003 NB permit 200680325
  "bldg_bk_b1183_3029669", // conflicting city addresses, separate plan only
  "bldg_bx_b2965_2127567", // source construction year missing, fallback 1940
]);
