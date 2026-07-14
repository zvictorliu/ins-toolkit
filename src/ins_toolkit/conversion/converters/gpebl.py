"""Converter for NMEA GPEBL attitude/baseline logs."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from .base import BaseConverter


SECONDS_PER_WEEK = 7 * 24 * 60 * 60
GPS_EPOCH_UNIX = 315964800  # 1980-01-06 00:00:00 UTC
GPEBL_HEADER = (
    "%  Week GPSTime        Latitude     Longitude       H-Ell     Q    NS"
    "       SDEast      SDNorth     SDHeight  Roll         Pitch        Heading"
    "           Be            Bn            Bu        Length"
)


class GPEBLConverter(BaseConverter):
    """Convert $GPEBL/$GNEBL NMEA logs to standard format.

    Input format:
        $GPRMC,...,ddmmyy,...
        $GPEBL,tod,valid,Be,Bn,Bu,heading,pitch,roll,length*CS
        $GNEBL,tod,valid,Be,Bn,Bu,heading,pitch,roll,length*CS

    Output:
        Standard format with GPS week/time, attitude fields and zeroed position.
    """

    def __init__(self, leap_seconds: float = 18.0):
        """Initialize converter with leap seconds for UTC->GPS conversion."""
        super().__init__()
        self.leap_seconds = leap_seconds

    def convert(self, input_path: Path, output_path: Path) -> None:
        """Convert GPEBL file to standard format."""
        with output_path.open("w") as out:
            out.write(GPEBL_HEADER + "\n")
            with input_path.open("r") as f:
                for line in self._read_lines(f, input_path):
                    data = self._parse_line(line)
                    if data is not None:
                        out.write(self._to_output_string(data) + "\n")

    def _read_lines(self, f, input_path: Path) -> Iterator[str]:
        """Read lines and attach the latest RMC date to each EBL sentence."""
        current_date: str | None = None

        for raw_line in f:
            stripped = raw_line.strip()
            if not stripped:
                continue

            if stripped.startswith("$GPRMC,"):
                parts = stripped.split(",")
                if len(parts) > 9 and len(parts[9]) == 6 and parts[9].isdigit():
                    current_date = parts[9]
                continue

            if stripped.startswith(("$GPEBL,", "$GNEBL,")) and current_date is not None:
                yield f"{current_date},{stripped}"

    def _parse_line(self, line: str) -> dict | None:
        """Parse an EBL line with prepended ddmmyy date."""
        parts = line.split(",")
        if len(parts) < 10:
            return None

        try:
            date_str = parts[0]
            tod_str = parts[2]
            valid = int(parts[3])
            be = float(parts[4])
            bn = float(parts[5])
            bu = float(parts[6])
            heading = float(parts[7])
            pitch = float(parts[8])
            roll = float(parts[9])
            length = None
            if len(parts) > 10:
                length = float(parts[10].split("*", maxsplit=1)[0])

            utc_time = self._nmea_to_unix(date_str, tod_str)
            gps_seconds = utc_time + self.leap_seconds - GPS_EPOCH_UNIX
            week = int(gps_seconds // SECONDS_PER_WEEK)
            gpstime = gps_seconds - week * SECONDS_PER_WEEK

            return {
                "week": week,
                "gpstime": gpstime,
                "latitude": 0.0,
                "longitude": 0.0,
                "height": 0.0,
                "q": valid,
                "ns": 0,
                "sde": 0.0,
                "sdn": 0.0,
                "sdu": 0.0,
                "roll": roll,
                "pitch": pitch,
                "heading": heading,
                "be": be,
                "bn": bn,
                "bu": bu,
                "length": length,
            }
        except (ValueError, IndexError):
            return None

    def _to_output_string(self, data: dict) -> str:
        """Format GPEBL output with baseline columns before length."""
        line = (
            f"{int(data['week']):>7} {float(data['gpstime']):>11.4f} "
            f"{float(data['latitude']):>13.7f} {float(data['longitude']):>13.7f} "
            f"{float(data['height']):>11.4f} {int(data['q']):>3} {int(data['ns']):>5} "
            f"{float(data['sde']):>11} {float(data['sdn']):>11} {float(data['sdu']):>11} "
            f"{float(data['roll']):>13.7f} {float(data['pitch']):>13.7f} "
            f"{float(data['heading']):>13.7f} {float(data['be']):>13.7f} "
            f"{float(data['bn']):>13.7f} {float(data['bu']):>13.7f}"
        )
        if data.get("length") is not None:
            line += f" {float(data['length']):>13.7f}"
        return line

    def _nmea_to_unix(self, date_str: str, tod_str: str) -> float:
        """Convert NMEA ddmmyy + hhmmss.sss to Unix UTC seconds."""
        day = int(date_str[0:2])
        month = int(date_str[2:4])
        year = 2000 + int(date_str[4:6])

        hour = int(tod_str[0:2])
        minute = int(tod_str[2:4])
        second = float(tod_str[4:])

        second_int = int(second)
        microsecond = int(round((second - second_int) * 1_000_000))
        if microsecond >= 1_000_000:
            second_int += 1
            microsecond -= 1_000_000

        dt = datetime(
            year,
            month,
            day,
            hour,
            minute,
            second_int,
            microsecond,
            tzinfo=timezone.utc,
        )
        return dt.timestamp()
