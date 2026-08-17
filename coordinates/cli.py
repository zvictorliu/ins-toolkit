#!/usr/bin/env python3
"""Command-line interface for INS Toolkit coordinate transformations.

Usage:
    ins-coord xyz2blh <X> <Y> <Z> [--rad]
    ins-coord blh2xyz <B> <L> <H> [--rad]
"""

from __future__ import annotations

import argparse
import sys

from .transforms import ecef_to_wgs84, wgs84_to_ecef


def cmd_xyz2blh(args: argparse.Namespace) -> None:
    """Convert ECEF XYZ to WGS84 BLH (latitude, longitude, height)."""
    deg = not args.rad
    lat, lon, alt = ecef_to_wgs84(args.x, args.y, args.z, deg=deg)

    unit = "deg" if deg else "rad"
    print(f"B (lat, {unit}): {lat:.9f}")
    print(f"L (lon, {unit}): {lon:.9f}")
    print(f"H (height, m):   {alt:.4f}")


def cmd_blh2xyz(args: argparse.Namespace) -> None:
    """Convert WGS84 BLH (latitude, longitude, height) to ECEF XYZ."""
    deg = not args.rad
    x, y, z = wgs84_to_ecef(args.b, args.l, args.h, deg=deg)

    print(f"X (m): {x:.4f}")
    print(f"Y (m): {y:.4f}")
    print(f"Z (m): {z:.4f}")


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        prog="ins-coord",
        description="INS Toolkit coordinate transformation utilities",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert ECEF XYZ to WGS84 BLH (lat/lon in degrees)
  ins-coord xyz2blh -2148744.0 4426641.0 4044655.0

  # Convert WGS84 BLH to ECEF XYZ
  ins-coord blh2xyz 31.2304 121.4737 10.0

  # Use radians instead of degrees for latitude/longitude
  ins-coord xyz2blh -2148744.0 4426641.0 4044655.0 --rad
        """,
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    xyz2blh_parser = subparsers.add_parser(
        "xyz2blh",
        help="Convert ECEF XYZ to WGS84 BLH (latitude, longitude, height)",
    )
    xyz2blh_parser.add_argument("x", type=float, help="ECEF X coordinate (meters)")
    xyz2blh_parser.add_argument("y", type=float, help="ECEF Y coordinate (meters)")
    xyz2blh_parser.add_argument("z", type=float, help="ECEF Z coordinate (meters)")
    xyz2blh_parser.add_argument(
        "--rad",
        action="store_true",
        help="Output latitude/longitude in radians (default: degrees)",
    )
    xyz2blh_parser.set_defaults(func=cmd_xyz2blh)

    blh2xyz_parser = subparsers.add_parser(
        "blh2xyz",
        help="Convert WGS84 BLH (latitude, longitude, height) to ECEF XYZ",
    )
    blh2xyz_parser.add_argument("b", type=float, help="Geodetic latitude (degrees, unless --rad)")
    blh2xyz_parser.add_argument("l", type=float, help="Geodetic longitude (degrees, unless --rad)")
    blh2xyz_parser.add_argument("h", type=float, help="Height above WGS84 ellipsoid (meters)")
    blh2xyz_parser.add_argument(
        "--rad",
        action="store_true",
        help="Input latitude/longitude in radians (default: degrees)",
    )
    blh2xyz_parser.set_defaults(func=cmd_blh2xyz)

    return parser.parse_args()


def main() -> None:
    """Main entry point."""
    args = parse_args()

    try:
        args.func(args)
    except Exception as e:
        print(f"✗ Error: {e}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
