# Dataset Health Checker & Format Converter

A Python CLI tool built with Pandas and NumPy to inspect datasets, detect missing values and numeric outliers, filter rows with multi-rule logic, and convert between CSV, Excel, and JSON.

## Features
- **Load file:** Reads `.csv` (`utf-8` with `latin1` fallback), `.xlsx`, and `.json`.
- **Preview rows:** View the top or bottom `n` rows (defaults to 5).
- **Quick check report:** Reports dimensions, blank cell counts per column and row, column dtypes, and numeric outliers using `mean ± 2 * std` (`ddof=1`, filtering non-finite values with `np.isfinite`).
- **Filter rows:** Single-rule or combined `AND` / `OR` boolean masking across numeric and text columns via a reusable `MakeMask` helper (case-insensitive text matching).
- **Save / convert:** Exports either the original or filtered table to `.csv`, `.xlsx`, or `.json` (`orient="records", indent=2`).

## Setup & Run (Windows PowerShell)
```powershell
git clone https://github.com/berasusmit859-hash/dataset-health-checker.git
cd dataset-health-checker
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Place any `.csv`, `.xlsx`, or `.json` file in the project folder and load it via option **1** in the menu.