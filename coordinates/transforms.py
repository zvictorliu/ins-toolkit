"""Coordinate transformation functions built on top of pymap3d.

Provides thin, INS-Toolkit-friendly wrappers around pymap3d's ECEF/geodetic/ENU
conversions:

- ``ecef_to_wgs84``: ECEF (X, Y, Z) -> WGS84 geodetic (lat, lon, alt)
- ``wgs84_to_ecef``: WGS84 geodetic (lat, lon, alt) -> ECEF (X, Y, Z)
- ``wgs84_to_enu``:  WGS84 geodetic (lat, lon, alt) -> local ENU (e, n, u)
  relative to a given reference point
"""

from __future__ import annotations

import pymap3d as pm

__all__ = ["ecef_to_wgs84", "wgs84_to_ecef", "wgs84_to_enu"]


def ecef_to_wgs84(
    x: float,
    y: float,
    z: float,
    deg: bool = True,
) -> tuple[float, float, float]:
    """Convert ECEF coordinates to WGS84 geodetic coordinates.

    Args:
        x: ECEF X coordinate (meters)
        y: ECEF Y coordinate (meters)
        z: ECEF Z coordinate (meters)
        deg: If True, return latitude/longitude in degrees (default). If
            False, return them in radians.

    Returns:
        Tuple of (latitude, longitude, altitude) where altitude is the
        height above the WGS84 ellipsoid in meters.
    """
    lat, lon, alt = pm.ecef2geodetic(x, y, z, deg=deg)
    return lat, lon, alt


def wgs84_to_ecef(
    lat: float,
    lon: float,
    alt: float,
    deg: bool = True,
) -> tuple[float, float, float]:
    """Convert WGS84 geodetic coordinates to ECEF coordinates.

    Args:
        lat: Geodetic latitude
        lon: Geodetic longitude
        alt: Height above the WGS84 ellipsoid (meters)
        deg: If True, lat/lon are given in degrees (default). If False,
            they are given in radians.

    Returns:
        Tuple of (x, y, z) ECEF coordinates in meters.
    """
    x, y, z = pm.geodetic2ecef(lat, lon, alt, deg=deg)
    return x, y, z


def wgs84_to_enu(
    lat: float,
    lon: float,
    alt: float,
    lat0: float,
    lon0: float,
    alt0: float,
    deg: bool = True,
) -> tuple[float, float, float]:
    """Convert WGS84 geodetic coordinates to local ENU coordinates.

    Args:
        lat: Target geodetic latitude
        lon: Target geodetic longitude
        alt: Target height above the WGS84 ellipsoid (meters)
        lat0: Reference (origin) geodetic latitude
        lon0: Reference (origin) geodetic longitude
        alt0: Reference (origin) height above the WGS84 ellipsoid (meters)
        deg: If True, lat/lon are given in degrees (default). If False,
            they are given in radians.

    Returns:
        Tuple of (east, north, up) coordinates in meters, relative to the
        reference point (lat0, lon0, alt0).
    """
    e, n, u = pm.geodetic2enu(lat, lon, alt, lat0, lon0, alt0, deg=deg)
    return e, n, u
