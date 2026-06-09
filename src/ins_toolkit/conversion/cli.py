#!/usr/bin/env python3
"""Command-line interface for INS Toolkit conversion module.

Usage:
    ins-convert <input> [output] [--format FORMAT] [--leap-seconds SECONDS]
"""

from __future__ import annotations

import argparse
from pathlib import Path

from .converters import create_converter, detect_format
from .standard import STANDARD_HEADER


def convert_file(
    input_path: Path,
    output_path: Path | None,
    format_name: str | None,
    leap_seconds: float = 18.0,
) -> Path:
    """Convert a file to standard format.

    Args:
        input_path: Path to input file
        output_path: Path to output file (auto-generated if None)
        format_name: File format name (auto-detected if None)
        leap_seconds: Leap seconds for PosT format conversion

    Returns:
        Path to output file
    """
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    # Auto-detect format if not specified
    if format_name is None:
        format_name = detect_format(input_path)
        print(f"Auto-detected format: {format_name}")

    # Create output path if not specified
    if output_path is None:
        output_path = input_path.with_name(f"{input_path.name}.standard.txt")

    # Create and run converter
    converter = create_converter(format_name)

    # Special handling for POSTConverter which needs leap_seconds
    if hasattr(converter, "leap_seconds"):
        converter.leap_seconds = leap_seconds

    converter.convert(input_path, output_path)

    return output_path


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Convert GNSS/INS files to standard format",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Auto-detect format
  ins-convert input.pos

  # Specify format explicitly
  ins-convert input.pos output_standard.pos --format rtklib

  # Convert PosT file with custom leap seconds
  ins-convert input.PosT output.pos --format post --leap-seconds 18.0

Supported formats:
  rtklib     - RTKLIB gnss.pos format
  sensnav_gt - SensNav GT-*-1Hz.txt format
  gpebl      - NMEA $GPEBL/$GPRMC log format
  ie         - IE ie-uav.pos format
  post       - PosT .PosT format
  gici       - GICI .txt.ie format
  ie_uav_lc  - IE-UAV-LC ie-uav-lc.pos format
        """,
    )

    parser.add_argument(
        "input",
        type=Path,
        nargs="?",
        help="Input file path",
    )

    parser.add_argument(
        "output",
        type=Path,
        nargs="?",
        help="Output file path (default: <input>.standard.txt)",
    )

    parser.add_argument(
        "--format",
        type=str,
        choices=["rtklib", "sensnav_gt", "gpebl", "ie", "post", "gici", "ie_uav_lc"],
        help="Input file format (auto-detected if not specified)",
    )

    parser.add_argument(
        "--leap-seconds",
        type=float,
        default=18.0,
        help="Leap seconds for PosT format conversion (default: 18.0)",
    )

    parser.add_argument(
        "--header",
        action="store_true",
        help="Print standard format header",
    )

    args = parser.parse_args()

    # Require input file unless --header is specified
    if not args.header and args.input is None:
        parser.error("input argument is required unless --header is specified")

    return args


def main() -> None:
    """Main entry point."""
    args = parse_args()

    if args.header:
        print(STANDARD_HEADER)
        return

    try:
        output_path = convert_file(
            args.input,
            args.output,
            args.format,
            args.leap_seconds,
        )
        print(f"✅ Converted {args.input} -> {output_path}")
    except Exception as e:
        print(f"❌ Error: {e}", file=__import__("sys").stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
