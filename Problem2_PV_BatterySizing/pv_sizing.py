# pv_sizing.py
"""
PV sizing script for Problem 2.
- Reads daily GHI (kWh/m^2/day) from solar_resource_estimation.py output.
- Computes daily PV energy yield per m^2.
- Estimates PV array area and capacity for a given household load.
- Outputs sensitivity results for performance ratios.

Author: [Adewale Ogabi]
"""

import pandas as pd
from pathlib import Path

# ----------------------------
# Input/output paths
# ----------------------------
IN = Path(r"C:\ProjectFiles\taskB\problem2 data\out\daily_ghi.csv")
OUT = Path(r"C:\ProjectFiles\taskB\problem2 data\out")
OUT.mkdir(parents=True, exist_ok=True)

# ----------------------------
# Parameters
# ----------------------------
eta_pv = 0.20                  # module efficiency
PR_values = [0.70, 0.75, 0.80, 0.85]  # performance ratios
E_load_day = 1.25              # household daily load (kWh/day)
ghi_min = 0.157                # worst-case daily GHI (kWh/m^2/day)

# ----------------------------
# PV sizing computation
# ----------------------------
results = []
for PR in PR_values:
    E_pv_m2 = ghi_min * eta_pv * PR               # kWh/m^2/day
    area = E_load_day / E_pv_m2                   # m^2 required
    capacity_kwp = area * eta_pv * 1.0            # kWp (assuming 1 m^2 ≈ 1 kW/5m^2 ≈ 0.2 kWp/m^2)
    results.append([PR, E_pv_m2, area, capacity_kwp])

df = pd.DataFrame(results, columns=["PR", "E_pv_m2 (kWh/m2/day)", "PV Area (m2)", "PV Capacity (kWp)"])

# ----------------------------
# Save outputs
# ----------------------------
out_csv = OUT / "pv_sizing_results.csv"
df.to_csv(out_csv, index=False)
print(f"[OK] PV sizing results saved to {out_csv}\n")
print(df.to_string(index=False))
