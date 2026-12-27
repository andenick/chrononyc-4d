"""
Programmatic Three-Tier Licensing, Pretrained Weights & Anti-Defamation Firewall (WS09 / ADR-009).
"""
from __future__ import annotations
import re
from dataclasses import dataclass
from datetime import date

BLOCKED_NC_COMPONENTS = {
    "colormnet",
    "yyang181/colormnet",
    "superpoint",
    "perspectivefields",
    "efficientloftr_prl",
    "efficientloftr",
    "inria_3dgs",
    "inria 3dgs",
    "inria/3dgs",
    "graphdeco-inria/gaussian-splatting",
    "gaussian-splatting",
    "dust3r",
    "mast3r",
    "vggt",
    "splatt3r",
    "graphdeco_inria_3dgs",
    "2d_gaussian_splatting_inria",
    "citygaussian",
    "gaussiancity",
}

OFFICIAL_FIRE_CITATION_MARKERS = (
    "fdny fire marshal",
    "court indictment",
    "official conviction record",
)


@dataclass(frozen=True)
class FirewallDecision:
    tier: str  # "green" | "amber" | "red"
    export_allowed_public_tiles: bool
    reason: str


def evaluate_sanborn_sheet(pub_year: int, extraction_mode: str, as_of: date | None = None) -> FirewallDecision:
    """
    Evaluate US Sanborn copyright cutoff (95-year rule: <=1930 PD in 2026; <=1931 PD on 2027-01-01)
    and Feist Publications, Inc. v. Rural Telephone Service Co., 499 U.S. 340 (1991).
    extraction_mode: 'raster_redistribution' | 'feist_factual_vectors_only'
    """
    ref_date = as_of or date.today()
    pd_cutoff_year = ref_date.year - 96  # 2026 -> 1930; 2027 -> 1931

    if pub_year <= pd_cutoff_year:
        return FirewallDecision("green", True, f"Published {pub_year} <= {pd_cutoff_year} US public-domain cutoff")

    if extraction_mode == "feist_factual_vectors_only":
        return FirewallDecision(
            "green",
            True,
            f"Feist (499 U.S. 340) pure factual footprint/story vector extraction permitted from {pub_year} sheet (no raster copied)",
        )

    return FirewallDecision(
        "red",
        False,
        f"Post-{pd_cutoff_year} Sanborn raster redistribution blocked (>6,000 maps renewed 1950-1969)",
    )


def evaluate_asset_export(
    license_tier: str,
    ml_components_used: list[str],
    narrative_text: str = "",
) -> FirewallDecision:
    """Gate whether a reconstructed mesh, splat, or photo texture can enter public R2 tiles."""
    lowered_comps = {c.strip().lower().split("==", 1)[0] for c in ml_components_used}
    lowered_comps.update(c.rsplit("/", 1)[-1] for c in tuple(lowered_comps))
    tainted = lowered_comps & BLOCKED_NC_COMPONENTS
    if tainted:
        return FirewallDecision(
            "red",
            False,
            f"Blocked non-commercial/PRL ML dependency in pipeline: {sorted(tainted)}",
        )

    # Anti-defamation check: forbid inferred 'arson' labels without official FDNY/court citation
    if re.search(r"\barson\b", narrative_text, flags=re.IGNORECASE):
        low_text = narrative_text.lower()
        if not any(marker in low_text for marker in OFFICIAL_FIRE_CITATION_MARKERS):
            return FirewallDecision(
                "red",
                False,
                "Defamation guardrail: 'arson' attribution forbidden without explicit official FDNY Fire Marshal or court record citation",
            )

    if license_tier in ("public_domain_cc0", "open_gov_terms"):
        return FirewallDecision("green", True, f"Verified {license_tier} eligible for public R2 tiles")

    if license_tier in ("municipal_restricted", "unknown"):
        return FirewallDecision("amber", False, f"Held in Amber staging ({license_tier}) pending written DORIS/NC clearance")

    return FirewallDecision("red", False, f"Strict Red firewall ({license_tier}): citation link only")
