---
description: Scaffold a new Playwright + Databricks automation bot from the house template.
argument-hint: <bot-name>
allowed-tools: Bash(mkdir:*), Write, Read
---
Scaffold a new bot named **$1** under `bots/$1/` using our house patterns (see the
`playwright-rpa` and `databricks-job` skills). Create:

- `bots/$1/README.md` — what it does, inputs, schedule, failure/alert behavior.
- `bots/$1/config.example.toml` — env-driven config (host, account, paths) with
  placeholders only; no real values.
- `bots/$1/run.py` — entry point: read config from env, load the input source,
  apply business-rule gates, act via Playwright (driving Edge), snapshot-verify
  each unit, log OK|/FAIL| per unit.
- `bots/$1/gates.py` — business-rule gate functions, pure and unit-testable.
- `tests/test_$1_gates.py` — tests for the gate logic.

Follow the reliability rules: idempotent, guarded, QA-before-prod, no secrets on
disk. Then summarize what you created and the next manual step (wiring the schedule).
