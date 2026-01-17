from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Sequence

from conversion.standard import IMU_STANDARD_HEADER
from utils.rotation_utils import rotation_matrix, matrix_multiply, rotate_vector


def process_file(
    src: Path,
    dst: Path,
    matrix: Sequence[Sequence[float]],
    columns: tuple[int, int, int, int, int, int],
    input_is_imr_format: bool = False,
) -> None:
    col_map = columns
    with src.open("r", encoding="utf-8") as fh, dst.open("w", encoding="utf-8") as out:
        header = fh.readline().rstrip("\n")
        if not header:
            raise ValueError("Input file missing header line")

        # Write standard IMU header
        out.write(IMU_STANDARD_HEADER + "\n")

        for line in fh:
            if not line.strip():
                continue
            parts = line.split()
            if len(parts) <= max(col_map):
                continue

            # Extract gyro and accel vectors based on column mapping
            gyro_vec = [float(parts[col_map[i]]) for i in range(3)]
            accel_vec = [float(parts[col_map[i]]) for i in range(3, 6)]

            # Apply rotation
            rotated_gyro = rotate_vector(matrix, gyro_vec)
            rotated_accel = rotate_vector(matrix, accel_vec)

            # Output standard IMU format: Tow Acc-X Acc-Y Acc-Z Gyro-X Gyro-Y Gyro-Z
            tow = parts[0]
            out.write(
                f"{tow}    "
                f"{rotated_accel[0]: .8f}    {rotated_accel[1]: .8f}    {rotated_accel[2]: .8f}    "
                f"{rotated_gyro[0]: .8f}    {rotated_gyro[1]: .8f}    {rotated_gyro[2]: .8f}\n"
            )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Apply rotation to IMU axes.")
    parser.add_argument("input", type=Path, help="Input text file")
    parser.add_argument("output", type=Path, nargs="?", help="Output text file (auto-generated for .imr. format)")
    parser.add_argument(
        "--angle",
        type=float,
        nargs=3,
        default=[-82.0, 90.0, 0.0],
        metavar=("X", "Y", "Z"),
        help="Rotation angles around X, Y, Z axes (deg)",
    )
    parser.add_argument(
        "--order",
        type=str,
        default="ZYX",
        help="Rotation order (e.g., 'XYZ', 'ZYX', 'ZXY', 'YXZ', 'YZX', 'XZY'). Default: ZYX",
    )
    parser.add_argument(
        "--gyro-columns",
        type=int,
        nargs=3,
        default=(1, 2, 3),
        metavar=("GX", "GY", "GZ"),
        help="Column indices (0-based) for gyro data",
    )
    parser.add_argument(
        "--accel-columns",
        type=int,
        nargs=3,
        default=(4, 5, 6),
        metavar=("AX", "AY", "AZ"),
        help="Column indices (0-based) for accel data",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # Auto-detect input format and determine output filename
    input_path = args.input

    # Determine output path
    if args.output is None:
        # No output specified, auto-generate based on input format
        if ".imr." in input_path.name:
            # Input format: 20250712_023436_I_axis.imr.txt
            # Output format: 20250712_023436_I_axis.txt
            output_path = input_path.parent / input_path.name.replace(".imr.", ".")
        else:
            # For non-.imr. format, use input directory with _rotated suffix
            stem = input_path.stem
            output_path = input_path.parent / f"{stem}_rotated.txt"
        args.output = output_path
    # If output is specified, use it as-is

    # Auto-detect column format based on filename
    input_is_imr_format = False
    if ".imr." in input_path.name:
        # .imr format: Accel columns (1,2,3), Gyro columns (4,5,6)
        gyro_columns = (4, 5, 6)
        accel_columns = (1, 2, 3)
        input_is_imr_format = True
    else:
        # Regular format: Gyro columns (1,2,3), Accel columns (4,5,6)
        gyro_columns = args.gyro_columns
        accel_columns = args.accel_columns

    matrix = rotation_matrix(args.angle[0], args.angle[1], args.angle[2], args.order)
    columns = tuple(gyro_columns + accel_columns)  # type: ignore[operator]
    process_file(input_path, args.output, matrix, columns, input_is_imr_format)  # type: ignore[arg-type]


if __name__ == "__main__":
    main()
