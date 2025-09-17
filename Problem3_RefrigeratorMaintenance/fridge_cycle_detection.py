# fridge_cycle_detection.py
"""
his script detects refrigerator compressor cycles from IoT telemetry.

Outputs:
- Fridge_Health_Summary.csv   : Daily summary indicators
- fridge_timeseries_cycles.png: Time-series with detected cycles shaded
- cycle_duration_hist.png     : Histogram of ON cycle durations
- on_power_box.png            : Distribution of ON power across cycles

Author: [Adewale Ogabi]
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ----------------------------
# Configurable paths
# ----------------------------
RAW = Path(r"C:\PHDStudentshipReport\Problem3_RefrigeratorMaintenance\last24h_fridge.csv")  # input CSV
OUT = Path(r"C:\PHDStudentshipReport\Problem3_RefrigeratorMaintenance\out")
OUT.mkdir(parents=True, exist_ok=True)

# ----------------------------
# Parameters
# ----------------------------
ON_THRESHOLD = 15   # W
OFF_THRESHOLD = 8   # W
MIN_CYCLE_MINUTES = 3  # minimum ON duration to qualify as a cycle

# ----------------------------
# Load and preprocess data
# ----------------------------
df = pd.read_csv(RAW)

# Expect columns: Time, Power
df["Time"] = pd.to_datetime(df["Time"], errors="coerce", utc=True)
df = df.set_index("Time").sort_index()
df["Power"] = pd.to_numeric(df["Power"], errors="coerce").clip(lower=0)

# Resample to 1-minute mean
df = df.resample("1min").mean().fillna(0)

# ----------------------------
# Cycle detection (hysteresis)
# ----------------------------
state = "OFF"
cycles = []
current_cycle = {"start": None, "end": None, "power": []}

for t, p in df["Power"].items():
    if state == "OFF" and p >= ON_THRESHOLD:
        # Start new cycle
        state = "ON"
        current_cycle = {"start": t, "end": None, "power": [p]}
    elif state == "ON":
        if p <= OFF_THRESHOLD:
            # End cycle
            state = "OFF"
            current_cycle["end"] = t
            current_cycle["duration_min"] = (current_cycle["end"] - current_cycle["start"]).total_seconds() / 60
            if current_cycle["duration_min"] >= MIN_CYCLE_MINUTES:
                current_cycle["mean_power"] = np.mean(current_cycle["power"])
                current_cycle["max_power"] = np.max(current_cycle["power"])
                current_cycle["energy_Wh"] = np.sum(current_cycle["power"]) / 60
                cycles.append(current_cycle)
        else:
            # Still ON
            current_cycle["power"].append(p)

# Convert to DataFrame
cycles_df = pd.DataFrame(cycles)

# ----------------------------
# Health indicators (24h window)
# ----------------------------
window_hours = (df.index[-1] - df.index[0]).total_seconds() / 3600
duty_cycle = 100 * cycles_df["duration_min"].sum() / (window_hours * 60)

health_summary = {
    "Window length (h)": round(window_hours, 2),
    "Cycles detected": len(cycles_df),
    "Duty cycle (%)": round(duty_cycle, 1),
    "Median cycle duration (min)": round(cycles_df["duration_min"].median(), 1),
    "Max cycle duration (min)": round(cycles_df["duration_min"].max(), 1),
    "Median ON power (W)": round(cycles_df["mean_power"].median(), 1),
    "Peak power (p95, W)": round(np.percentile(cycles_df["max_power"], 95), 1),
    "Daily energy (kWh)": round(cycles_df["energy_Wh"].sum() / 1000, 3),
    "Thresholds (on/off, W)": f"({ON_THRESHOLD} / {OFF_THRESHOLD})",
}

# Save health summary
health_out = OUT / "Fridge_Health_Summary.csv"
pd.DataFrame([health_summary]).to_csv(health_out, index=False)
print(f"[OK] Wrote {health_out}")

# ----------------------------
# Diagnostic plots
# ----------------------------
# Time-series with cycles
plt.figure(figsize=(12, 4))
plt.plot(df.index, df["Power"], label="Power (W)", color="black", linewidth=0.8)
for _, row in cycles_df.iterrows():
    plt.axvspan(row["start"], row["end"], color="red", alpha=0.3)
plt.title("Fridge Power Trace with Detected Cycles")
plt.xlabel("Time")
plt.ylabel("Power (W)")
plt.legend()
plt.tight_layout()
plt.savefig(OUT / "fridge_timeseries_cycles.png")
plt.close()

# Histogram of cycle durations
plt.figure(figsize=(6, 4))
plt.hist(cycles_df["duration_min"], bins=15, color="skyblue", edgecolor="black")
plt.title("Histogram of Cycle Durations")
plt.xlabel("Duration (minutes)")
plt.ylabel("Count")
plt.tight_layout()
plt.savefig(OUT / "cycle_duration_hist.png")
plt.close()

# Boxplot of ON power
plt.figure(figsize=(6, 4))
plt.boxplot(cycles_df["mean_power"], vert=True)
plt.title("Distribution of Mean ON Power")
plt.ylabel("Power (W)")
plt.tight_layout()
plt.savefig(OUT / "on_power_box.png")
plt.close()

print("[OK] Generated plots and health summary.")
