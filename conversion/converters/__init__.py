"""Converters for various GNSS/INS file formats.

Each converter transforms a specific input format into the standard format.
"""

from __future__ import annotations

from pathlib import Path
from typing import Type

from .base import BaseConverter
from .rtklib import RTKLIBConverter
from .ie import IEConverter
from .post import POSTConverter
from .gici import GICIConverter
from .ie_uav_lc import IE_UAV_LCConverter


# Registry of all available converters
CONVERTERS: dict[str, Type[BaseConverter]] = {
    "rtklib": RTKLIBConverter,
    "ie": IEConverter,
    "post": POSTConverter,
    "gici": GICIConverter,
    "ie_uav_lc": IE_UAV_LCConverter,
}


def create_converter(format_name: str) -> BaseConverter:
    """Create a converter instance for the specified format."""
    converter_class = CONVERTERS.get(format_name.lower())
    if converter_class is None:
        raise ValueError(
            f"Unknown format: {format_name}. "
            f"Available formats: {', '.join(CONVERTERS.keys())}"
        )
    return converter_class()


def detect_format(path: Path) -> str:
    """Detect file format based on filename patterns."""
    name_lower = path.name.lower()
    suffix = path.suffix.lower()

    # Check for gici format
    if suffix == ".ie" or name_lower.endswith(".txt.ie"):
        return "gici"

    # Check for post format
    if suffix == ".post" or "post" in name_lower:
        return "post"

    # Check for ie-uav-lc format
    if "ie-uav-lc" in name_lower:
        return "ie_uav_lc"

    # Check for ie format
    if "ie-uav" in name_lower or (suffix == ".pos" and "ie" in name_lower):
        return "ie"

    # Check for rtklib format
    if "gnss" in name_lower or suffix == ".pos":
        return "rtklib"

    # Default to rtklib
    return "rtklib"


__all__ = [
    "BaseConverter",
    "RTKLIBConverter",
    "IEConverter",
    "POSTConverter",
    "GICIConverter",
    "IE_UAV_LCConverter",
    "create_converter",
    "detect_format",
]
