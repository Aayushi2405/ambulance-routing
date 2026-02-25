"""
Dispatch Simulation Runner
Loads the emergency dataset, applies routing and dispatch logic to every record,
and writes results to output/dispatch_results.csv and output/dispatch_simulation.txt.
"""

import os
import pandas as pd

# Resolve paths relative to this script
BASE_DIR = os.path.join(os.path.dirname(__file__), "..")
INPUT_PATH = os.path.join(BASE_DIR, "dataset", "dispatch.csv")
OUTPUT_CSV = os.path.join(BASE_DIR, "output", "dispatch_results.csv")
OUTPUT_TXT = os.path.join(BASE_DIR, "output", "dispatch_simulation.txt")

# Import dispatch logic from sibling module
from dispatch_logic import process_record


def load_emergency_data(path: str) -> pd.DataFrame:
    """Read the CSV file into a pandas DataFrame."""
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Dataset not found at {path}. Run generate_emergency_data.py first."
        )
    df = pd.read_csv(path)
    print(f"[INFO] Loaded {len(df)} records from {path}")
    return df


def apply_dispatch_logic(df: pd.DataFrame) -> pd.DataFrame:
    """Apply routing and dispatch rules to each row and return a results DataFrame."""
    results = df.apply(
        lambda row: process_record(row.to_dict()), axis=1, result_type="expand"
    )
    # Sort by priority (High first) then by ETA (shortest first)
    results = results.sort_values(["Priority", "ETA_min"]).reset_index(drop=True)
    return results


def save_csv(df: pd.DataFrame, path: str) -> None:
    """Save the dispatch results DataFrame to a CSV file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    print(f"[INFO] Dispatch results saved to {path}")


def write_txt_report(df: pd.DataFrame, path: str) -> None:
    """Write a human-readable dispatch simulation report to a .txt file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)

    lines = []
    lines.append("=" * 70)
    lines.append("       EMERGENCY DISPATCH SIMULATION REPORT")
    lines.append("=" * 70)
    lines.append("")

    # --- Summary statistics ---
    total = len(df)
    high = df[df["Severity"] == "High"]
    medium = df[df["Severity"] == "Medium"]
    low = df[df["Severity"] == "Low"]

    lines.append("SUMMARY")
    lines.append("-" * 40)
    lines.append(f"  Total emergencies processed : {total}")
    lines.append(f"  High-severity cases         : {len(high)}")
    lines.append(f"  Medium-severity cases        : {len(medium)}")
    lines.append(f"  Low-severity cases           : {len(low)}")
    lines.append("")

    lines.append("AVERAGE ETA BY SEVERITY")
    lines.append("-" * 40)
    for sev, grp in [("High", high), ("Medium", medium), ("Low", low)]:
        if len(grp) > 0:
            avg_eta = grp["ETA_min"].mean()
            avg_dist = grp["Route_Distance_km"].mean()
            lines.append(f"  {sev:8s} -> Avg ETA: {avg_eta:6.1f} min  |  Avg Route: {avg_dist:6.1f} km")
    lines.append("")

    # --- Prioritization explanation ---
    lines.append("PRIORITIZATION RULES")
    lines.append("-" * 40)
    lines.append("  Priority 1 (High)   -> Nearest Hospital, 80 km/h (lights & sirens)")
    lines.append("  Priority 2 (Medium) -> Available Ambulance, 60 km/h (priority driving)")
    lines.append("  Priority 3 (Low)    -> Waiting Queue, 40 km/h (normal traffic)")
    lines.append("  Records are sorted by priority, then by shortest ETA.")
    lines.append("")

    # --- Per-record details ---
    lines.append("DISPATCH DETAILS (sorted by priority & ETA)")
    lines.append("=" * 70)

    for _, row in df.iterrows():
        lines.append(
            f"  ID {int(row['ID']):>4d}  |  Severity: {row['Severity']:6s}  |  Priority: {int(row['Priority'])}"
        )
        lines.append(
            f"         Patient  : ({row['Patient_Lat']:.4f}, {row['Patient_Lon']:.4f})"
        )
        lines.append(
            f"         Hospital : {row['Hospital']}"
        )
        lines.append(
            f"         Route    : {row['Route_Distance_km']:.2f} km  @ {int(row['Speed_kmh'])} km/h"
        )
        lines.append(
            f"         ETA      : {row['ETA_min']:.1f} min"
        )
        lines.append(
            f"         Assigned : {row['Assigned_To']}"
        )
        lines.append("-" * 70)

    lines.append("")
    lines.append("END OF REPORT")

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[INFO] Simulation report saved to {path}")


def main():
    """Run the full dispatch simulation pipeline."""
    # Step 1 — Load data
    emergency_df = load_emergency_data(INPUT_PATH)

    # Step 2 — Apply routing + dispatch logic (sorted by priority)
    results_df = apply_dispatch_logic(emergency_df)

    # Step 3 — Save CSV results
    save_csv(results_df, OUTPUT_CSV)

    # Step 4 — Write human-readable .txt report
    write_txt_report(results_df, OUTPUT_TXT)

    # Step 5 — Print summary to console
    print("\n=== Dispatch Simulation Summary ===")
    print(results_df.head(10).to_string(index=False))
    print(f"\nTotal records processed: {len(results_df)}")


if __name__ == "__main__":
    main()
