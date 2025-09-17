"""
Quick Light Audit Summary for a folder of appliance CSVs.

Scans each CSV and reports:
  - file name
  - number of rows
  - start time
  - end time
  - min, max, mean power
--src "/path/to/csv_folder" --out "Light_Audit_Summary.csv"

  Author: [Adewale Ogabi]
"""

import argparse
from pathlib import Path
import pandas as pd
import numpy as np

def quick_audit(path: Path):
    try:
        df = pd.read_csv(path, nrows=5000)  # just peek first 5000 rows to save time
        df = df.rename(columns={c: str(c).strip() for c in df.columns})

        # detect time + power
        time_col = next((c for c in df.columns if c.lower() in ["time","timestamp","date","datetime"]), None)
        power_col = next((c for c in df.columns if str(c).lower().startswith("power")), None)

        if time_col is None or power_col is None:
            return {"File": path.name, "Rows": np.nan, "Start": None, "End": None,
                    "Min_W": np.nan, "Max_W": np.nan, "Mean_W": np.nan}

        # reload full file with only 2 needed columns
        df = pd.read_csv(path, usecols=[time_col, power_col])
        ts = pd.to_datetime(df[time_col], errors="coerce")
        pw = pd.to_numeric(df[power_col], errors="coerce").clip(lower=0)

        return {
            "File": path.name,
            "Rows": len(df),
            "Start": ts.min(),
            "End": ts.max(),
            "Min_W": pw.min(),
            "Max_W": pw.max(),
            "Mean_W": pw.mean()
        }
    except Exception as e:
        return {"File": path.name, "Rows": np.nan, "Start": None, "End": None,
                "Min_W": np.nan, "Max_W": np.nan, "Mean_W": np.nan}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=False, default=r"C:\ProjectFiles\taskB\data\raw")
    parser.add_argument("--out", default=r"C:\ProjectFiles\taskB\data\out\Light_Audit_Summary.csv")
    args = parser.parse_args()

    src = Path(args.src)
    csvs = sorted(src.rglob("*.csv"))

    audits = [quick_audit(p) for p in csvs]
    out_df = pd.DataFrame(audits)
    out_df.to_csv(args.out, index=False)
    print(f"[OK] Wrote {args.out}")

if __name__ == "__main__":
    main()
