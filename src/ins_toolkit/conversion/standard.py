"""Standard output format for INS Toolkit.

Defines the standard format for all converted files.
Format: Week GPSTime BLH Q ns SDe SDn SDu roll pitch heading
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class StandardFormat:
    """Standard format for GNSS/INS position data."""
    week: int
    gpstime: float
    latitude: float
    longitude: float
    height: float
    q: int
    ns: int
    sde: float  # East standard deviation
    sdn: float  # North standard deviation
    sdu: float  # Up standard deviation
    roll: float
    pitch: float
    heading: float
    length: float | None = None

    def to_string(self) -> str:
        """Convert to string format matching ie-uav-gnss.pos style."""
        line = (
            f"{self.week:>7} {self.gpstime:>11.4f} {self.latitude:>13.7f} "
            f"{self.longitude:>13.7f} {self.height:>11.4f} {self.q:>3} {self.ns:>5} "
            f"{self.sde:>11} {self.sdn:>11} {self.sdu:>11} "
            f"{self.roll:>13.7f} {self.pitch:>13.7f} {self.heading:>13.7f}"
        )
        if self.length is not None:
            line += f" {self.length:>13.7f}"
        return line

    @classmethod
    def from_dict(cls, data: dict) -> StandardFormat:
        """Create StandardFormat from dictionary."""
        return cls(
            week=int(data.get("week", 0)),
            gpstime=float(data.get("gpstime", 0.0)),
            latitude=float(data.get("latitude", 0.0)),
            longitude=float(data.get("longitude", 0.0)),
            height=float(data.get("height", 0.0)),
            q=int(data.get("q", 0)),
            ns=int(data.get("ns", 0)),
            sde=float(data.get("sde", 0.0)),
            sdn=float(data.get("sdn", 0.0)),
            sdu=float(data.get("sdu", 0.0)),
            roll=float(data.get("roll", 0.0)),
            pitch=float(data.get("pitch", 0.0)),
            heading=float(data.get("heading", 0.0)),
            length=float(data["length"]) if data.get("length") is not None else None,
        )


STANDARD_HEADER = "%  Week GPSTime        Latitude     Longitude       H-Ell     Q    NS       SDEast      SDNorth     SDHeight  Roll         Pitch        Heading"
STANDARD_HEADER_WITH_LENGTH = f"{STANDARD_HEADER}       Length"

# Standard IMU format
IMU_STANDARD_HEADER = "Tow    Acc-X    Acc-Y    Acc-Z    Gyro-X    Gyro-Y    Gyro-Z"
IMU_STANDARD_FIELDS = ("Tow", "Acc-X", "Acc-Y", "Acc-Z", "Gyro-X", "Gyro-Y", "Gyro-Z")


def is_standard_format(path: Path, check_lines: int = 5) -> bool:
    """Check if a file is in standard format.

    Args:
        path: Path to file to check
        check_lines: Number of data lines to validate

    Returns:
        True if file appears to be in standard format
    """
    try:
        with path.open("r") as f:
            has_header = False
            valid_lines = 0

            for line in f:
                stripped = line.strip()
                if not stripped:
                    continue

                # Check for standard header
                if stripped.startswith("%"):
                    if "Week" in stripped and "GPSTime" in stripped:
                        has_header = True
                    continue

                # Validate data line
                parts = stripped.split()
                if len(parts) < 13:
                    return False

                try:
                    int(parts[0])      # week
                    float(parts[1])    # gpstime
                    float(parts[2])    # latitude
                    float(parts[3])    # longitude
                    float(parts[4])    # height
                    int(parts[5])      # q
                    int(parts[6])      # ns
                    float(parts[7])    # sde
                    float(parts[8])    # sdn
                    float(parts[9])    # sdu
                    float(parts[10])   # roll
                    float(parts[11])   # pitch
                    float(parts[12])   # heading
                except ValueError:
                    return False

                valid_lines += 1
                if valid_lines >= check_lines:
                    break

            return has_header and valid_lines > 0
    except OSError:
        return False
