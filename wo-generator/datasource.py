"""Data access for work-order generation.

A DataSource yields the mechanical BOM lines for a car. The Databricks source reads
the serving table; the local source reads a CSV so the app runs offline for review.
Hosts and tokens come from env, never hardcoded.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from typing import Protocol

import config


@dataclass(frozen=True)
class BomLine:
    car: str
    line_no: str
    part_number: str
    description: str
    quantity: float

    @property
    def key(self) -> str:
        # Stable identity for a BOM line, used for daily revision diffing.
        return f"{self.line_no}|{self.part_number}"


class DataSource(Protocol):
    def bom_for_car(self, car: str) -> list[BomLine]: ...
    def cars_in_scope(self, requested: list[str]) -> list[str]: ...


class LocalCsvSource:
    """Offline source backed by data/bom_sample.csv (synthetic data)."""

    def __init__(self, path: str = "data/bom_sample.csv") -> None:
        self._rows: list[BomLine] = []
        self._status: dict[str, str] = {}
        with open(path, newline="") as fh:
            for r in csv.DictReader(fh):
                self._rows.append(
                    BomLine(r["car"], r["line_no"], r["part_number"],
                            r["description"], float(r["quantity"]))
                )
                self._status[r["car"]] = r.get("status", "")

    def bom_for_car(self, car: str) -> list[BomLine]:
        return [b for b in self._rows if b.car == car]

    def cars_in_scope(self, requested: list[str]) -> list[str]:
        return [c for c in requested
                if c in self._status and self._status[c] in config.STATUS_FILTER]


class DatabricksSource:
    """Reads the mechanical BOM serving table via the Databricks SQL connector."""

    def __init__(self) -> None:
        from databricks import sql  # lazy import so the demo runs without it
        self._conn = sql.connect(
            server_hostname=config.DBX_HOST,
            http_path=config.DBX_HTTP_PATH,
            access_token=config.DBX_TOKEN,
        )

    def bom_for_car(self, car: str) -> list[BomLine]:
        q = (f"SELECT car, line_no, part_number, description, quantity "
             f"FROM {config.BOM_TABLE} WHERE car = ? ORDER BY line_no")
        with self._conn.cursor() as cur:
            cur.execute(q, [car])
            return [BomLine(*row) for row in cur.fetchall()]

    def cars_in_scope(self, requested: list[str]) -> list[str]:
        marks = ",".join("?" for _ in requested)
        status_marks = ",".join("?" for _ in config.STATUS_FILTER)
        q = (f"SELECT DISTINCT car FROM {config.BOM_TABLE} "
             f"WHERE car IN ({marks}) AND status IN ({status_marks})")
        with self._conn.cursor() as cur:
            cur.execute(q, requested + config.STATUS_FILTER)
            return [row[0] for row in cur.fetchall()]


def get_source() -> DataSource:
    return DatabricksSource() if config.DATA_SOURCE == "databricks" else LocalCsvSource()
