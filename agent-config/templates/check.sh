#!/usr/bin/env bash
# Example `.agent/check.sh`: the project's fast check (lint, typecheck, fast tests), target < 60 s.
# /verify-setup writes the real one from the project's own commands. Run by the Claude Code
# Stop hook, by the git pre-commit hook (templates/pre-commit) and by pi/Codex before "done".
# Keep only the lines that apply; every command must already exist in the project.
set -euo pipefail
cd -- "$(git rev-parse --show-toplevel)"

# Angular / TypeScript
# npx ng lint
# npx tsc --noEmit -p tsconfig.json
# npx ng test --watch=false

# Django / Python
# ruff check .
# ruff format --check .
# python manage.py check
# python -m pytest -q -x

# .NET
# dotnet format --verify-no-changes
# dotnet build --no-restore -warnaserror
# dotnet test --no-build
