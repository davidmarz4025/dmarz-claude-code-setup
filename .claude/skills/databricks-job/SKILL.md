---
name: databricks-job
description: Scaffold and debug Databricks jobs in the medallion pattern (bronze to silver to gold). Use when creating or fixing a PySpark/SQL/Python pipeline, wiring a scheduled job, or making a load idempotent and alertable.
---

# Databricks job

Use when the task is building, scheduling, or debugging a Databricks pipeline.

## Layout
- bronze: raw landed data, append-only, no transforms.
- silver: cleaned / typed / deduped; one row per business key.
- gold: serving tables the dashboards read.

## Rules
1. Idempotent writes: MERGE on the business key or overwrite a partition; never
   blind-append into silver/gold.
2. Guards before publish: row-count floor, delete-ratio ceiling, and a first-load
   guard so an empty or short source can't wipe a table.
3. Jobs: one task per layer, retries with backoff, alert on failure. Keep the
   schedule in the job definition, not in notebook cells.
4. Freshness: if bronze loads only overnight but the dashboard needs intraday, add
   a side feed that lands the delta and MERGEs it, rather than forcing the whole
   pipeline hourly.

## Debug checklist
- Is the failure data (bad source) or code? Check guard logs first.
- Did the schema drift? Compare silver schema to the incoming frame.
- Is the job reading stale bronze? Check the last successful load timestamp.
