#!/usr/bin/env python3
"""Export standard format to KFGINS GNSS format.

Reads standard format files and outputs KFGINS-compatible GNSS data:
GPSTime, Latitude, Longitude, Height, SDNorth, SDEast, SDUp (no header, space-separated).
"""

from __future__ import annotations

import argparse
from pathlib import Path

from conversion.standard import is_standard_format


def export_to_kfgins(input_path: Path, output_path: Path) -> None:
    """Convert standard format file to KFGINS GNSS format.

    Args:
        input_path: Path to standard format input file
        output_path: Path to output file
    """
    with input_path.open("r") as src, output_path.open("w") as dst:
        for line in src:
            stripped = line.strip()
            if not stripped or stripped.startswith("%"):
                continue

            parts = stripped.split()
            if len(parts) < 10:
                continue

            try:
                # Standard format: Week GPSTime Lat Lon Height Q NS SDe SDn SDu Roll Pitch Heading
                gpstime = parts[1]
                lat = parts[2]
                lon = parts[3]
                height = parts[4]
                sde = parts[7]
                sdn = parts[8]
                sdu = parts[9]
            except IndexError:
                continue

            # KFGINS format: GPSTime Lat Lon Height SDn SDe SDu
            dst.write(f"{gpstime} {lat} {lon} {height} {sdn} {sde} {sdu}\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export standard format to KFGINS GNSS format",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Output format (no header):
  GPSTime(TOW) Latitude Longitude Height SDNorth SDEast SDUp

Examples:
  python export_to_kfgins_gnss.py input.pos output.txt
  python export_to_kfgins_gnss.py input.pos  # outputs to input_kfgins.pos
        """,
    )
    parser.add_argument("input", type=Path, help="Input standard format file")
    parser.add_argument("output", type=Path, nargs="?", help="Output file (default: <input>_kfgins)")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if not args.input.exists():
        print(f"❌ Error: Input file not found: {args.input}", file=__import__("sys").stderr)
        raise SystemExit(1)

    if not is_standard_format(args.input):
        print(f"❌ Error: Input file is not in standard format: {args.input}\nPlease convert it using the 'ins-convert' tool.", file=__import__("sys").stderr)
        raise SystemExit(1)

    output_path = args.output
    if output_path is None:
        output_path = args.input.with_name(f"{args.input.stem}_kfgins{args.input.suffix}")

    try:
        export_to_kfgins(args.input, output_path)
        print(f"✅ Exported {args.input} -> {output_path}")
    except Exception as e:
        print(f"❌ Error: {e}", file=__import__("sys").stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
