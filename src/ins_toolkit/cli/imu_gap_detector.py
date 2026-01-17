#!/usr/bin/env python3
import argparse
from pathlib import Path
import sys


def analyze_imu_timestamps(
    input_path: Path, ideal_freq: float | None = None, output_prefix: Path | None = None
):
    """Analyze timestamp intervals from the first column of a file.

    Args:
        input_path: Path to the input file (first column must be timestamps).
        ideal_freq: Ideal frequency in Hz to calculate gap counts.
        output_prefix: Prefix for the output files.
    """
    if output_prefix is None:
        output_prefix = input_path.parent / input_path.stem

    output_original = Path(f"{output_prefix}_dt.txt")
    output_sorted = Path(f"{output_prefix}_dt_sorted.txt")

    ideal_dt = 1.0 / ideal_freq if ideal_freq else None

    data = []
    try:
        with open(input_path, "r") as f:
            # Read first line to detect header
            first_line = f.readline()
            if not first_line:
                print("Error: Input file is empty.")
                return

            # Check if first line is a header (starts with non-digit character)
            stripped_first = first_line.strip()
            if stripped_first and not (
                stripped_first[0].isdigit() or stripped_first[0] == "-"
            ):
                # It's a header, continue to data
                pass
            else:
                # Not a header, seek back to start
                f.seek(0)

            prev_time = None
            for line in f:
                line = line.strip()
                if not line or line.startswith(("%", "#")):
                    continue

                parts = line.split()
                if not parts:
                    continue

                try:
                    # Always take the first column as the timestamp
                    timestamp = float(parts[0])
                    dt = 0.0
                    gap_count = 0.0
                    if prev_time is not None:
                        dt = timestamp - prev_time
                        if ideal_dt:
                            gap_count = dt / ideal_dt

                    data.append({"time": timestamp, "dt": dt, "gap_count": gap_count})
                    prev_time = timestamp
                except (ValueError, IndexError):
                    # Silently skip lines that don't have a numeric first column
                    continue
    except FileNotFoundError:
        print(f"Error: File not found: {input_path}")
        return

    if not data:
        print("No valid numeric data found in the first column.")
        return

    # Helper to write results
    def write_results(file_path, entries):
        with open(file_path, "w") as f:
            header = f"{'Timestamp':>20} {'dt':>15}"
            if ideal_dt:
                header += f" {'GapCount':>12}"
            f.write(header + "\n")

            for entry in entries:
                row = f"{entry['time']:20.9f} {entry['dt']:15.9f}"
                if ideal_dt:
                    row += f" {entry['gap_count']:12.2f}"
                f.write(row + "\n")

    # Write original order
    write_results(output_original, data)

    # Write sorted order (descending by absolute dt)
    sorted_data = sorted(
        data[1:] if len(data) > 1 else data, key=lambda x: abs(x["dt"]), reverse=True
    )
    write_results(output_sorted, sorted_data)

    print(f"Analysis complete.")
    print(f"Original order saved to: {output_original}")
    print(f"Sorted order saved to: {output_sorted}")


def main():
    parser = argparse.ArgumentParser(
        description="Analyze timestamp intervals from the first column of a file"
    )
    parser.add_argument(
        "input", type=Path, help="Input file (first column as timestamp)"
    )
    parser.add_argument(
        "--freq", type=float, help="Ideal frequency in Hz to calculate gap counts"
    )
    parser.add_argument(
        "-o", "--output", type=Path, help="Output prefix (default: input filename)"
    )

    args = parser.parse_args()

    try:
        analyze_imu_timestamps(args.input, args.freq, args.output)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
