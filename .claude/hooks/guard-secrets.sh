#!/usr/bin/env bash
# PreToolUse hook: block writes to sensitive files or content that looks like a secret.
# Exit code 2 tells Claude Code to block the tool call.
set -euo pipefail
payload="$(cat)"
path="$(printf '%s' "$payload" | jq -r '.tool_input.file_path // empty')"
content="$(printf '%s' "$payload" | jq -r '.tool_input.content // .tool_input.new_string // empty')"

case "$path" in
  *.env|*secret*|*credential*|*service_account*|*token*)
    echo "guard-secrets: refusing to write sensitive file: $path" >&2
    exit 2 ;;
esac

if printf '%s' "$content" | grep -Eiq '(password[[:space:]]*=|api[_-]?key|client[_-]?secret|bearer [a-z0-9]|dapi[0-9a-f]{20,})'; then
  echo "guard-secrets: content looks like a secret — blocked. Use an env var instead." >&2
  exit 2
fi
exit 0
