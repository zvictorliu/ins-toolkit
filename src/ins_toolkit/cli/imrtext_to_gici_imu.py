#!/usr/bin/env python3
"""Export standard IMU format to GICI IMU format.

Reads standard IMU format (Tow Acc-X Acc-Y Acc-Z Gyro-X Gyro-Y Gyro-Z) and outputs
GICI-compatible IMU data by converting Tow (GPS seconds-of-week) to Unix Timestamp.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from conversion.standard import IMU_STANDARD_FIELDS

SECONDS_PER_WEEK = 7 * 24 * 60 * 60
GPS_EPOCH_UNIX = 315964800  # 1980-01-06 00:00:00 UTC

GICI_HEADER = ("Timestamp", "Acc-X", "Acc-Y", "Acc-Z", "Gyro-X", "Gyro-Y", "Gyro-Z")
GICI_DELIMITER = "    "  # four spaces


def gpst_to_unix(seconds_of_week: float, week: int, leap_seconds: float) -> float:
    """Convert GPST week seconds to Unix epoch seconds."""
    gps_seconds = week * SECONDS_PER_WEEK + seconds_of_week
    return GPS_EPOCH_UNIX + gps_seconds - leap_seconds


def export_to_gici(
    input_path: Path,
    output_path: Path,
    week: int,
    leap_seconds: float,
) -> None:
    """Convert standard IMU format to GICI format.

    Args:
        input_path: Path to standard IMU format input file
        output_path: Path to output file
        week: GPS week number
        leap_seconds: Leap seconds between GPST and UTC
    """
    with input_path.open("r") as src, output_path.open("w") as dst:
        # Write GICI header
        dst.write(GICI_DELIMITER.join(GICI_HEADER) + "\n")

        for line in src:
            stripped = line.strip()
            if not stripped:
                continue

            parts = stripped.split()

            # Skip header line
            if parts[0] == "Tow" or parts[0] == IMU_STANDARD_FIELDS[0]:
                continue

            if len(parts) < 7:
                continue

            try:
                tow = float(parts[0])
            except ValueError:
                continue

            # Convert Tow to Unix timestamp
            timestamp = gpst_to_unix(tow, week=week, leap_seconds=leap_seconds)

            # Output: Timestamp Acc-X Acc-Y Acc-Z Gyro-X Gyro-Y Gyro-Z
            output_parts = [f"{timestamp:.6f}"] + parts[1:7]
            dst.write(GICI_DELIMITER.join(output_parts) + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export standard IMU format to GICI IMU format",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Standard IMU format:
  Tow Acc-X Acc-Y Acc-Z Gyro-X Gyro-Y Gyro-Z

GICI output format:
  Timestamp Acc-X Acc-Y Acc-Z Gyro-X Gyro-Y Gyro-Z

Examples:
  python imrtext_to_gici_imu.py input.txt --week 2374
  python imrtext_to_gici_imu.py input.txt output.txt --week 2374 --leap 18.0
        """,
    )
    parser.add_argument("input", type=Path, help="Input standard IMU format file")
    parser.add_argument("output", type=Path, nargs="?", help="Output file (default: <input>_gici.txt)")
    parser.add_argument("--week", type=int, required=True, help="GPS week number")
    parser.add_argument("--leap", type=float, default=18.0, help="Leap seconds between GPST and UTC (default: 18.0)")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if not args.input.exists():
        print(f"❌ Error: Input file not found: {args.input}", file=__import__("sys").stderr)
        raise SystemExit(1)

    output_path = args.output
    if output_path is None:
        output_path = args.input.with_name(f"{args.input.stem}_gici.txt")

    try:
        export_to_gici(args.input, output_path, week=args.week, leap_seconds=args.leap)
        print(f"✅ Exported {args.input} -> {output_path}")
    except Exception as e:
        print(f"❌ Error: {e}", file=__import__("sys").stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
