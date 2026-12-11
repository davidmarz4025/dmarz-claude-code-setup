"""Mechanical Work Order generator.

Modes:
  --mode weekly   Rebuild the full set for every car in the list (fresh issue).
  --mode daily    Reissue only cars that gained BOM lines overnight, highlighting the
                  new lines and replacing the prior file.

Flow: read a car list -> filter to repair scope -> pull each car's mechanical BOM from
the configured data source -> render a per-car WO (Cover / Mechanical / Additionals,
barcode on each) into a dated weekly folder -> combine into one single-sided packet.
Every car logs OK| / SKIP| / FAIL| so an unattended run is auditable.
"""
from __future__ import annotations

import argparse
import datetime as dt
import logging
from pathlib import Path

import config
import revisions
from combine import combine_pdfs
from datasource import get_source
from workorder import render_car_wo


def _setup_logging() -> None:
    config.LOG_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.FileHandler(config.LOG_DIR / f"wo_{dt.date.today():%Y%m%d}.log"),
            logging.StreamHandler(),
        ],
    )


def _read_cars(path: str) -> list[str]:
    return [ln.strip() for ln in Path(path).read_text().splitlines() if ln.strip()]


def _week_folder() -> Path:
    iso = dt.date.today().isocalendar()
    folder = config.OUTPUT_ROOT / f"{iso.year}-W{iso.week:02d}"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def run(mode: str, cars_file: str) -> int:
    _setup_logging()
    log = logging.getLogger("wo")
    source = get_source()
    requested = _read_cars(cars_file)
    cars = source.cars_in_scope(requested)
    log.info("mode=%s requested=%d in_scope=%d", mode, len(requested), len(cars))

    state = revisions.load_state()
    out_dir = _week_folder()
    built: list[Path] = []

    for car in cars:
        lines = source.bom_for_car(car)
        if not lines:
            log.warning("FAIL|%s|no BOM lines", car)
            continue

        if mode == "daily":
            added = revisions.new_lines(car, lines, state)
            if not added:
                log.info("SKIP|%s|no new lines", car)
                continue
            log.info("REVISE|%s|%d new lines", car, len(added))
        else:
            added = set()  # weekly full set: fresh issue, nothing highlighted

        out_path = out_dir / f"WO_{car}.pdf"
        try:
            render_car_wo(car, lines, out_path, new_keys=added)
            state[car] = {ln.key for ln in lines}
            built.append(out_path)
            log.info("OK|%s|%d lines -> %s", car, len(lines), out_path.name)
        except Exception as exc:  # noqa: BLE001 - log and keep the batch going
            log.exception("FAIL|%s|%s", car, exc)

    if built:
        combined = out_dir / f"COMBINED_{dt.date.today():%Y%m%d}.pdf"
        combine_pdfs(built, combined)
        log.info("COMBINED|%d cars -> %s", len(built), combined.name)

    revisions.save_state(state)
    log.info("DONE|built=%d", len(built))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Mechanical Work Order generator")
    ap.add_argument("--mode", choices=["daily", "weekly"], default="weekly")
    ap.add_argument("--cars", default="cars.sample.txt", help="path to the car list")
    args = ap.parse_args()
    return run(args.mode, args.cars)


if __name__ == "__main__":
    raise SystemExit(main())
