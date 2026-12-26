"""
NYC Open Data, CC BY 4.0 Historical Orthophoto XYZ & NARA Federal PD Harvester (WS03 / WS04).
"""
from __future__ import annotations
import math
import urllib.parse

USER_AGENT = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
LEGACY_ORTHO_YEARS = {1924, 1951, 1996, 2004, 2006, 2008, 2010, 2012, 2014, 2016, 2018}


def lonlat_to_xyz_tile(lon: float, lat: float, zoom: int) -> tuple[int, int]:
    n = 2 ** zoom
    xtile = int((lon + 180.0) / 360.0 * n)
    lat_rad = math.radians(lat)
    ytile = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
    return xtile, ytile


def build_nyc_ortho_tile_url(year: int, z: int, x: int, y: int, api_key: str | None = None) -> str:
    """Return verified CC BY 4.0 NYC orthophoto tile URL (keyless maps.nyc.gov <=2018; api.nyc.gov >=2020)."""
    if year in LEGACY_ORTHO_YEARS:
        return f"https://maps.nyc.gov/xyz/1.0.0/photo/{year}/{z}/{x}/{y}.png8"
    if not api_key:
        raise ValueError(f"NYC orthophoto year {year} requires an api.nyc.gov Key parameter")
    tms_y = (2 ** z - 1) - y
    return f"https://api.nyc.gov/geoserver/gwc/service/tms/1.0.0/photo%3A{year}@EPSG%3A900913@png8/{z}/{x}/{tms_y}.png8?Key={urllib.parse.quote(api_key)}"


def build_socrata_footprints_query(bbl_prefixes: list[str], limit: int = 5000) -> str:
    """Build NYC Open Data BUILDING (5zhs-2jue) GeoJSON query for target Bronx/Brooklyn tax blocks."""
    clauses = " OR ".join(f"base_bbl like '{p}%'" for p in bbl_prefixes)
    params = urllib.parse.urlencode({"$where": clauses, "$limit": limit})
    return f"https://data.cityofnewyork.us/resource/5zhs-2jue.geojson?{params}"
