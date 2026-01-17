"""Base converter class for all file format converters."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Iterator

from ..standard import StandardFormat


class BaseConverter(ABC):
    """Base class for all file format converters."""

    @abstractmethod
    def convert(self, input_path: Path, output_path: Path) -> None:
        """Convert file from input format to standard format.

        Args:
            input_path: Path to input file
            output_path: Path to output file (will be created/overwritten)
        """
        pass

    def read_data(self, input_path: Path) -> Iterator[StandardFormat]:
        """Read data from input file and yield StandardFormat objects.

        Args:
            input_path: Path to input file

        Yields:
            StandardFormat objects
        """
        with input_path.open("r") as f:
            for line in self._read_lines(f, input_path):
                data = self._parse_line(line)
                if data is not None:
                    yield StandardFormat.from_dict(data)

    @abstractmethod
    def _read_lines(self, f, input_path: Path) -> Iterator[str]:
        """Read and yield lines from file, skipping headers and comments.

        Args:
            f: File object
            input_path: Path to input file (for format-specific logic)

        Yields:
            String lines
        """
        pass

    @abstractmethod
    def _parse_line(self, line: str) -> dict | None:
        """Parse a single line into a dictionary.

        Args:
            line: Line string to parse

        Returns:
            Dictionary with standard format fields, or None if line should be skipped
        """
        pass
