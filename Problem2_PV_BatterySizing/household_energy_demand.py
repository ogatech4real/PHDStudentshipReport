"""
Usage:
  python household_energy_demand.py
Compute daily household appliance energy demand.

- Loads selected appliance CSV files (Time, Power).
- Resamples to 1-minute intervals.
- Computes daily energy (Wh) per appliance.
- Aggregates to total household daily demand.
- Outputs summary table for LaTeX.

  Author: [Adewale Ogabi]
"""

import pandas as pd
from pathlib import Path

# --------------------------
# Config: file paths
# --------------------------
appliance_files = {
    "Fridge": r"C:\ProjectFiles\taskB\problem2 data\fridge_284.csv",
    "Washing Machine": r"C:\ProjectFiles\taskB\problem2 data\washing_machine_343.csv",
    "Boiler": r"C:\ProjectFiles\taskB\problem2 data\boiler_226.csv",
    "Vacuum Cleaner": r"C:\ProjectFiles\taskB\problem2 data\vacuum_236.csv",
}

# --------------------------
# Helper: load and clean
# --------------------------
def load_and_clean(file_path):
    df = pd.read_csv(file_path)
    df = df.rename(columns={c: str(c).strip() for c in df.columns})

    # detect time and power
    time_col = next(c for c in df.columns if c.lower() in ["time", "timestamp", "date", "datetime"])
    power_col = next(c for c in df.columns if str(c).lower().startswith("power"))

    # parse time and numeric power
    df["Time"] = pd.to_datetime(df[time_col], errors="coerce")
    df["Power"] = pd.to_numeric(df[power_col], errors="coerce").clip(lower=0)

    # drop bad rows and keep only relevant columns
    df = df.dropna(subset=["Time", "Power"])[["Time", "Power"]].set_index("Time").sort_index()

    # resample only the Power column to 1-minute averages
    df = df.resample("1min").mean(numeric_only=True).fillna(0)

    return df


# --------------------------
# Compute daily energy
# --------------------------
energy_summary = []

for appliance, path in appliance_files.items():
    df = load_and_clean(path)

    # Daily energy (Wh): sum of power per minute ÷ 60
    daily_energy = df["Power"].resample("1D").sum() / 60.0

    # Convert to kWh
    mean_kWh = daily_energy.mean() / 1000.0

    energy_summary.append({
        "Appliance": appliance,
        "Mean Daily Energy (kWh)": round(mean_kWh, 2),
    })

# --------------------------
# Create summary table
# --------------------------
df_summary = pd.DataFrame(energy_summary)

# Compute total and percentage shares
total = df_summary["Mean Daily Energy (kWh)"].sum()
df_summary["Share (%)"] = (df_summary["Mean Daily Energy (kWh)"] / total * 100).round(0)

# Append total row
df_summary.loc[len(df_summary)] = ["Total", round(total, 2), 100]

print(df_summary)

# Save for LaTeX
out_path = Path(r"C:\ProjectFiles\taskB\data\out\load_summary.csv")
out_path.parent.mkdir(parents=True, exist_ok=True)
df_summary.to_csv(out_path, index=False)
print(f"[OK] Wrote {out_path}")
