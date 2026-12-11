# Mechanical Work Order Generator

A production Python application that builds per-car mechanical work orders from the
Databricks serving layer and prints them as a single-sided packet. This is a **redacted,
cleaned-up** version of the tool I run (no employer hosts, accounts, car numbers, or
proprietary rules — those come from env vars and synthetic sample data).

## What it does
- Reads a car list and filters to repair scope (mechanical-in-progress through green tag).
- Pulls each car's mechanical BOM from the configured data source.
- Renders a per-car WO PDF — **Cover / Mechanical / Additionals**, with a Code 128
  **barcode by the car number** on each sheet, a **Picked By** column, and 20 blank
  handwriting rows on the Additionals page (Issued Qty / Date / Picked By are filled on
  the floor).
- Writes to a **dated weekly folder** and combines all cars into one **single-sided packet**.
- **Daily revision mode**: diffs the current BOM against the last issued set, reissues only
  cars that gained lines, **highlights the new lines**, and replaces the prior file.
- Logs `OK| / SKIP| / FAIL|` per car so an unattended run is auditable.

## Design notes
- **Data source is swappable** (`datasource.py`): `DatabricksSource` reads the serving
  table via the Databricks SQL connector; `LocalCsvSource` reads `data/bom_sample.csv` so
  the app runs offline for review. Host/token come from env.
- Production renders from an Excel template; this repo uses **reportlab** so it's
  self-contained and runnable. Same inputs, same layout, same logic.
- Revision state is a small JSON file (`revisions.py`) — no database needed.

## Run it (offline, synthetic data)
```bash
pip install -r requirements.txt

# weekly full set — builds all in-scope cars
python wo_generator.py --mode weekly --cars cars.sample.txt

# daily revisions — add a line to data/bom_sample.csv, rerun, and only that car
# reissues with the new line highlighted
python wo_generator.py --mode daily --cars cars.sample.txt
```
Output lands in `Work Orders/<year>-W<week>/` with a `COMBINED_<date>.pdf`.

## Run it against Databricks
```bash
export WO_DATA_SOURCE=databricks
export DATABRICKS_HOST=...   DATABRICKS_HTTP_PATH=...   DATABRICKS_TOKEN=...
export WO_BOM_TABLE=ops.serving.mechanical_bom
python wo_generator.py --mode weekly --cars Cars.txt
```

## Scheduling (Windows)
`run_daily_revisions.bat` and `run_weekly_full_set.bat` are the Task Scheduler entry
points — daily revisions each morning, the full set weekly.

## Files
```
wo_generator.py     CLI + orchestration (modes, weekly folder, combine, logging)
datasource.py       DataSource interface + Databricks and local-CSV implementations
workorder.py        per-car PDF: cover / mechanical / additionals, barcode, highlights
revisions.py        daily-revision diff + JSON state
combine.py          merge per-car PDFs into one packet
run_*.bat           Windows Task Scheduler entry points
data/bom_sample.csv synthetic BOM for the offline demo
```
