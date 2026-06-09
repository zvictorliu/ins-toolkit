"""Converter for SensNav GT text format."""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

from .base import BaseConverter


class SensNavGTConverter(BaseConverter):
    """Convert SensNav GT-*-1Hz.txt format to standard format.

    Input format:
        Week GPSTime Latitude Longitude H-Ell Q SDEast SDNorth SDHeight
        VEast VNorth VUp Roll Pitch Heading

    Output:
        Standard format with NS filled as 0.
    """

    def convert(self, input_path: Path, output_path: Path) -> None:
        """Convert SensNav GT file to standard format."""
        with output_path.open("w") as out:
            from ..standard import STANDARD_HEADER

            out.write(STANDARD_HEADER + "\n")
            for data in self.read_data(input_path):
                out.write(data.to_string() + "\n")

    def _read_lines(self, f, input_path: Path) -> Iterator[str]:
        """Read lines, skipping description header and empty lines."""
        for line in f:
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("Column/Variable Contents"):
                continue
            if ":" in stripped and stripped[:2].isdigit():
                continue
            yield stripped

    def _parse_line(self, line: str) -> dict | None:
        """Parse a SensNav GT data line."""
        parts = line.split()
        if len(parts) < 15:
            return None

        try:
            return {
                "week": int(parts[0]),
                "gpstime": float(parts[1]),
                "latitude": float(parts[2]),
                "longitude": float(parts[3]),
                "height": float(parts[4]),
                "q": int(parts[5]),
                "ns": 0,
                "sde": float(parts[6]),
                "sdn": float(parts[7]),
                "sdu": float(parts[8]),
                "roll": float(parts[12]),
                "pitch": float(parts[13]),
                "heading": float(parts[14]),
            }
        except (ValueError, IndexError):
            return None
