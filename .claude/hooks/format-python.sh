#!/usr/bin/env bash
# PostToolUse hook: auto-format edited Python so style never reaches review.
set -euo pipefail
payload="$(cat)"
path="$(printf '%s' "$payload" | jq -r '.tool_input.file_path // empty')"
[ "${path##*.}" = "py" ] || exit 0
command -v ruff  >/dev/null 2>&1 && ruff format "$path"  >/dev/null 2>&1 || true
command -v black >/dev/null 2>&1 && black -q "$path"     >/dev/null 2>&1 || true
exit 0
