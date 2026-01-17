#!/usr/bin/env python3
"""Export standard IMU format to increment format.

Reads standard IMU format (Tow Acc-X Acc-Y Acc-Z Gyro-X Gyro-Y Gyro-Z) and outputs
angle/velocity increments for KF-GINS or PSINS.

Output format:
  - KFGINS: Tow dtheta_x dtheta_y dtheta_z dvel_x dvel_y dvel_z
  - PSINS:  dtheta_x dtheta_y dtheta_z dvel_x dvel_y dvel_z Tow
"""

from __future__ import annotations

import argparse
from pathlib import Path

from conversion.standard import IMU_STANDARD_FIELDS


def export_to_increment(
    input_path: Path,
    output_path: Path,
    time_last: bool = False,
) -> int:
    """Convert standard IMU format to increment format.

    Standard IMU format: Tow Acc-X Acc-Y Acc-Z Gyro-X Gyro-Y Gyro-Z
    Output: dtheta (angle increment) then dvel (velocity increment)

    Args:
        input_path: Path to input file
        output_path: Path to output file
        time_last: If True (PSINS), time at end; if False (KFGINS), time at start

    Returns:
        Number of records written
    """
    records = []

    with input_path.open("r") as fh:
        prev_time = None
        prev_acc = None
        prev_gyro = None

        for line in fh:
            stripped = line.strip()
            if not stripped:
                continue

            parts = stripped.split()

            # Skip header
            if parts[0] == "Tow" or parts[0] == IMU_STANDARD_FIELDS[0]:
                continue

            if len(parts) < 7:
                continue

            try:
                # Standard format: Tow Acc-X Acc-Y Acc-Z Gyro-X Gyro-Y Gyro-Z
                tow = float(parts[0])
                acc_x = float(parts[1])
                acc_y = float(parts[2])
                acc_z = float(parts[3])
                gyro_x = float(parts[4])
                gyro_y = float(parts[5])
                gyro_z = float(parts[6])
            except ValueError:
                continue

            if prev_time is not None:
                dt = tow - prev_time

                # Angle increments from gyro
                dtheta_x = gyro_x * dt
                dtheta_y = gyro_y * dt
                dtheta_z = gyro_z * dt

                # Velocity increments from accelerometer
                dvel_x = acc_x * dt
                dvel_y = acc_y * dt
                dvel_z = acc_z * dt

                records.append((tow, dtheta_x, dtheta_y, dtheta_z, dvel_x, dvel_y, dvel_z))

            prev_time = tow
            prev_acc = (acc_x, acc_y, acc_z)
            prev_gyro = (gyro_x, gyro_y, gyro_z)

    with output_path.open("w") as fh:
        for tow, dtheta_x, dtheta_y, dtheta_z, dvel_x, dvel_y, dvel_z in records:
            if time_last:
                # PSINS format: dtheta dvel tow
                fh.write(
                    f"{dtheta_x:.10f} {dtheta_y:.10f} {dtheta_z:.10f} "
                    f"{dvel_x:.10f} {dvel_y:.10f} {dvel_z:.10f} "
                    f"{tow:.6f}\n"
                )
            else:
                # KFGINS format: tow dtheta dvel
                fh.write(
                    f"{tow:.6f} "
                    f"{dtheta_x:.10f} {dtheta_y:.10f} {dtheta_z:.10f} "
                    f"{dvel_x:.10f} {dvel_y:.10f} {dvel_z:.10f}\n"
                )

    return len(records)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export standard IMU format to increment format",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Standard IMU input format:
  Tow Acc-X Acc-Y Acc-Z Gyro-X Gyro-Y Gyro-Z

Output formats:
  --kfgins: Tow dtheta_x dtheta_y dtheta_z dvel_x dvel_y dvel_z
  --psins:  dtheta_x dtheta_y dtheta_z dvel_x dvel_y dvel_z Tow

Examples:
  python export_to_increment.py input.txt --kfgins
  python export_to_increment.py input.txt output.imu --psins
        """,
    )
    parser.add_argument("input", type=Path, help="Input standard IMU format file")
    parser.add_argument("output", type=Path, nargs="?", help="Output file (default: <input>_increment.imu)")

    format_group = parser.add_mutually_exclusive_group(required=True)
    format_group.add_argument("--kfgins", action="store_true", help="KFGINS format (time first)")
    format_group.add_argument("--psins", action="store_true", help="PSINS format (time last)")

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if not args.input.exists():
        print(f"❌ Error: Input file not found: {args.input}", file=__import__("sys").stderr)
        raise SystemExit(1)

    output_path = args.output
    if output_path is None:
        output_path = args.input.with_name(f"{args.input.stem}_increment.imu")

    try:
        count = export_to_increment(args.input, output_path, time_last=args.psins)
        print(f"✅ Exported {count} records: {args.input} -> {output_path}")
    except Exception as e:
        print(f"❌ Error: {e}", file=__import__("sys").stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
