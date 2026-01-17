#!/usr/bin/env python3
"""Plot attitude data comparison from standard format files.

Reads standard format files (Week GPSTime Latitude Longitude H-Ell Q NS SDEast SDNorth SDHeight Roll Pitch Heading)
and generates attitude comparison plots.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterator

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial', 'Noto Sans CJK SC']
plt.rcParams['axes.unicode_minus'] = False

GPS_WEEK_SECONDS = 604800.0


def read_standard_file(filepath: Path) -> np.ndarray:
    """Read standard format file and extract attitude data.

    Returns:
        Array with columns: [gps_seconds, roll, pitch, heading]
    """
    data = []
    with filepath.open("r") as f:
        for line in f:
            stripped = line.strip()
            if not stripped or stripped.startswith("%"):
                continue

            parts = stripped.split()
            if len(parts) < 13:
                continue

            try:
                week = int(parts[0])
                gpstime = float(parts[1])
                roll = float(parts[10])
                pitch = float(parts[11])
                heading = float(parts[12])

                # Convert to GPS seconds
                gps_seconds = week * GPS_WEEK_SECONDS + gpstime

                data.append([gps_seconds, roll, pitch, heading])
            except (ValueError, IndexError):
                continue

    data = np.array(data)
    if len(data) == 0:
        return data

    # Sort by time
    order = np.argsort(data[:, 0])
    return data[order]


def time_axis_to_week_seconds(time_axis: np.ndarray) -> np.ndarray:
    """Convert GPS seconds to seconds-of-week for plotting."""
    return np.mod(time_axis, GPS_WEEK_SECONDS)


def plot_attitude_sequence(
    data: np.ndarray,
    label: str,
    output_path: Path,
) -> None:
    """Plot single attitude sequence."""
    time_axis = time_axis_to_week_seconds(data[:, 0])
    roll = data[:, 1]
    pitch = data[:, 2]
    heading = data[:, 3]

    fig, axes = plt.subplots(3, 1, figsize=(14, 10))
    fig.suptitle(f'Attitude Sequence: {label}', fontsize=16, fontweight='bold')

    # Roll
    axes[0].plot(time_axis, roll, color='#1f77b4', alpha=0.7, linewidth=0.8)
    axes[0].set_xlabel('Time (seconds of week)')
    axes[0].set_ylabel('Roll (deg)')
    axes[0].set_title(f'Roll\nMean={np.mean(roll):.4f}°, Std={np.std(roll):.4f}°')
    axes[0].grid(True, alpha=0.3)
    axes[0].axhline(y=np.mean(roll), color='red', linestyle='--', linewidth=1, alpha=0.5)

    # Pitch
    axes[1].plot(time_axis, pitch, color='#ff7f0e', alpha=0.7, linewidth=0.8)
    axes[1].set_xlabel('Time (seconds of week)')
    axes[1].set_ylabel('Pitch (deg)')
    axes[1].set_title(f'Pitch\nMean={np.mean(pitch):.4f}°, Std={np.std(pitch):.4f}°')
    axes[1].grid(True, alpha=0.3)
    axes[1].axhline(y=np.mean(pitch), color='red', linestyle='--', linewidth=1, alpha=0.5)

    # Heading
    axes[2].plot(time_axis, heading, color='#2ca02c', alpha=0.7, linewidth=0.8)
    axes[2].set_xlabel('Time (seconds of week)')
    axes[2].set_ylabel('Heading (deg)')
    axes[2].set_title(f'Heading\nMean={np.mean(heading):.4f}°, Std={np.std(heading):.4f}°')
    axes[2].grid(True, alpha=0.3)
    axes[2].axhline(y=np.mean(heading), color='red', linestyle='--', linewidth=1, alpha=0.5)

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"✅ Saved: {output_path}")

    print(f"\n===== Statistics ({label}) =====")
    print(f"Roll:    Mean={np.mean(roll):8.4f}°  Std={np.std(roll):8.4f}°  Range=[{np.min(roll):8.2f}°, {np.max(roll):8.2f}°]")
    print(f"Pitch:   Mean={np.mean(pitch):8.4f}°  Std={np.std(pitch):8.4f}°  Range=[{np.min(pitch):8.2f}°, {np.max(pitch):8.2f}°]")
    print(f"Heading: Mean={np.mean(heading):8.4f}°  Std={np.std(heading):8.4f}°  Range=[{np.min(heading):8.2f}°, {np.max(heading):8.2f}°]")
    print(f"Data points: {len(data)}")


def align_by_time(ref_data: np.ndarray, cmp_data: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Align data by time interpolation."""
    if len(ref_data) == 0 or len(cmp_data) == 0:
        return ref_data, cmp_data

    start_time = max(ref_data[0, 0], cmp_data[0, 0])
    end_time = min(ref_data[-1, 0], cmp_data[-1, 0])

    if end_time <= start_time:
        # No overlap, align by index
        return ref_data, cmp_data

    ref_mask = (ref_data[:, 0] >= start_time) & (ref_data[:, 0] <= end_time)
    ref_overlap = ref_data[ref_mask]

    if len(ref_overlap) == 0:
        return ref_data, cmp_data

    # Interpolate comparison data
    cmp_unique_times, unique_indices = np.unique(cmp_data[:, 0], return_index=True)
    if len(cmp_unique_times) == 0:
        return ref_data, cmp_data

    cmp_unique = cmp_data[np.sort(unique_indices)]

    cmp_roll = np.interp(ref_overlap[:, 0], cmp_unique[:, 0], cmp_unique[:, 1])
    cmp_pitch = np.interp(ref_overlap[:, 0], cmp_unique[:, 0], cmp_unique[:, 2])
    cmp_heading = np.interp(ref_overlap[:, 0], cmp_unique[:, 0], cmp_unique[:, 3])

    cmp_aligned = np.column_stack((ref_overlap[:, 0], cmp_roll, cmp_pitch, cmp_heading))
    return ref_overlap, cmp_aligned


def plot_attitude_comparison(
    ref_data: np.ndarray,
    cmp_data: np.ndarray,
    ref_label: str,
    cmp_label: str,
    output_path: Path,
) -> None:
    """Plot attitude comparison with difference analysis."""
    ref_aligned, cmp_aligned = align_by_time(ref_data, cmp_data)

    time_axis = time_axis_to_week_seconds(ref_aligned[:, 0])
    ref_roll = ref_aligned[:, 1]
    ref_pitch = ref_aligned[:, 2]
    ref_heading = ref_aligned[:, 3]

    cmp_roll = cmp_aligned[:, 1]
    cmp_pitch = cmp_aligned[:, 2]
    cmp_heading = cmp_aligned[:, 3]

    # Calculate differences
    diff_roll = cmp_roll - ref_roll
    diff_pitch = cmp_pitch - ref_pitch
    diff_heading = (cmp_heading - ref_heading + 180) % 360 - 180

    # Create figure
    fig, axes = plt.subplots(3, 2, figsize=(16, 12))
    fig.suptitle(f'Attitude Comparison: {cmp_label} vs {ref_label}', fontsize=16, fontweight='bold')

    # Roll comparison
    axes[0, 0].plot(time_axis, ref_roll, label=ref_label, alpha=0.7, linewidth=0.5)
    axes[0, 0].plot(time_axis, cmp_roll, label=cmp_label, alpha=0.7, linewidth=0.5)
    axes[0, 0].set_xlabel('Time (seconds of week)')
    axes[0, 0].set_ylabel('Roll (deg)')
    axes[0, 0].set_title('Roll Comparison')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)

    # Roll difference
    axes[0, 1].plot(time_axis, diff_roll, color='red', alpha=0.7, linewidth=0.5)
    axes[0, 1].axhline(y=0, color='black', linestyle='--', linewidth=1)
    axes[0, 1].set_xlabel('Time (seconds of week)')
    axes[0, 1].set_ylabel('Roll Difference (deg)')
    axes[0, 1].set_title(f'Roll Difference ({cmp_label} - {ref_label})\nMean={np.mean(diff_roll):.4f}°, Std={np.std(diff_roll):.4f}°')
    axes[0, 1].grid(True, alpha=0.3)

    # Pitch comparison
    axes[1, 0].plot(time_axis, ref_pitch, label=ref_label, alpha=0.7, linewidth=0.5)
    axes[1, 0].plot(time_axis, cmp_pitch, label=cmp_label, alpha=0.7, linewidth=0.5)
    axes[1, 0].set_xlabel('Time (seconds of week)')
    axes[1, 0].set_ylabel('Pitch (deg)')
    axes[1, 0].set_title('Pitch Comparison')
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)

    # Pitch difference
    axes[1, 1].plot(time_axis, diff_pitch, color='red', alpha=0.7, linewidth=0.5)
    axes[1, 1].axhline(y=0, color='black', linestyle='--', linewidth=1)
    axes[1, 1].set_xlabel('Time (seconds of week)')
    axes[1, 1].set_ylabel('Pitch Difference (deg)')
    axes[1, 1].set_title(f'Pitch Difference ({cmp_label} - {ref_label})\nMean={np.mean(diff_pitch):.4f}°, Std={np.std(diff_pitch):.4f}°')
    axes[1, 1].grid(True, alpha=0.3)

    # Heading comparison
    axes[2, 0].plot(time_axis, ref_heading, label=ref_label, alpha=0.7, linewidth=0.5)
    axes[2, 0].plot(time_axis, cmp_heading, label=cmp_label, alpha=0.7, linewidth=0.5)
    axes[2, 0].set_xlabel('Time (seconds of week)')
    axes[2, 0].set_ylabel('Heading (deg)')
    axes[2, 0].set_title('Heading Comparison')
    axes[2, 0].legend()
    axes[2, 0].grid(True, alpha=0.3)

    # Heading difference
    axes[2, 1].plot(time_axis, diff_heading, color='red', alpha=0.7, linewidth=0.5)
    axes[2, 1].axhline(y=0, color='black', linestyle='--', linewidth=1)
    axes[2, 1].set_xlabel('Time (seconds of week)')
    axes[2, 1].set_ylabel('Heading Difference (deg)')
    axes[2, 1].set_title(f'Heading Difference ({cmp_label} - {ref_label})\nMean={np.mean(diff_heading):.4f}°, Std={np.std(diff_heading):.4f}°')
    axes[2, 1].grid(True, alpha=0.3)

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"✅ Saved: {output_path}")

    print(f"\n===== Difference Statistics ({cmp_label} - {ref_label}) =====")
    print(f"Roll:    Mean={np.mean(diff_roll):8.4f}°  Std={np.std(diff_roll):8.4f}°  Max={np.max(np.abs(diff_roll)):8.4f}°")
    print(f"Pitch:   Mean={np.mean(diff_pitch):8.4f}°  Std={np.std(diff_pitch):8.4f}°  Max={np.max(np.abs(diff_pitch)):8.4f}°")
    print(f"Heading: Mean={np.mean(diff_heading):8.4f}°  Std={np.std(diff_heading):8.4f}°  Max={np.max(np.abs(diff_heading)):8.4f}°")
    print(f"Aligned data points: {len(ref_aligned)}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Plot attitude data from standard format files",
        epilog="""
Examples:
  # Single file plot
  python plot_attitude.py input1.txt

  # Compare two files (first as reference)
  python plot_attitude.py input1.txt input2.txt

  # Multiple files comparison
  python plot_attitude.py input1.txt input2.txt input3.txt -r 1

  # Custom output path
  python plot_attitude.py input1.txt input2.txt -o comparison.png

  # Multiple comparisons (each file vs reference)
  python plot_attitude.py ref.txt sol1.txt sol2.txt sol3.txt -r 0 -o plots/
        """,
    )
    parser.add_argument(
        "files",
        nargs="+",
        type=str,
        help="Input standard format files",
    )
    parser.add_argument(
        "-r",
        "--reference",
        type=int,
        default=0,
        help="Reference file index (default: 0, first file)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("attitude_comparison.png"),
        help="Output image path (default: attitude_comparison.png)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if len(args.files) < 1:
        print("❌ Error: Need at least one input file", file=__import__("sys").stderr)
        raise SystemExit(1)

    if args.reference < 0 or args.reference >= len(args.files):
        print(f"❌ Error: Reference index {args.reference} out of range", file=__import__("sys").stderr)
        raise SystemExit(1)

    # Read all files
    file_data = []
    file_labels = []

    for file_path in args.files:
        path = Path(file_path)
        if not path.exists():
            print(f"❌ Error: File not found: {path}", file=__import__("sys").stderr)
            raise SystemExit(1)

        print(f"📖 Reading: {path}")
        data = read_standard_file(path)

        if len(data) == 0:
            print(f"⚠️  Warning: No valid data in {path}", file=__import__("sys").stderr)
            continue

        print(f"  Loaded {len(data)} data points")
        file_data.append(data)
        file_labels.append(path.stem)

    if len(file_data) == 0:
        print("❌ Error: No valid data loaded", file=__import__("sys").stderr)
        raise SystemExit(1)

    # Single file mode
    if len(file_data) == 1:
        output_path = args.output if args.output.suffix else args.output / "attitude.png"
        print(f"\n{'='*60}")
        print(f"Plotting single file: {file_labels[0]}")
        print(f"{'='*60}")
        plot_attitude_sequence(file_data[0], file_labels[0], output_path)
        return

    # Comparison mode
    ref_data = file_data[args.reference]
    ref_label = file_labels[args.reference]

    output_dir = args.output.parent if args.output.name.endswith(('.png', '.pdf', '.jpg', '.jpeg')) else args.output
    output_ext = args.output.suffix if args.output.suffix else ".png"

    print(f"\n{'='*60}")
    print(f"Reference: {ref_label} (index {args.reference})")
    print(f"{'='*60}\n")

    # Generate comparisons
    for i, (data, label) in enumerate(zip(file_data, file_labels)):
        if i == args.reference:
            continue

        if len(file_data) == 2:
            output_path = args.output
        else:
            output_path = output_dir / f"{label}_vs_{ref_label}{output_ext}"

        print(f"{'='*60}")
        print(f"Comparing {i+1}/{len(file_data)}: {label} vs {ref_label}")
        print(f"{'='*60}")

        plot_attitude_comparison(ref_data, data, ref_label, label, output_path)
        print()

    print(f"{'='*60}")
    print(f"✅ Complete! Generated {len(file_data)-1} comparison plot(s)")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
