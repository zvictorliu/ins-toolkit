#!/usr/bin/env python3
"""Plot baseline ENU sequence from GPEBL converted files."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["axes.unicode_minus"] = False

GPS_WEEK_SECONDS = 604800.0
MIN_GPEBL_FIELDS = 16
BE_INDEX = 13
BN_INDEX = 14
BU_INDEX = 15


def read_baseline_enu(filepath: Path) -> np.ndarray:
    """Read GPEBL standard output and extract [gps_seconds, be, bn, bu]."""
    data: list[list[float]] = []

    with filepath.open("r") as f:
        for line in f:
            stripped = line.strip()
            if not stripped or stripped.startswith("%"):
                continue

            parts = stripped.split()
            if len(parts) < MIN_GPEBL_FIELDS:
                continue

            try:
                week = int(parts[0])
                gpstime = float(parts[1])
                be = float(parts[BE_INDEX])
                bn = float(parts[BN_INDEX])
                bu = float(parts[BU_INDEX])
            except (ValueError, IndexError):
                continue

            data.append([week * GPS_WEEK_SECONDS + gpstime, be, bn, bu])

    values = np.array(data)
    if len(values) == 0:
        return values

    return values[np.argsort(values[:, 0])]


def plot_baseline_enu(data: np.ndarray, label: str, output_path: Path) -> None:
    """Plot baseline Be/Bn/Bu sequence and horizontal baseline trajectory."""
    time_axis = np.mod(data[:, 0], GPS_WEEK_SECONDS)
    be = data[:, 1]
    bn = data[:, 2]
    bu = data[:, 3]

    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle(f"Baseline ENU Sequence: {label}", fontsize=14, fontweight="bold")

    series = (
        (axes[0, 0], be, "Be (m)", "#1f77b4"),
        (axes[0, 1], bn, "Bn (m)", "#ff7f0e"),
        (axes[1, 0], bu, "Bu (m)", "#2ca02c"),
    )
    for ax, values, ylabel, color in series:
        ax.plot(time_axis, values, color=color, alpha=0.8, linewidth=0.8)
        ax.axhline(y=np.mean(values), color="red", linestyle="--", linewidth=1, alpha=0.5)
        ax.set_xlabel("Time (seconds of week)")
        ax.set_ylabel(ylabel)
        ax.set_title(f"Mean={np.mean(values):.4f}, Std={np.std(values):.4f}")
        ax.grid(True, alpha=0.3)

    axes[1, 1].plot(be, bn, color="#9467bd", alpha=0.8, linewidth=0.8)
    axes[1, 1].scatter(be[0], bn[0], color="green", s=30, label="Start", zorder=3)
    axes[1, 1].scatter(be[-1], bn[-1], color="red", s=30, label="End", zorder=3)
    axes[1, 1].set_xlabel("Be (m)")
    axes[1, 1].set_ylabel("Bn (m)")
    axes[1, 1].set_title("Horizontal Baseline")
    axes[1, 1].axis("equal")
    axes[1, 1].grid(True, alpha=0.3)
    axes[1, 1].legend()

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    print(f"Saved: {output_path}")
    print(
        f"Be: Mean={np.mean(be):.4f}  Std={np.std(be):.4f}  "
        f"Range=[{np.min(be):.4f}, {np.max(be):.4f}]"
    )
    print(
        f"Bn: Mean={np.mean(bn):.4f}  Std={np.std(bn):.4f}  "
        f"Range=[{np.min(bn):.4f}, {np.max(bn):.4f}]"
    )
    print(
        f"Bu: Mean={np.mean(bu):.4f}  Std={np.std(bu):.4f}  "
        f"Range=[{np.min(bu):.4f}, {np.max(bu):.4f}]"
    )
    print(f"Data points: {len(data)}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Plot Be/Bn/Bu baseline sequence from a GPEBL converted standard file.",
    )
    parser.add_argument("input", type=Path, help="Input GPEBL converted file")
    parser.add_argument(
        "output",
        type=Path,
        nargs="?",
        help="Output image path (default: <input>_baseline_enu.png)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_path = args.output or args.input.with_name(f"{args.input.stem}_baseline_enu.png")

    data = read_baseline_enu(args.input)
    if len(data) == 0:
        raise SystemExit("No Be/Bn/Bu data found. Expected GPEBL output with at least 16 columns.")

    plot_baseline_enu(data, args.input.stem, output_path)


if __name__ == "__main__":
    main()
