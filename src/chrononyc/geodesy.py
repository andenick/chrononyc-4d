"""Validated vertical datum conversion for the New York pilot origins."""
import math

from pyproj import Transformer
from pyproj.exceptions import ProjError


def origin_ellipsoid_m(lon: float, lat: float, navd88_ft: float) -> float:
    """Convert NAVD88 US survey feet to ellipsoid meters with NOAA GEOID18."""
    if not all(math.isfinite(value) for value in (lon, lat, navd88_ft)):
        raise ValueError("Pilot origin coordinates and height must be finite")
    try:
        planar = Transformer.from_crs("EPSG:4326", "EPSG:2263", always_xy=True)
        vertical = Transformer.from_crs("EPSG:2263+6360", "EPSG:4979",
                                        always_xy=True, allow_ballpark=False)
        x, y = planar.transform(lon, lat, errcheck=True)
        _, _, height = vertical.transform(x, y, navd88_ft, errcheck=True)
        definition = vertical.get_last_used_operation().definition
    except (ProjError, AttributeError) as exc:
        raise RuntimeError("GEOID18 conversion unavailable. Check PROJ and us_noaa_g2018u0.tif.") from exc
    # A unit-only fallback would displace New York pilot tiles by about 31 m.
    if not math.isfinite(height) or "us_noaa_g2018u0.tif" not in definition:
        raise RuntimeError("Cannot verify NOAA GEOID18 grid for this pilot origin.")
    # Both NYC pilots have a GEOID18 separation near -31 meters. Reject
    # a misconfigured grid even if PROJ returned the expected grid name.
    if not -33 < height - navd88_ft * (1200 / 3937) < -29:
        raise RuntimeError("Unexpected NOAA GEOID18 separation for an NYC pilot.")
    return height
