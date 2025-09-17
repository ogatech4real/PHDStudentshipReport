"""
fridge_anomaly_detection.py
---------------------------
Applies rule-based and autoencoder-based anomaly detection to fridge data.

Inputs:
    - A CSV file with columns ["Time", "Power"] in watts.
Outputs:
    - Problem3_Fridge_Anomalies.csv
    - Annotated fridge anomaly plot

Author: [Adewale Ogabi]
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense

# -------------------------------
# Config
# -------------------------------
DATA_FILE = Path(r"C:\PHDStudentshipReport\Problem3_RefrigeratorMaintenance\last24h_fridge.csv")
OUT_DIR = Path(r"C:\ProjectFiles\taskB\Problem 3\Out")
OUT_DIR.mkdir(exist_ok=True, parents=True)


# -------------------------------
# Load and clean
# -------------------------------
def load_and_clean(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [c.strip().lower() for c in df.columns]
    df["time"] = pd.to_datetime(df["time"], errors="coerce")
    df = df.dropna(subset=["time"]).set_index("time").sort_index()
    df["power"] = pd.to_numeric(df["power"], errors="coerce").fillna(0)
    df["power"] = df["power"].clip(lower=0)
    return df.resample("1min").mean().fillna(0)


# -------------------------------
# Rule-based anomalies
# -------------------------------
def rule_based_anomalies(df):
    mean_p = df["power"].mean()
    duty = (df["power"] > mean_p).mean() * 100
    rules = []

    if duty < 10 or duty > 70:
        rules.append(("Duty cycle out of range", df.index[0]))
    if (df["power"].rolling(120).mean().max() > 0) and (df["power"].rolling(120).mean().idxmax()):
        rules.append(("Extended ON > 2h", df.index[0]))
    return pd.DataFrame(rules, columns=["Rule", "Timestamp"])


# -------------------------------
# Autoencoder
# -------------------------------
def autoencoder_anomalies(df, threshold_quantile=0.95):
    X = df["power"].values.reshape(-1, 1)
    model = Sequential([Dense(16, activation="relu", input_shape=(1,)),
                        Dense(8, activation="relu"),
                        Dense(16, activation="relu"),
                        Dense(1)])
    model.compile(optimizer="adam", loss="mse")
    model.fit(X, X, epochs=10, batch_size=64, verbose=0)
    preds = model.predict(X, verbose=0).flatten()
    errors = np.abs(X.flatten() - preds)
    threshold = np.quantile(errors, threshold_quantile)
    anomaly_idx = df.index[errors > threshold]
    return pd.DataFrame({"Timestamp": anomaly_idx, "Error": errors[errors > threshold]})


# -------------------------------
# Main
# -------------------------------
def main():
    df = load_and_clean(DATA_FILE)
    rb = rule_based_anomalies(df)
    ae = autoencoder_anomalies(df)

    anomalies = pd.concat([rb, ae], ignore_index=True)
    anomalies.to_csv(OUT_DIR / "Problem3_Fridge_Anomalies.csv", index=False)
    print("[OK] Wrote Problem3_Fridge_Anomalies.csv")

    # Annotated plot
    plt.figure(figsize=(12, 4))
    plt.plot(df.index, df["power"], label="Power")
    for t in anomalies["Timestamp"]:
        plt.axvline(t, color="red", linestyle="--", alpha=0.5)
    plt.title("Fridge Power with Anomalies Flagged")
    plt.ylabel("W")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUT_DIR / "fridge_anomalies.png")
    plt.close()


if __name__ == "__main__":
    main()
