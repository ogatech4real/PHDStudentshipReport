"""
single-appliance analysis script.

This script is designed to:
  1. Load one appliance CSV file at a time.
  2. Standardise the data to Time (datetime index) and Power (Watts).
  3. Clean the data:
       - Clip negative values to zero.
       - Resample to 1-minute resolution for smoother analysis.
  4. Compute quick audit metrics (rows, time span, mean/min/max power).
  5. Generate two visualisations for reporting:
       - Heatmap of daily load profile (days × hours).
       - Annotated time-series plot for a representative single day.

Outputs:
  - A heatmap PNG file.
  - A sample day PNG file.
  - Printed audit metrics in the console.
# Insert appropriate path for input CSV files and Output folder
Examples:
    --file "C:/ProjectFiles/taskB/data/raw/boiler_226.csv"
  --out "C:/ProjectFiles/taskB/data/out"

  Author: [Adewale Ogabi]
"""

import argparse
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# ----------------------
# 1. Load and Clean Data
# ----------------------
def load_and_clean(path: Path) -> pd.DataFrame:
    """
    Load a CSV file, standardise columns, and resample to 1-minute intervals.
    """
    df = pd.read_csv(path)
    df = df.rename(columns={c: str(c).strip() for c in df.columns})

    # Detect time and power columns
    time_col = next((c for c in df.columns if c.lower() in ["time", "timestamp", "date", "datetime"]), None)
    power_col = next((c for c in df.columns if str(c).lower().startswith("power")), None)

    if time_col is None or power_col is None:
        raise ValueError(f"{path} does not contain both Time and Power columns")

    # Convert to datetime and numeric
    df["Time"] = pd.to_datetime(df[time_col], errors="coerce")
    df["Power"] = pd.to_numeric(df[power_col], errors="coerce").clip(lower=0)

    # Drop rows with missing values and set Time as index
    df = df.dropna(subset=["Time", "Power"]).set_index("Time").sort_index()

    # ✅ Keep only Power column to avoid resample errors
    df = df[["Power"]]

    # Resample to 1-minute resolution
    df = df.resample("1min").mean().fillna(0)

    return df


# ---------------------------
# 2. Quick Audit Computations
# ---------------------------
def audit_metrics(df: pd.DataFrame) -> dict:
    """
    Compute a few high-level audit metrics for quick inspection.
    """
    return {
        "rows": len(df),
        "start": df.index.min(),
        "end": df.index.max(),
        "mean_power": df["Power"].mean(),
        "max_power": df["Power"].max(),
        "min_power": df["Power"].min(),
        "median_sampling_interval_s": df.index.to_series().diff().dt.total_seconds().median()
    }


# --------------------
# 3. Plotting Routines
# --------------------
def plot_heatmap(df: pd.DataFrame, out: Path, label: str):
    """
    Generate a heatmap showing average power across hours of the day for each date.
    """
    # Add day and hour columns
    df_dayhour = df.copy()
    df_dayhour["date"] = df_dayhour.index.date
    df_dayhour["hour"] = df_dayhour.index.hour

    # Pivot into date × hour matrix (mean values)
    pivot = df_dayhour.groupby(["date", "hour"])["Power"].mean().unstack(fill_value=0)

    # Plot heatmap
    plt.figure(figsize=(12, 5))
    sns.heatmap(pivot.T, cmap="mako", cbar_kws={'label': 'Mean Power (W)'})
    plt.xlabel("Date")
    plt.ylabel("Hour of Day")
    plt.title(f"Daily Load Heatmap: {label}")
    plt.tight_layout()
    plt.savefig(out / f"{label}_heatmap.png", dpi=150)
    plt.close()


def plot_sample_day(df: pd.DataFrame, out: Path, label: str):
    """
    Generate a time-series plot for the first available day in the dataset.
    Includes mean and max lines for easy annotation.
    """
    # Pick the first complete day
    sample_date = df.index.normalize()[0]
    day_df = df[df.index.normalize() == sample_date]

    # Plot
    plt.figure(figsize=(12, 4))
    plt.plot(day_df.index, day_df["Power"], label="Power (W)")
    plt.axhline(day_df["Power"].mean(), color="red", ls="--", label="Mean Power")
    plt.axhline(day_df["Power"].max(), color="green", ls=":", label="Max Power")
    plt.title(f"Sample Day Profile: {label} ({sample_date})")
    plt.ylabel("Power (W)")
    plt.xlabel("Time of Day")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out / f"{label}_sample_day.png", dpi=150)
    plt.close()


# -------------------
# 4. Main Entry Point
# -------------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--file",
        default=r"C:\ProjectFiles\taskB\data\raw\washing_machine_343.csv",  # <-- change here for another appliance
        help="Path to a single appliance CSV file"
    )
    parser.add_argument(
        "--out",
        default=r"C:\ProjectFiles\taskB\data\out",  # <-- change here for output folder
        help="Output folder for figures"
    )
    args = parser.parse_args()

    # Paths
    path = Path(args.file)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    # Load and clean
    df = load_and_clean(path)

    # Print audit metrics
    audit = audit_metrics(df)
    print(f"Audit for {path.name}:")
    for k, v in audit.items():
        print(f"  {k}: {v}")

    # Generate plots
    label = path.stem
    plot_heatmap(df, out, label)
    plot_sample_day(df, out, label)


if __name__ == "__main__":
    main()
