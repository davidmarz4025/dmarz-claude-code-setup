---
name: playwright-rpa
description: Build resilient Playwright browser automation against enterprise web apps (Oracle JET, Select2, dynamic element IDs). Use when writing or fixing a bot that clicks through a web UI and must run unattended.
---

# Playwright RPA for enterprise web apps

Enterprise UIs (Oracle Fusion JET, Kaleris) are dynamic and fragile to automate.
These patterns keep bots reliable enough to run unattended.

## Core patterns
- Load gates, not sleeps: wait on a stable signal (a settled table event or a
  2-poll "no change" streak), never a fixed timeout.
- Commit mechanics: JET searchselect needs OPEN then TYPE then ENTER to commit and
  close; a plain value-set silently fails.
- Anchor dynamic IDs by nearby stable text (e.g., a label's hint span), not by the
  generated id.
- Legacy widgets: some Select2 controls ignore .click(); dispatch real mousedown /
  mouseup events.
- Trim inputs: strip leading spaces before committing searchselect fields.

## Reliability
- Snapshot state before and after each action (e.g., quantity before/after) and
  verify the change; log OK|<unit> or FAIL|<unit> so a run is auditable.
- Gate every step; on an unexpected state, skip-and-log, don't push blindly.
- On managed devices behind Conditional Access, drive the installed Edge, not
  bare Chromium.
