"""Affine registration of z18 OTI mosaics to NYC Planimetric Curbs (5xvt-8cbk)."""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

GCP_FILE = Path(__file__).resolve().parents[2] / "data/curated/aerial_gcps.json"


def control_transform(slug: str, year: int, bounds: dict[str, float]):
    """Fit destination→source for inverse sampling. Validate on held-out corners."""
    if year not in (1924, 1951):
        raise ValueError("Only the two archival OTI layers have measured controls")
    controls = json.loads(GCP_FILE.read_text())[slug]
    source = np.array([row[f"px_{year}"] for row in controls], dtype=float)
    lon, lat = np.array([row["wgs84"] for row in controls]).T
    # Match the north-up WGS84 rectangle used by MapLayerEngine and its splatmap.
    target = 1024 * np.column_stack((
        (lon - bounds["west"]) / (bounds["east"] - bounds["west"]),
        (bounds["north"] - lat) / (bounds["north"] - bounds["south"]),
    ))
    design = np.column_stack((target, np.ones(len(target))))
    fit, _, rank, _ = np.linalg.lstsq(design, source, rcond=None)
    if rank != 3 or len(target) < 6 or not np.isfinite(fit).all():
        raise ValueError("Invalid curb control geometry")
    # Leave-one-out residuals for ordinary least squares.
    leverage = np.diag(design @ np.linalg.pinv(design))
    residual = (source - design @ fit) / (1 - leverage[:, None])
    metres_per_pixel = 111050 * (bounds["north"] - bounds["south"]) / 1024

    def rmse(delta):
        return float(np.sqrt(np.mean(np.sum(delta**2, axis=1))) * metres_per_pixel)

    before, after = rmse(source - target), rmse(residual)
    if not after < before or np.linalg.det(fit[:2]) <= 0:
        raise ValueError(f"Rejected {slug} {year} registration ({before=} {after=})")
    return fit.T, {
        "method": "affine", "reference": "NYC Planimetric Curbs 5xvt-8cbk",
        "control_count": len(target), "raw_rmse_m": round(before, 2),
        "leave_one_out_rmse_m": round(after, 2), "inverse_affine_px": fit.T.round(7).tolist(),
    }


def register_aerial(image: Image.Image, slug: str, year: int, bounds: dict[str, float]):
    if image.size != (1024, 1024):
        raise ValueError("Expected a 1024px z18 OTI mosaic")
    matrix, stats = control_transform(slug, year, bounds)
    aligned = cv2.warpAffine(np.asarray(image), matrix, image.size,
                             flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                             borderMode=cv2.BORDER_REPLICATE)
    return Image.fromarray(aligned), stats
