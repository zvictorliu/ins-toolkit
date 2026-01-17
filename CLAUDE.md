# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

INS Toolkit is a Python library for converting various GNSS/INS file formats (RTKLIB, IE, PosT, GICI, IE-UAV-LC) into a unified standard format. It has no external dependencies beyond Python 3.8+.

## Python Environments

```bash
source .venv/bin/activate
```

## Commands

```bash
# Install in development mode
pip install -e .

# Run the CLI
ins-convert input.pos                           # Auto-detect format
ins-convert input.pos output.pos --format rtklib  # Specify format
ins-convert input.PosT out.pos --format post --leap-seconds 18.0

# Print standard header
ins-convert --header

# Run tests
python test_conversion.py
```

## Architecture

The codebase follows a converter pattern:

- `ins_toolkit/conversion/standard.py` - Defines `StandardFormat` dataclass (the unified output format with 13 fields: week, gpstime, lat/lon/height, quality, satellites, std devs, roll/pitch/heading)
- `ins_toolkit/conversion/converters/base.py` - Abstract `BaseConverter` class with `convert()`, `read_data()`, `_read_lines()`, and `_parse_line()` methods
- `ins_toolkit/conversion/converters/*.py` - Format-specific converters (rtklib, ie, post, gici, ie_uav_lc) that inherit from `BaseConverter`
- `ins_toolkit/conversion/converters/__init__.py` - Converter registry (`CONVERTERS` dict) and `create_converter()`/`detect_format()` factory functions
- `ins_toolkit/conversion/cli.py` - CLI entry point registered as `ins-convert`

## Adding a New Converter

1. Create `ins_toolkit/conversion/converters/<format>.py` inheriting from `BaseConverter`
2. Implement `_read_lines()` (skip headers/comments) and `_parse_line()` (return dict with standard fields)
3. Register in `ins_toolkit/conversion/converters/__init__.py` CONVERTERS dict
4. Add format detection rules in `detect_format()` function
5. Add format to CLI choices in `ins_toolkit/conversion/cli.py`

## Standard Output Format

All converters output 13 space-separated fields:
```
Week GPSTime Latitude Longitude H-Ell Q NS SDEast SDNorth SDHeight Roll Pitch Heading
```
Missing fields from source formats are filled with 0.
