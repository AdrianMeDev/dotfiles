---
name: impact
description: Review guide for any diff, branch or pull request - affected callers and tests, the places with the highest Blast Radius and a reading order - saved to .agent/reviews/. Read-only, also for a colleague's PR. Use when the user runs /impact or asks what a change touches, where to look first, or how to review a PR.
---

# Impact: where to look first

Respond in the user's language. Conventions: see the `agent-workspace` skill. This skill is **read-only**: change no code, post nothing to a tracker; the only file you write is the report under `.agent/reviews/`. **Never run `git commit` or `git push`.**

## 1. Input

Argument: `<ref|PR-number>`; empty means the changes since `Base:` in `.agent/plan.md`, else `main`.
- Number or PR URL → `gh pr view <n>` (title, description, base) and `gh pr diff <n>`. No other `gh` command; `gh` unavailable or not logged in → say so and stop.
- Ref or hash → `git diff <ref>...HEAD` plus `git log --oneline <ref>..HEAD`; for `HEAD` alone the last commit (`git show HEAD`).
- Uncommitted changes count as part of the diff; name them as such.
- Empty diff → say so and stop.

## 2. Analyse

Read the diff first, then only the files you need. Do not paste sources.
- **Callers:** for each changed public symbol or shared function, count callers with `rg` and name the number.
- **Tests:** which existing tests cover the changed code (`rg` by name or path), which changes have none.
- **Risk places:** judge with the `blast-radius` skill; at most 3 places, highest first, each with `file:line`, the criterion and "what happens if this is wrong?".
- **Reading order:** the files in the order that makes the change understandable (contract or types, core logic, callers, tests).

## 3. Report

Write `.agent/reviews/<YYYY-MM-DD>-impact-<slug>.md` in the format of `REPORT-FORMAT.md` (slug from the PR title, branch or ref; add a suffix if the file exists). Make sure `.agent/` is excluded from git (snippet in `agent-workspace`).
Show the user the same compactly: overall Blast Radius, the risk places, the reading order, the report path.

## 4. Stop

Offer follow-ups, do not start them: standards and spec check via `/inspect`, corrections via `/fix` or `/plan-commits`.
