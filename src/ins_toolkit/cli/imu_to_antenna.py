#!/usr/bin/env python3
"""Convert IMU position to antenna phase center position.

Reads standard format files containing position and attitude data, applies lever arm
transformations and rotations to convert from IMU position to antenna phase center position.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Sequence

from conversion.standard import StandardFormat, STANDARD_HEADER, is_standard_format


def rotation_matrix(
    x_deg: float, y_deg: float, z_deg: float, order: str = "ZYX"
) -> list[list[float]]:
    """Return rotation matrix for rotations in specified order (degrees).

    Args:
        x_deg: Rotation around X axis in degrees
        y_deg: Rotation around Y axis in degrees
        z_deg: Rotation around Z axis in degrees
        order: Rotation order, e.g., 'XYZ', 'ZYX', 'ZXY', etc.

    Returns:
        3x3 rotation matrix
    """
    rx = math.radians(x_deg)
    ry = math.radians(y_deg)
    rz = math.radians(z_deg)

    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)

    rx_mat = [
        [1.0, 0.0, 0.0],
        [0.0, cx, sx],
        [0.0, -sx, cx],
    ]
    ry_mat = [
        [cy, 0.0, -sy],
        [0.0, 1.0, 0.0],
        [sy, 0.0, cy],
    ]
    rz_mat = [
        [cz, sz, 0.0],
        [-sz, cz, 0.0],
        [0.0, 0.0, 1.0],
    ]

    order = order.upper()
    matrices = {"X": rx_mat, "Y": ry_mat, "Z": rz_mat}

    result = None
    for axis in reversed(order):
        if result is None:
            result = matrices[axis]
        else:
            result = matrix_multiply(result, matrices[axis])

    return result


def matrix_multiply(a: Sequence[Sequence[float]], b: Sequence[Sequence[float]]) -> list[list[float]]:
    """Multiply two 3x3 matrices."""
    result = [[0.0] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            result[i][j] = sum(a[i][k] * b[k][j] for k in range(3))
    return result


def rotate_vector(matrix: Sequence[Sequence[float]], vector: Sequence[float]) -> list[float]:
    """Rotate a vector by a 3x3 matrix."""
    return [sum(matrix[row][col] * vector[col] for col in range(3)) for row in range(3)]


def apply_lever_arm(
    position: list[float],
    lever_arm: list[float],
    nav_to_body_matrix: Sequence[Sequence[float]],
    body_to_sensor_matrix: Sequence[Sequence[float]],
) -> list[float]:
    """Apply lever arm transformation.

    Args:
        position: [lat, lon, height] in radians and meters
        lever_arm: [x, y, z] lever arm vector in sensor frame (meters)
        nav_to_body_matrix: Rotation matrix from navigation to body frame
        body_to_sensor_matrix: Rotation matrix from body to sensor frame

    Returns:
        New position [lat, lon, height] with lever arm applied
    """
    # Convert lever arm to navigation frame
    # lever_arm is in sensor frame, convert to body frame first
    sensor_to_body_matrix = [
        [body_to_sensor_matrix[0][0], body_to_sensor_matrix[1][0], body_to_sensor_matrix[2][0]],
        [body_to_sensor_matrix[0][1], body_to_sensor_matrix[1][1], body_to_sensor_matrix[2][1]],
        [body_to_sensor_matrix[0][2], body_to_sensor_matrix[1][2], body_to_sensor_matrix[2][2]],
    ]

    lever_arm_in_body = rotate_vector(sensor_to_body_matrix, lever_arm)
    lever_arm_in_nav = rotate_vector(nav_to_body_matrix, lever_arm_in_body)

    # Apply lever arm offset (in navigation frame, east-north-up)
    # For small offsets, we can approximate:
    # North offset affects latitude: dlat = dn / R
    # East offset affects longitude: dlon = de / (R * cos(lat))
    # Up offset affects height: dh = du

    lat, lon, height = position
    R = 6378137.0  # Earth radius in meters (WGS84)

    dlat = math.radians(lever_arm_in_nav[1] / R)  # North offset
    dlon = math.radians(lever_arm_in_nav[0] / (R * math.cos(lat)))  # East offset
    dh = lever_arm_in_nav[2]  # Up offset

    return [lat + dlat, lon + dlon, height + dh]


def lat_lon_to_deg(lat: float, lon: float) -> tuple[float, float]:
    """Convert latitude/longitude in radians to degrees."""
    return math.degrees(lat), math.degrees(lon)




def process_file(
    src_path: Path,
    dst_path: Path,
    lever_arm: list[float],
    body_to_sensor_angles: list[float],
    body_to_sensor_order: str,
    nav_to_body_angles: list[float],
    nav_to_body_order: str,
) -> None:
    """Process standard format file and apply lever arm transformation."""

    # Create rotation matrices
    body_to_sensor_matrix = rotation_matrix(
        body_to_sensor_angles[0],
        body_to_sensor_angles[1],
        body_to_sensor_angles[2],
        body_to_sensor_order,
    )

    with src_path.open("r") as fh, dst_path.open("w") as dst:
        # Write standard header
        dst.write(STANDARD_HEADER + "\n")

        # Process data lines
        for line in fh:
            stripped = line.strip()
            if not stripped or stripped.startswith("%"):
                continue

            parts = stripped.split()
            if len(parts) < 13:
                continue

            try:
                week = int(parts[0])
                sow = float(parts[1])
                lat_deg = float(parts[2])
                lon_deg = float(parts[3])
                height = float(parts[4])
                q = int(parts[5])
                ns = int(parts[6])
                sde = float(parts[7])
                sdn = float(parts[8])
                sdu = float(parts[9])
                roll = float(parts[10])
                pitch = float(parts[11])
                heading = float(parts[12])
            except (ValueError, IndexError):
                continue

            # Convert to radians
            lat_rad = math.radians(lat_deg)
            lon_rad = math.radians(lon_deg)

            # Use attitude angles from file
            current_nav_to_body = nav_to_body_angles
            if current_nav_to_body == [0.0, 0.0, 0.0]:
                current_nav_to_body = [roll, pitch, heading]

            # Create nav_to_body matrix
            nav_to_body_matrix = rotation_matrix(
                current_nav_to_body[0],
                current_nav_to_body[1],
                current_nav_to_body[2],
                nav_to_body_order,
            )

            # Apply lever arm transformation
            new_position = apply_lever_arm(
                [lat_rad, lon_rad, height],
                lever_arm,
                nav_to_body_matrix,
                body_to_sensor_matrix,
            )

            new_lat_deg, new_lon_deg = lat_lon_to_deg(new_position[0], new_position[1])
            new_height = new_position[2]

            # Create StandardFormat and write output
            record = StandardFormat(
                week=week,
                gpstime=sow,
                latitude=new_lat_deg,
                longitude=new_lon_deg,
                height=new_height,
                q=q,
                ns=ns,
                sde=sde,
                sdn=sdn,
                sdu=sdu,
                roll=roll,
                pitch=pitch,
                heading=heading,
            )
            dst.write(record.to_string() + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert IMU position to antenna phase center position using lever arm transformation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic conversion with default lever arm
  python imu_to_antenna.py input.pos output.pos

  # Specify custom lever arm
  python imu_to_antenna.py input.pos output.pos --lever-arm -0.13 -0.12 0.34
        """,
    )
    parser.add_argument("input", type=Path, help="Input standard format file")
    parser.add_argument("output", type=Path, nargs="?", help="Output file (default: <input>_antenna)")
    parser.add_argument(
        "--lever-arm",
        type=float,
        nargs=3,
        default=[-0.130500, -0.122700, 0.337900],
        metavar=("X", "Y", "Z"),
        help="Lever arm vector in sensor frame (meters) - default: [-0.130500, -0.122700, 0.337900]",
    )
    parser.add_argument(
        "--body-sensor-angles",
        type=float,
        nargs=3,
        default=[-82.0, 90.0, 0.0],
        metavar=("X", "Y", "Z"),
        help="Body to sensor rotation angles in degrees (X, Y, Z) - default: [-82.0, 90.0, 0.0]",
    )
    parser.add_argument(
        "--body-sensor-order",
        type=str,
        default="ZXY",
        help="Rotation order for body to sensor (e.g., 'XYZ', 'ZYX', 'ZXY') - default: ZXY",
    )
    parser.add_argument(
        "--nav-body-angles",
        type=float,
        nargs=3,
        default=[0.0, 0.0, 0.0],
        metavar=("X", "Y", "Z"),
        help="Navigation to body rotation angles in degrees. If all zeros, uses file attitude angles - default: [0.0, 0.0, 0.0]",
    )
    parser.add_argument(
        "--nav-body-order",
        type=str,
        default="ZYX",
        help="Rotation order for navigation to body (e.g., 'XYZ', 'ZYX', 'ZXY') - default: ZYX",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if not args.input.exists():
        print(f"❌ Error: Input file not found: {args.input}", file=__import__("sys").stderr)
        raise SystemExit(1)

    if not is_standard_format(args.input):
        print(f"❌ Error: Input file is not in standard format: {args.input}", file=__import__("sys").stderr)
        raise SystemExit(1)

    # Auto-generate output path if not specified
    output_path = args.output
    if output_path is None:
        output_path = args.input.with_name(f"{args.input.stem}_antenna{args.input.suffix}")

    try:
        process_file(
            args.input,
            output_path,
            lever_arm=args.lever_arm,
            body_to_sensor_angles=args.body_sensor_angles,
            body_to_sensor_order=args.body_sensor_order,
            nav_to_body_angles=args.nav_body_angles,
            nav_to_body_order=args.nav_body_order,
        )
        print(f"✅ Converted {args.input} -> {output_path}")
    except Exception as e:
        print(f"❌ Error: {e}", file=__import__("sys").stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
