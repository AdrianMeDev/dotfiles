#!/usr/bin/env bash
# PostToolUse hook (Edit|MultiEdit|Write): lints the one file Claude just changed with the linter
# the project already uses. Reports only, never rewrites the file. Exit 2 sends the findings back
# to Claude; exit 0 when the file is clean, no linter fits or anything is missing.
json=$(cat)
command -v python3 >/dev/null 2>&1 || exit 0
file=$(printf '%s' "$json" | python3 -c 'import json, sys
try:
    print(json.load(sys.stdin).get("tool_input", {}).get("file_path", ""))
except Exception:
    pass' 2>/dev/null)
[[ -n $file && -f $file ]] || exit 0
root=$(git -C "$(dirname -- "$file")" rev-parse --show-toplevel 2>/dev/null) || exit 0

has_ruff_config() {
    [[ -f $root/ruff.toml || -f $root/.ruff.toml ]] && return 0
    [[ -f $root/pyproject.toml ]] && grep -q '^\[tool\.ruff' "$root/pyproject.toml"
}

cmd=()
case $file in
    *.py)
        if has_ruff_config; then
            if [[ -x $root/.venv/bin/ruff ]]; then cmd=("$root/.venv/bin/ruff" check --quiet --no-fix --)
            elif command -v ruff >/dev/null 2>&1; then cmd=(ruff check --quiet --no-fix --)
            fi
        fi ;;
    *.ts|*.tsx|*.js|*.jsx|*.mjs|*.cjs|*.html)
        [[ -x $root/node_modules/.bin/eslint ]] && cmd=("$root/node_modules/.bin/eslint" --) ;;
    *.sh|*.bash)
        command -v shellcheck >/dev/null 2>&1 && cmd=(shellcheck -x --) ;;
esac
[[ ${#cmd[@]} -gt 0 ]] || exit 0

out=$(cd -- "$root" && timeout 25 "${cmd[@]}" "$file" 2>&1)
status=$?
[[ $status -eq 0 || $status -eq 124 ]] && exit 0 # clean, or too slow: leave it to .agent/check.sh
printf 'Lint findings in %s (fix the cause, do not silence the rule):\n%s\n' "$file" "$(printf '%s\n' "$out" | head -n 40)" >&2
exit 2
