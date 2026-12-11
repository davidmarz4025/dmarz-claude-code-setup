# Project context for Claude Code

## What this is
Data pipelines and unattended automation for rail-shop materials/operations:
Databricks (medallion: bronze -> silver -> gold), Python, SQL, and Playwright
browser automation against enterprise web apps (Oracle Fusion, Kaleris RailcarRX).

## Conventions
- Pipelines are idempotent: MERGE on the business key or overwrite a partition,
  never blind-append into silver/gold.
- Every load has guards: delete-ratio ceiling, row-count floor, first-load guard.
- Bots log OK|<unit> / FAIL|<unit> per unit of work. Failures alert; nothing
  silently passes.
- Everything is validated on the QA environment before it touches production.
- Browser automation drives the installed Microsoft Edge (managed-device
  Conditional Access), not bare Chromium.
- Never hardcode hosts, accounts, tokens, or business rules. Read them from
  environment variables or config; keep secrets off disk.

## Guardrails
- Do not write secrets or credentials to disk (enforced by the guard-secrets hook).
- Ask before destructive Databricks or filesystem operations.
- Prefer small, reviewable changes; run the pipeline-reviewer subagent before shipping.
