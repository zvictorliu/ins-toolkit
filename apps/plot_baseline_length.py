#!/usr/bin/env python3
"""Plot baseline length sequence from standard format files."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["axes.unicode_minus"] = False

GPS_WEEK_SECONDS = 604800.0
MIN_STANDARD_FIELDS = 14
LENGTH_INDEX = 13


def read_baseline_length(filepath: Path) -> np.ndarray:
    """Read standard format file and extract [gps_seconds, length]."""
    data: list[list[float]] = []

    with filepath.open("r") as f:
        for line in f:
            stripped = line.strip()
            if not stripped or stripped.startswith("%"):
                continue

            parts = stripped.split()
            if len(parts) < MIN_STANDARD_FIELDS:
                continue

            try:
                week = int(parts[0])
                gpstime = float(parts[1])
                length = float(parts[LENGTH_INDEX])
            except (ValueError, IndexError):
                continue

            data.append([week * GPS_WEEK_SECONDS + gpstime, length])

    values = np.array(data)
    if len(values) == 0:
        return values

    return values[np.argsort(values[:, 0])]


def plot_baseline_length(
    data: np.ndarray,
    label: str,
    output_path: Path,
    reference_length: float | None,
    ylim: tuple[float, float] | None,
) -> None:
    """Plot baseline length sequence."""
    time_axis = np.mod(data[:, 0], GPS_WEEK_SECONDS)
    length = data[:, 1]

    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(time_axis, length, color="#1f77b4", alpha=0.8, linewidth=0.8, label="Length")
    if reference_length is not None:
        ax.axhline(
            y=reference_length,
            color="red",
            linestyle="--",
            linewidth=1,
            alpha=0.7,
            label=f"Reference: {reference_length:.4f} m",
        )
    ax.set_xlabel("Time (seconds of week)")
    ax.set_ylabel("Baseline length (m)")
    ax.set_title(
        f"Baseline Length Sequence: {label}\n"
        f"Mean={np.mean(length):.4f}, Std={np.std(length):.4f}"
    )
    if ylim is not None:
        ax.set_ylim(*ylim)
    ax.grid(True, alpha=0.3)
    ax.legend()

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    print(f"Saved: {output_path}")
    print(
        f"Length: Mean={np.mean(length):.4f}  Std={np.std(length):.4f}  "
        f"Range=[{np.min(length):.4f}, {np.max(length):.4f}]"
    )
    print(f"Data points: {len(data)}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Plot baseline length sequence from a standard format file with a Length column.",
    )
    parser.add_argument("input", type=Path, help="Input standard format file")
    parser.add_argument(
        "output",
        type=Path,
        nargs="?",
        help="Output image path (default: <input>_baseline_length.png)",
    )
    parser.add_argument(
        "--reference-length",
        type=float,
        default=0.6,
        help="Reference length line in meters (default: 0.6). Use --no-reference-line to hide it.",
    )
    parser.add_argument(
        "--no-reference-line",
        action="store_true",
        help="Do not draw a reference length line.",
    )
    parser.add_argument(
        "--ylim",
        type=float,
        nargs=2,
        metavar=("MIN", "MAX"),
        help="Y-axis limits, for example: --ylim 0.5 0.7",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_path = args.output or args.input.with_name(f"{args.input.stem}_baseline_length.png")

    data = read_baseline_length(args.input)
    if len(data) == 0:
        raise SystemExit("No Length column data found. Expected standard format with at least 14 columns.")

    reference_length = None if args.no_reference_line else args.reference_length
    ylim = tuple(args.ylim) if args.ylim is not None else None
    plot_baseline_length(data, args.input.stem, output_path, reference_length, ylim)


if __name__ == "__main__":
    main()
