"""Converter for PosT format (.PosT files)."""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

from .base import BaseConverter


SECONDS_PER_WEEK = 7 * 24 * 60 * 60
GPS_EPOCH_UNIX = 315964800  # 1980-01-06 00:00:00 UTC


class POSTConverter(BaseConverter):
    """Convert PosT format to standard format.

    Input format: UTCTime Latitude Longitude H-Ell Roll Pitch Heading SDEast SDNorth SDHeight ...
    Output: Standard format with Week, GPSTime, BLH, Q, NS, SDe, SDn, SDu, roll, pitch, heading
    """

    def __init__(self, leap_seconds: float = 18.0):
        """Initialize converter with leap seconds."""
        super().__init__()
        self.leap_seconds = leap_seconds

    def convert(self, input_path: Path, output_path: Path) -> None:
        """Convert PosT file to standard format."""
        with output_path.open("w") as out:
            # Write header
            from ..standard import STANDARD_HEADER
            out.write(STANDARD_HEADER + "\n")

            # Convert data
            for data in self.read_data(input_path):
                out.write(data.to_string() + "\n")

    def _read_lines(self, f, input_path: Path) -> Iterator[str]:
        """Read lines, skipping header and empty lines."""
        skip_header = True
        for i, line in enumerate(f):
            if i < 13:  # Skip first 13 header lines
                continue
            stripped = line.strip()
            if not stripped:
                continue
            yield stripped

    def _parse_line(self, line: str) -> dict | None:
        """Parse PosT line."""
        parts = line.split()
        if len(parts) < 20:
            return None

        try:
            utc_time = float(parts[0])
            latitude = float(parts[1])
            longitude = float(parts[2])
            height = float(parts[3])
            roll = float(parts[4])
            pitch = float(parts[5])
            heading = float(parts[6])
            sde = float(parts[7])
            sdn = float(parts[8])
            sdu = float(parts[9])
            q = int(parts[12])

            # Convert UTC to GPS week and seconds-of-week
            gps_seconds = utc_time + self.leap_seconds - GPS_EPOCH_UNIX
            week = int(gps_seconds // SECONDS_PER_WEEK)
            gpstime = gps_seconds - week * SECONDS_PER_WEEK

            return {
                "week": week,
                "gpstime": gpstime,
                "latitude": latitude,
                "longitude": longitude,
                "height": height,
                "q": q,
                "ns": int(parts[10]) if parts[10].isdigit() else 0,
                "sde": sde,
                "sdn": sdn,
                "sdu": sdu,
                "roll": roll,
                "pitch": pitch,
                "heading": heading,
            }
        except (ValueError, IndexError):
            return None
