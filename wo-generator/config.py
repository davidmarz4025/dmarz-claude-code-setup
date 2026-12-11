"""Configuration for the Mechanical Work Order generator.

Everything environment-specific comes from env vars. Nothing employer-specific is
hardcoded. In production, WO_OUTPUT_ROOT points at the output folder.
"""
import os
from pathlib import Path

# Build cars in repair scope: from mechanical-in-progress through green tag.
STATUS_FILTER = os.getenv("WO_STATUS_FILTER", "W/MECH,GT").split(",")

# "local" = offline CSV (for demo/review); "databricks" = serving table.
DATA_SOURCE = os.getenv("WO_DATA_SOURCE", "local")

OUTPUT_ROOT = Path(os.getenv("WO_OUTPUT_ROOT", "./Work Orders"))
STATE_DIR = Path(os.getenv("WO_STATE_DIR", "./_state"))
LOG_DIR = Path(os.getenv("WO_LOG_DIR", "./_logs"))

# Databricks (used only when DATA_SOURCE=databricks); read from env, never hardcode.
DBX_HOST = os.getenv("DATABRICKS_HOST", "")
DBX_HTTP_PATH = os.getenv("DATABRICKS_HTTP_PATH", "")
DBX_TOKEN = os.getenv("DATABRICKS_TOKEN", "")
BOM_TABLE = os.getenv("WO_BOM_TABLE", "ops.serving.mechanical_bom")
