"""Standard output format for INS Toolkit.

Defines the standard format for all converted files.
Format: Week GPSTime BLH Q ns SDe SDn SDu roll pitch heading
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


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

    def to_string(self) -> str:
        """Convert to string format matching ie-uav-gnss.pos style."""
        return (
            f"{self.week:>7} {self.gpstime:>11.4f} {self.latitude:>13.7f} "
            f"{self.longitude:>13.7f} {self.height:>11.4f} {self.q:>3} {self.ns:>5} "
            f"{self.sde:>11} {self.sdn:>11} {self.sdu:>11} "
            f"{self.roll:>13.7f} {self.pitch:>13.7f} {self.heading:>13.7f}"
        )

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
        )


STANDARD_HEADER = "%  Week GPSTime        Latitude     Longitude       H-Ell     Q    NS       SDEast      SDNorth     SDHeight  Roll         Pitch        Heading"
