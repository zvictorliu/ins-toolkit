"""Converter for IE-UAV-LC format (ie-uav-lc.pos files)."""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

from .base import BaseConverter


class IE_UAV_LCConverter(BaseConverter):
    """Convert IE-UAV-LC format to standard format.

    Input format: Week GPSTime Latitude Longitude H-Ell Q NS SDEast SDNorth SDHeight ... Roll Pitch Heading
    Output: Standard format with Week, GPSTime, BLH, Q, NS, SDe, SDn, SDu, roll, pitch, heading
    """

    def convert(self, input_path: Path, output_path: Path) -> None:
        """Convert IE-UAV-LC file to standard format."""
        with output_path.open("w") as out:
            # Write header
            from ..standard import STANDARD_HEADER
            out.write(STANDARD_HEADER + "\n")

            # Convert data
            for data in self.read_data(input_path):
                out.write(data.to_string() + "\n")

    def _read_lines(self, f, input_path: Path) -> Iterator[str]:
        """Read lines, skipping comments and empty lines."""
        for line in f:
            stripped = line.strip()
            if not stripped or stripped.startswith("%"):
                continue
            yield stripped

    def _parse_line(self, line: str) -> dict | None:
        """Parse IE-UAV-LC line."""
        parts = line.split()
        if len(parts) < 20:
            return None

        try:
            return {
                "week": int(parts[0]),
                "gpstime": float(parts[1]),
                "latitude": float(parts[2]),
                "longitude": float(parts[3]),
                "height": float(parts[4]),
                "q": int(parts[5]),
                "ns": int(parts[6]),
                "sde": float(parts[7]),
                "sdn": float(parts[8]),
                "sdu": float(parts[9]),
                "roll": float(parts[16]),
                "pitch": float(parts[17]),
                "heading": float(parts[18]),
            }
        except (ValueError, IndexError):
            return None
