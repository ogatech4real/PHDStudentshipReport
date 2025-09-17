"""
fridge_cycle_analysis.py
------------------------
Script for refrigerator cycle detection, feature extraction, and health indicator reporting.

Inputs:
    - A CSV file with columns ["Time", "Power"] in watts.
Outputs:
    - Fridge_Health_Summary.csv (daily metrics)
    - Figures: fridge_timeseries_cycles.png, cycle_duration_hist.png, on_power_box.png

Author: [Adewale Ogabi]
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# -------------------------------
# Configurable paths
# -------------------------------
DATA_FILE = Path(r"C:\ProjectFiles\taskB\Problem 3\last24h_fridge.csv")
OUT_DIR = Path(r"C:\ProjectFiles\taskB\Problem 3\Out")
OUT_DIR.mkdir(exist_ok=True, parents=True)


# -------------------------------
# Load and clean
# -------------------------------
def load_and_clean(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    # Standardise column names
    df.columns = [c.strip().lower() for c in df.columns]
    if "time" not in df.columns or "power" not in df.columns:
        raise ValueError("CSV must contain 'Time' and 'Power' columns")

    # Parse datetime
    df["time"] = pd.to_datetime(df["time"], errors="coerce")
    df = df.dropna(subset=["time"]).set_index("time").sort_index()

    # Clip negatives, resample to 1 min
    df["power"] = pd.to_numeric(df["power"], errors="coerce").fillna(0)
    df["power"] = df["power"].clip(lower=0)
    df = df.resample("1min").mean().fillna(0)
    return df


# -------------------------------
# Cycle detection
# -------------------------------
def detect_cycles(df: pd.DataFrame, q_on=0.6, q_off=0.4, min_cycle=3):
    """Detect compressor ON/OFF cycles using hysteresis thresholds."""
    P_on = df["power"].quantile(q_on)
    P_off = df["power"].quantile(q_off)

    state, cycles, current = 0, [], []

    for t, p in df["power"].items():
        if state == 0 and p > P_on:
            state, current = 1, [(t, p)]
        elif state == 1 and p < P_off:
            if len(current) >= min_cycle:
                cycles.append(pd.DataFrame(current, columns=["time", "power"]).set_index("time"))
            state, current = 0, []
        elif state == 1:
            current.append((t, p))

    return cycles, (P_on, P_off)


# -------------------------------
# Feature extraction
# -------------------------------
def extract_cycle_features(cycles):
    feats = []
    for c in cycles:
        dur = len(c)  # minutes
        energy = c["power"].sum() / 60.0  # Wh
        mean_p, max_p = c["power"].mean(), c["power"].max()
        feats.append([dur, energy, mean_p, max_p])
    return pd.DataFrame(feats, columns=["duration_min", "energy_Wh", "mean_W", "max_W"])


# -------------------------------
# Main
# -------------------------------
def main():
    df = load_and_clean(DATA_FILE)
    cycles, (P_on, P_off) = detect_cycles(df)
    feats = extract_cycle_features(cycles)

    # Health indicators
    T_window = (df.index[-1] - df.index[0]).total_seconds() / 3600
    duty = feats["duration_min"].sum() / (T_window * 60) * 100
    health = {
        "Window length (h)": round(T_window, 2),
        "Cycles detected": len(feats),
        "Duty cycle (%)": round(duty, 1),
        "Median cycle duration (min)": feats["duration_min"].median(),
        "Max cycle duration (min)": feats["duration_min"].max(),
        "Median ON power (W)": feats["mean_W"].median(),
        "Peak power (p95, W)": feats["max_W"].quantile(0.95),
        "Daily energy (kWh)": round(df["power"].sum() / 60 / 1000, 3),
        "Thresholds (on/off, W)": (round(P_on, 1), round(P_off, 1))
    }
    pd.DataFrame([health]).to_csv(OUT_DIR / "Fridge_Health_Summary.csv", index=False)
    print("[OK] Wrote Fridge_Health_Summary.csv")

    # Plots
    plt.figure(figsize=(12, 4))
    plt.plot(df.index, df["power"], label="Power")
    for c in cycles:
        plt.fill_between(c.index, 0, c["power"], color="orange", alpha=0.3)
    plt.title("Fridge Power with Detected Cycles")
    plt.ylabel("W")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "fridge_timeseries_cycles.png")
    plt.close()

    feats["duration_min"].plot.hist(bins=20, color="skyblue")
    plt.title("Compressor Cycle Duration")
    plt.xlabel("Minutes")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "cycle_duration_hist.png")
    plt.close()

    feats["mean_W"].plot.box()
    plt.title("ON Power Distribution")
    plt.ylabel("W")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "on_power_box.png")
    plt.close()


if __name__ == "__main__":
    main()
