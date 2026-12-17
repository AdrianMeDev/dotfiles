---
name: fix
description: Makes one small correction test-first - reproduces the problem with a failing test, applies the minimal fix, verifies it, then stops with a commit suggestion. Input is a refined prompt (.agent/prompts/<slug>.md), one or several findings of an inspect report (<report>#<id>[,<id>...], small, minor) or free text. Use when the user runs /fix or asks for a small bug fix or correction that needs no plan.
---

# Fix: one small correction (or one bundle), one commit

Respond in the user's language. **One fix or one bundle of report findings per invocation, one commit.** You may start without the conversation history; rely on the prompt file, git and the code. Conventions: see the `agent-workspace` skill.

## 1. Input

Argument: a path to a prompt file (typically `.agent/prompts/<slug>.md`, see `refine`), `<report>#<id>` or free text.
- `<report>#<id>` (findings of an inspect report: one id, a bundle `#ST1,ST3` or `small` / `minor`): follow `FROM-REPORT.md` first, then continue here. You may write the finding's `Status:` in that report; nothing else in it.
- File: read it. Goal is the problem, Acceptance criteria are the checks, Boundaries are out of scope. A `Target:` other than `fix` → hint, continue only after confirmation.
- Free text: restate the problem and acceptance criteria in two lines.
- If `.agent/GLOSSARY.md` exists, read it and use its terms.

## 2. Gates

1. `git status --porcelain` (ignore `.agent/`): uncommitted changes → **STOP**, show the files and ask the user to commit or stash first.
2. `.agent/plan.md` has a `[~]` step → **STOP**, a plan step waits for its commit; run `/next` after committing.
3. The fix needs more than one commit (several modules, migration, design decision) → **STOP**, explain why, suggest `/plan-commits <prompt path>`.

Never touch `.agent/plan.md`.

## 3. Fix, test first

1. Problem reported on a surface (CLI, UI, API, output file): reproduce it there first and keep the steps and the result (`prove-it`). Then search the cause (`rg`, symbols), read only the relevant parts. Understand the cause before changing code; no symptom workarounds.
2. Follow the `tdd` skill: write a failing regression test that reproduces the problem and see it fail (keep the output for the report). No test setup possible → say so and name the manual check instead.
3. Apply the minimal fix, then refactor only within the fix's scope while green. No formatting changes elsewhere, no new dependencies.
4. Run the test again, then the related tests and lint, then repeat the reproduction steps from 1 on the real surface.
5. Still failing after two attempts → stop and report error, diagnosis and options.

Findings that must survive `/clear` go to `.agent/notes.md` (format in `agent-workspace`).

## 4. Self-check, then stop for the commit

Delete scaffold tests per the `tdd` skill first and re-run the checks; the regression test stays (always a keeper test). Then self-check: compare `git diff` with the acceptance criteria and the boundaries; name anything extra or missing. Pick the review places with the `blast-radius` skill.

Report compactly (about 30 lines):
- **Fix done:** one line on the problem and the cause (bundle: one line per finding id)
- **Changed:** each file with one line, test first
- **Review first:** at most 3 places, highest Blast Radius first: `file:line` – criterion. If wrong: <one line>. Nothing matches → "No high-risk places."
- **Learn:** at most 3 new concepts: `file:line` – one line each; full explanation: `/explain`. Nothing new → omit.
- **Red test:** the failing output from before the fix (test name, key error line); no test possible → the manual check
- **Removed scaffold tests:** each deleted test, or "none"
- **Self-check:** result, deviations named
- **Checks:** each command → passed / failed
- **Proof:** before/after of the reproduction, block and labels per `prove-it`
- **Review:** `git diff` or Zed `<space> g g`
- **Commit** (Conventional Commits, English):
  ```
  git add -A
  git commit -m "fix(<scope>): <message>"   # bundle: ids in the body
  ```
  Fix from a report (or a plan range), not pushed yet: `git blame` on the anchor lines, within the report's fixpoint range.
  - Only if exactly one origin commit, not pushed (no upstream, or not reachable from `@{upstream}`) → main command `git commit --fixup=<hash>`, the normal `fix(...)` commit above as alternative, hint `git rebase -i --autosquash <base>` (user runs it).
  - Several origins, none found or already pushed → only the normal `fix(...)` commit.
  - Suggest `<hash>` only if it matches `^[0-9a-f]{7,40}$`.

- **Model for next:** the line from `agent-workspace` (Model recommendation) for what comes next: the first open step of `.agent/plan.md` (command `/next`), else the next open finding of the same report (command `/fix <report>#<id>`). Neither → leave it out.

**Never run `git commit` or `git push` yourself** unless the user explicitly asks for it in this turn. **Stop.**
