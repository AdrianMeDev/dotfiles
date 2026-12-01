---
name: inspect
description: Reviews the changes since a fixpoint on three separate axes - project standards, the spec (plan step, milestone or refined prompt) and security - each in its own fresh subagent, and saves one report to .agent/reviews/. Changes no code. Use when the user runs /inspect or asks to review the changes, a branch or a finished plan against standards, spec and security.
---

# Inspect: review on three axes

Respond in the user's language. Conventions: see the `agent-workspace` skill. You only orchestrate and write the report. **Change no code, run no git write commands**; the only file you write is the report under `.agent/reviews/`.

## 1. Fixpoint and diff

Arguments: `[base] [prompt path]` (both optional; a path under `.agent/prompts/` is the prompt, anything else is the base).
- Base given (ref or hash) → `git merge-base <base> HEAD`.
- Else the `Base:` hash in `.agent/plan.md`, else `main`.
- Diff command: `git diff <fixpoint>` (includes uncommitted changes) plus `git log --oneline <fixpoint>..HEAD`. Uncommitted changes present → name them as such in the report.
- Empty diff → say so and stop.
- Previous report: a file in `.agent/reviews/` with the same fixpoint hash → set `Previous:` in the new report. Findings of it that are `fixed`, or whose anchor no longer shows the problem, go into one "resolved since" line (ids only). Different fixpoint → no link, no carry-over.

## 2. Gather the sources (paths only, do not paste them)

- **Standards:** see `STANDARDS.md`.
- **Security:** see `SECURITY.md`.
- **Spec**, first match wins:
  1. the prompt path from the arguments,
  2. the steps of `.agent/plan.md` within the range, plus their milestone,
  3. the roadmap milestone (`.agent/ROADMAP.md`, else `docs/ROADMAP.md`).
  Nothing found → the Spec section says "no spec found"; do not guess one.

## 3. Run the three axes

Each axis gets **only** its own sources, the fixpoint and the diff command, never the other axis' sources or result. Task for each: read the diff, check it against its sources, report findings with an id (`ST<n>` Standards, `SP<n>` Spec, `SE<n>` Security, counting from 1), `file:line`, an **Anchor** (enclosing symbol or short literal code excerpt, independent of line numbers), severity (critical / important / minor), the problem, a concrete suggestion and `Fix: small` (one commit, no design decision) or `Fix: plan` (several commits or a decision first). No finding → say so. No speculation: only what the diff and the sources show.

- **Claude Code:** start three subagents with the Agent tool (`general-purpose`, model sonnet) in **one message**, so they run in parallel and fresh.
- **pi (no subagents):** run the axes one after another (Standards, Spec, Security); before each further axis, read the diff and its own sources again and do not carry over earlier findings.
- Standards axis: violations of the standards sources and the code smells in `STANDARDS.md`.
- Spec axis: what the spec demands but the diff lacks (missing, partial), what the diff does beyond the spec (scope creep), and whether the "Done when" / acceptance criteria are met.
- Security axis: the checklist in `SECURITY.md`, with severity as defined there.

## 4. Report

Write `.agent/reviews/<YYYY-MM-DD>-<slug>.md` in the format of `REPORT-FORMAT.md` (slug from the branch or plan title; add a suffix if the file exists). Make sure `.agent/` is excluded from git (snippet in `agent-workspace`).
- Write all three sections **verbatim**, in separate sections "Standards", "Spec" and "Security". No merged verdict; only one summary line per axis.
- Show the user the same compactly: counts per severity per axis, the critical and important findings, the report path.

## 5. Stop

Offer follow-ups, do not start them:
- `Fix: small`, critical or important (not critical security) → one call: `/fix <report>#small`. Optional `minor` bundle: `/fix <report>#minor`. Name the ids each call covers.
- critical security finding → its own call `/fix <report>#<id>`, never in a bundle.
- `Fix: plan` findings → `/plan-commits`.
- A reading order and risk places for the same range: `/impact <base>`.

**Never run `git commit` or `git push`.**
