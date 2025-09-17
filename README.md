# AI-Driven Maintenance Optimisation for Minigrid – PhD Studentship Report

# 

# This repository contains the full codebase, figures, and outputs used in the PhD Studentship Screening Exercise Report (Task B) by Adewale Ogabi.

# It is structured into three main problems, each demonstrating reproducible workflows for IoT telemetry analysis, data fusion, and predictive maintenance.

# 

# 📂 Repository Structure

# PHDStudentshipReport/

# │

# ├── Problem1\_AppliancePatterns/

# │   ├── light\_audit\_summary.py

# │   ├── single\_appliance\_analysis.py

# │   ├── figures/

# │   └── outputs/

# │

# ├── Problem2\_PV\_BatterySizing/

# │   ├── household\_energy\_demand.py

# │   ├── solar\_resource\_estimation.py

# │   ├── pv\_sizing.py

# │   ├── figures/

# │   └── outputs/

# │

# ├── Problem3\_RefrigeratorMaintenance/

# │   ├── fridge\_cycle\_detection.py

# │   ├── fridge\_anomaly\_detection.py

# │   ├── figures/

# │   └── outputs/

# │

# └── README.md

# 

# 📘 Problem 1: Identifying Household Appliance Usage Patterns

# 

# Objective: Analyse high-frequency appliance telemetry to extract behavioural signatures.

# 

# Scripts

# 

# light\_audit\_summary.py – Generates a dataset-wide audit (rows, coverage, min/mean/max power).

# 

# single\_appliance\_analysis.py – Produces appliance heatmaps and sample-day time series.

# 

# Key Outputs

# 

# Figures: Appliance heatmaps (washing\_machine\_343\_heatmap.png, fridge\_284\_heatmap.png) and sample-day plots.

# 

# Outputs: Light\_Audit\_Summary.csv

# 

# 📘 Problem 2: Data Fusion and PV–Battery Sizing

# 

# Objective: Fuse appliance-level load data with NASA POWER irradiance products to size a household PV–battery system.

# 

# Scripts

# 

# household\_energy\_demand.py – Computes daily appliance and household loads (kWh).

# 

# solar\_resource\_estimation.py – Processes NASA POWER irradiance CSV to compute GHI and daily totals.

# 

# pv\_sizing.py – Estimates PV area/capacity for PR = 0.70–0.85 and runs sensitivity analysis.

# 

# Key Outputs

# 

# Figures:

# 

# ApplianceEnergy.png – Stacked appliance energy contributions.

# 

# PV\_PR\_Sensitivity.png – PV capacity sensitivity to PR.

# 

# Outputs:

# 

# load\_summary.csv – Household demand summary.

# 

# daily\_ghi.csv – Processed NASA GHI.

# 

# pv\_sizing\_results.csv – PV sizing metrics.

# 

# 📘 Problem 3: Predictive Maintenance for Refrigerator

# 

# Objective: Detect abnormal refrigerator behaviour using rule-based thresholds and anomaly detection.

# 

# Scripts

# 

# fridge\_cycle\_detection.py – Performs preprocessing, hysteresis ON/OFF detection, and cycle segmentation.

# 

# fridge\_anomaly\_detection.py – Computes health indicators, applies anomaly rules, outputs summaries.

# 

# Key Outputs

# 

# Figures:

# 

# fridge\_timeseries\_cycles.png – Compressor cycles shaded on time-series.

# 

# cycle\_duration\_hist.png – Histogram of cycle durations.

# 

# on\_power\_box.png – ON power distribution.

# 

# fridge\_anomalies.png – Anomalies flagged.

# 

# Outputs:

# 

# Fridge\_Health\_Summary.csv – Daily health indicators.

# 

# Problem3\_Fridge\_Anomalies.csv – Flagged anomalies.

# 

# ⚙️ Requirements

# 

# Python 3.9+

# 

# Dependencies: pandas, numpy, matplotlib, seaborn, tensorflow (for ML-based anomaly detection).

# 

# Install via:

# 

# pip install -r requirements.txt

# 

# 📖 Usage

# 

# Each script can be run independently. Example:

# 

# \# Run light audit

# python Problem1\_AppliancePatterns/light\_audit\_summary.py --src data/raw --out data/out

# 

# \# Run fridge anomaly detection

# python Problem3\_RefrigeratorMaintenance/fridge\_anomaly\_detection.py --src data/fridge.csv --out outputs/

# 

# 

# Outputs will be written to the respective outputs/ directories.

# 

# 📑 Citation

# 

# If you use this codebase in your research, please cite the GitHub repo:

# 

# @misc{ogabi2025phdreport,

# &nbsp; author       = {Adewale Ogabi},

# &nbsp; title        = {AI-Driven Maintenance Optimisation for Minigrid – PhD Studentship Report},

# &nbsp; year         = {2025},

# &nbsp; url          = {https://github.com/ogatech4real/PHDStudentshipReport}

# }

# 

# 👨‍💻 Author

# 

# Adewale Ogabi

# PhD Candidate – Birmingham City University

# Research Area: AI-Driven Maintenance Optimisation for Minigrids

