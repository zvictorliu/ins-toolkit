#!/usr/bin/env python3
"""Rotate a single 3D vector from command line.

Simple utility to rotate a vector given on the command line.
"""

from __future__ import annotations

import argparse
from ins_toolkit.utils.rotation_utils import apply_rotation_to_vector


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Rotate a 3D vector given on the command line",
    )
    parser.add_argument(
        "vector",
        type=float,
        nargs=3,
        help="Vector to rotate (X Y Z)",
    )
    parser.add_argument(
        "--angle",
        type=float,
        nargs=3,
        default=[0.0, 0.0, 0.0],
        metavar=("X", "Y", "Z"),
        help="Rotation angles around X, Y, Z axes in degrees (default: 0 0 0)",
    )
    parser.add_argument(
        "--order",
        type=str,
        default="ZYX",
        help="Rotation order (default: ZYX)",
    )
    parser.add_argument(
        "--precision",
        type=int,
        default=6,
        help="Number of decimal places to display (default: 6)",
    )

    # Add epilog separately to avoid argparse formatting issues
    parser.epilog = """
Examples:
  # Rotate vector (1, 0, 0) by 90 degrees around Z axis
  python rotate_vector.py 1 0 0 --angle 0 0 90

  # Rotate vector by custom angles and order
  python rotate_vector.py 1 2 3 --angle 45 30 60 --order XYZ
    """

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    rotated = apply_rotation_to_vector(
        args.vector,
        args.angle[0],
        args.angle[1],
        args.angle[2],
        args.order,
    )

    print(f"Input vector:     [{args.vector[0]:.{args.precision}f}, {args.vector[1]:.{args.precision}f}, {args.vector[2]:.{args.precision}f}]")
    print(f"Rotation:         {args.angle[0]}° X, {args.angle[1]}° Y, {args.angle[2]}° Z (order: {args.order})")
    print(f"Rotated vector:   [{rotated[0]:.{args.precision}f}, {rotated[1]:.{args.precision}f}, {rotated[2]:.{args.precision}f}]")


if __name__ == "__main__":
    main()
