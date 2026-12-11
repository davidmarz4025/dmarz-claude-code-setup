---
name: data-reconcile
description: Reconcile two systems of record (e.g., inventory across two apps). Use when comparing datasets, flagging discrepancies, generating an exception report, or adding data-quality guards to a feed.
---

# Two-system reconciliation

## Match carefully
- Normalize keys before matching (e.g., dash/space-insensitive part numbers).
- Match on the real business key (item + line), not on fields that legitimately
  differ between systems (locations often differ, and that's expected).

## Flag, don't guess
- Produce an exception report of only the true mismatches, with enough columns to
  act on (keys, both quantities, both locations, flag).
- Separate "expected difference" from "real discrepancy" explicitly.

## Guard the feed
- Delete-ratio ceiling: block a sync that would delete more than N% of rows.
- Row-count floor and first-load guard.
- A watchdog that alerts if the feed didn't run, or applied no change when it should have.
