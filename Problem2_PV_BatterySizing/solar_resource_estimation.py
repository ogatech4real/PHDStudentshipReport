# solar_resource_estimation.py
"""
Solar resource estimation script for Problem 2.
- Reads NASA POWER irradiance CSV.
- Computes Global Horizontal Irradiance (GHI).
- Aggregates to daily totals.
- Writes processed outputs for analysis.

  Author: [Adewale Ogabi]
"""

import pandas as pd
import numpy as np
from pathlib import Path

# ----------------------------
# Input/output paths
# ----------------------------
RAW = Path(r"C:\ProjectFiles\taskB\problem2 data\POWER_Point_Hourly_20250101_20250630_054d57N_001d24W_UTC.csv")
OUT = Path(r"C:\ProjectFiles\taskB\problem2 data\out")
OUT.mkdir(parents=True, exist_ok=True)

# ----------------------------
# Load and clean data
# ----------------------------
df = pd.read_csv(RAW)

# Expect columns: "YEAR","MO","DY","HR","DNI","DHI","SZA"
df["datetime"] = pd.to_datetime(
    dict(year=df["YEAR"], month=df["MO"], day=df["DY"], hour=df["HR"])
)

# Replace missing values with NaN, ensure floats
for col in ["DNI", "DHI", "SZA"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# ----------------------------
# Compute Global Horizontal Irradiance (GHI)
# GHI = DHI + DNI * cos(zenith)
# ----------------------------
df["cosZ"] = np.cos(np.deg2rad(df["SZA"])).clip(lower=0)
df["GHI"] = df["DHI"] + df["DNI"] * df["cosZ"]

# ----------------------------
# Aggregate to daily totals (kWh/m^2/day)
# ----------------------------
df["date"] = df["datetime"].dt.date
daily = df.groupby("date")["GHI"].sum() / 1000.0  # Wh → kWh

# Save daily series
daily_out = OUT / "daily_ghi.csv"
daily.to_frame("GHI_kWhm2").to_csv(daily_out)

print(f"[OK] Wrote {daily_out}")

# Save descriptive stats
stats = daily.describe()
stats_out = OUT / "daily_ghi_stats.csv"
stats.to_csv(stats_out)

print(f"[OK] Daily GHI stats:\n{stats}")
