"""Converter for GICI format (.txt.ie files)."""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

from .base import BaseConverter


class GICIConverter(BaseConverter):
    """Convert GICI format (.txt.ie) to standard format.

    Input format: Week GPSTime UTCTime Longitude Latitude H-Ell Roll Pitch Heading
    Output: Standard format with Week, GPSTime, BLH, Q, NS, SDe, SDn, SDu, roll, pitch, heading
    """

    def convert(self, input_path: Path, output_path: Path) -> None:
        """Convert GICI file to standard format."""
        with output_path.open("w") as out:
            # Write header
            from ..standard import STANDARD_HEADER
            out.write(STANDARD_HEADER + "\n")

            # Convert data
            for data in self.read_data(input_path):
                out.write(data.to_string() + "\n")

    def _read_lines(self, f, input_path: Path) -> Iterator[str]:
        """Read lines, skipping comments and header."""
        skip_header = True
        for line in f:
            stripped = line.strip()
            if not stripped or stripped.startswith("%"):
                continue

            parts = stripped.split()
            if len(parts) == 0:
                continue

            # Skip header line
            if skip_header:
                if parts[0] == "Week" or parts[0] == "GPSTime":
                    skip_header = False
                    continue
                skip_header = False

            yield stripped

    def _parse_line(self, line: str) -> dict | None:
        """Parse GICI .txt.ie line."""
        parts = line.split()
        if len(parts) < 9:
            return None

        try:
            return {
                "week": int(parts[0]),
                "gpstime": float(parts[1]),
                "latitude": float(parts[4]),
                "longitude": float(parts[3]),
                "height": float(parts[5]),
                "q": 0,
                "ns": 0,
                "sde": 0.0,
                "sdn": 0.0,
                "sdu": 0.0,
                "roll": float(parts[6]),
                "pitch": float(parts[7]),
                "heading": float(parts[8]),
            }
        except (ValueError, IndexError):
            return None
