#!/usr/bin/env bash
# Stop and SubagentStop hook (/next and /fix run in subagents): before Claude reports done,
# runs the project's fast check `.agent/check.sh` (lint, typecheck, fast tests; /verify-setup). Runs only when the working tree
# differs from HEAD and changed since the last green run. Exit 2 blocks the stop once and
# sends the failure back to Claude; a second stop in a row always passes (no loop).
json=$(cat)
[[ $json =~ \"stop_hook_active\"[[:space:]]*:[[:space:]]*true ]] && exit 0
[[ $json =~ \"agent_type\"[[:space:]]*:[[:space:]]*\"(Explore|Plan)\" ]] && exit 0 # read-only subagents
root=$(git -C "${CLAUDE_PROJECT_DIR:-$PWD}" rev-parse --show-toplevel 2>/dev/null) || exit 0
check=$root/.agent/check.sh
[[ -f $check ]] || exit 0
cd -- "$root" || exit 0
[[ -n $(git status --porcelain 2>/dev/null) ]] || exit 0

stamp=$root/.agent/.check-ok
state=$({ git diff HEAD 2>/dev/null
          git ls-files --others --exclude-standard -z 2>/dev/null | xargs -0 -r sha1sum 2>/dev/null
        } | sha1sum | cut -d' ' -f1)
[[ -f $stamp && $(cat -- "$stamp") == "$state" ]] && exit 0

if out=$(timeout 600 bash "$check" 2>&1); then
    printf '%s\n' "$state" > "$stamp"
    exit 0
fi
printf '.agent/check.sh failed. Fix the cause before reporting done (never skip or weaken a check):\n%s\n' \
    "$(printf '%s\n' "$out" | tail -n 60)" >&2
exit 2
