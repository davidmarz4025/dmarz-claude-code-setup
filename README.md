# Claude Code Engineering Setup — David Martinez

This is my working Claude Code configuration: the Skills, subagent, hooks, settings,
slash command, and MCP wiring I use to build and operate data pipelines and unattended
automation every day.

It is a **redacted** copy of my real setup. No employer hostnames, service accounts,
credentials, or proprietary business rules live here — they're replaced with environment
variables and placeholders. The structure, patterns, and reasoning are exactly what I run.

The point isn't volume. Each piece exists because I hit a real problem and wanted Claude
Code to solve it the same way every time.

## File tree

```
.
├── CLAUDE.md                        # Always-on project context (stack, conventions, guardrails)
├── .mcp.json                        # MCP servers: Databricks SQL + filesystem
├── .gitignore
└── .claude/
    ├── settings.json                # Permissions + hooks wiring + telemetry env
    ├── settings.local.json.example  # Personal overrides (the real file is git-ignored)
    ├── skills/
    │   ├── databricks-job/SKILL.md     # Scaffold/debug medallion pipelines & jobs
    │   ├── playwright-rpa/SKILL.md     # Resilient enterprise browser automation
    │   └── data-reconcile/SKILL.md     # Two-system reconciliation + data-quality guards
    ├── agents/
    │   └── pipeline-reviewer.md        # Subagent: reliability review before ship
    ├── commands/
    │   └── new-bot.md                  # /new-bot <name> — scaffold a pipeline+bot
    └── hooks/
        ├── guard-secrets.sh            # PreToolUse: block writing secrets/creds
        └── format-python.sh            # PostToolUse: auto-format edited Python

llm/                                 # Claude API sample (see llm/README.md)
├── extract_workorder.py             # document extraction: tool use + prompt caching + model routing
├── rag_maintenance.py + retriever.py# RAG over a maintenance/tariff corpus, with citations
├── eval_extract.py + cases.json     # field-level evaluation harness
└── data/                            # synthetic sample work order + corpus

wo-generator/                        # Production Python app, redacted (see wo-generator/README.md)
├── wo_generator.py                  # CLI + orchestration (weekly / daily-revision modes)
├── datasource.py                    # swappable Databricks / local-CSV data source
├── workorder.py                     # per-car PDF: cover / mechanical / additionals + barcode
├── revisions.py + combine.py        # daily-revision diffing; single-sided packet merge
└── run_*.bat                        # Windows Task Scheduler entry points
```

## Why each piece

**Skills** — reusable know-how the model matches to a task automatically:
- **databricks-job** — how I lay out medallion pipelines (bronze → silver → gold), keep
  loads idempotent, guard them, and wire scheduled jobs with retries/alerts.
- **playwright-rpa** — the hard-won patterns for automating Oracle JET / Select2 / dynamic-ID
  enterprise UIs unattended: load-gate waits, OPEN→TYPE→ENTER commit mechanics, verification
  snapshots, OK|/FAIL| logging, driving managed-device Edge behind Conditional Access.
- **data-reconcile** — reconciling two systems of record: key normalization, exception
  reporting, and delete-ratio / row-count / first-load guards.

**Subagent — pipeline-reviewer** — an isolated reviewer I run before shipping a pipeline or
bot. It checks idempotency, guards, failure handling, secret hygiene, and QA-before-prod
assumptions, and reports Blocker/Should-fix/Nit with file+line. Isolated context so it
doesn't clutter the main session.

**Hooks** — deterministic automation the harness runs, not the model:
- **guard-secrets.sh** (PreToolUse) — blocks any write to a `.env`/secret/credential file or
  content that looks like a key/token. Mechanical safety I don't want to rely on judgment for.
- **format-python.sh** (PostToolUse) — formats edited Python with ruff/black so style never
  shows up in review.

**Slash command — /new-bot** — scaffolds a new Playwright+Databricks bot from my house
template (env-driven config, business-rule gates split out and unit-tested, OK|/FAIL| logging).

**MCP (.mcp.json)** — a Databricks SQL MCP server (so Claude can query the lakehouse directly)
and a filesystem server, both authed via environment variables.

**CLAUDE.md** — always-on context: the stack, my conventions (idempotent + guarded loads,
QA-before-prod, drive Edge not bare Chromium), and guardrails.

**llm/** — a small, self-built Claude API sample (document extraction with tool use + prompt
caching + model routing, RAG over a maintenance/tariff corpus with citations, and a field-level
eval harness). Synthetic data; a demonstration I can grow into real use cases. See `llm/README.md`.

**wo-generator/** — a redacted copy of a production Python app I run: it builds per-car
mechanical work orders from the Databricks serving layer (swappable data source), renders
Cover/Mechanical/Additionals PDFs with barcodes, diffs the BOM for daily revision runs, and
prints a single-sided packet — scheduled via Windows batch. A real application behind the
"Python work-order generator" line on my resume. See `wo-generator/README.md`.

## Using it

1. Copy `.claude/`, `CLAUDE.md`, `.mcp.json`, and `.gitignore` into a repo.
2. `chmod +x .claude/hooks/*.sh`
3. Set env: `DATABRICKS_TOKEN`, `DATABRICKS_HOST`, `WORKSPACE_DIR` (never commit these).
4. Copy `.claude/settings.local.json.example` → `settings.local.json` and adjust (git-ignored).
5. Restart Claude Code so it picks up `.claude/`.

## Redaction note

Everything employer-specific (hosts, service accounts, tokens, car/part identifiers, exact
business rules) is replaced with env vars or placeholders. This mirrors my production setup
without exposing anything internal.
