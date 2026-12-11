---
name: vet
description: One review round after a plan - three fresh axes (correctness, spec, security) report only critical and important findings, each with a concrete failure scenario, and save one report to .agent/reviews/, then fix the small ones test-first. Use when the user runs /vet or wants a high-threshold check of a finished plan or branch before the PR. Optional argument - a base ref.
---

# Vet: high-threshold review on three axes

Respond in the user's language. Conventions: see the `agent-workspace` skill. You orchestrate the review and apply the fixes of section 5 yourself. **Run no git write commands.** Before section 5 the only file you write is the report under `.agent/reviews/`.

## 1. Fixpoint and diff

Argument: `[base]` (optional).
- Base given (ref or hash) → `git merge-base <base> HEAD`.
- Else the `Base:` hash in `.agent/plan.md`, else `main`.
- Diff command: `git diff <fixpoint>` (includes uncommitted changes) plus `git log --oneline <fixpoint>..HEAD`. Uncommitted changes present → name them as such in the report.
- Empty diff → say so and stop.

## 2. Gather the sources (paths only, do not paste them)

Format and security checklist are shared with `inspect`: read its `REPORT-FORMAT.md` and `SECURITY.md` (next to this skill's folder, in `skills/inspect/`).
- **Correctness:** see `CORRECTNESS.md` (next to this file).
- **Security:** `skills/inspect/SECURITY.md`.
- **Spec**, first match wins: the steps of `.agent/plan.md` within the range plus their milestone, else the roadmap milestone (`.agent/ROADMAP.md`, else `docs/ROADMAP.md`). Nothing found → the Spec section says "no spec found"; do not guess one.

## 3. Run the three axes

Each axis gets **only** its own sources, the fixpoint and the diff command, never the other axis' sources or result. Task for each: read the diff, check it against its sources, report findings with an id (`CO<n>` correctness, `SP<n>` spec, `SE<n>` security, counting from 1), `file:line`, an **Anchor**, severity, the problem, a concrete suggestion and `Fix: small` (one commit, no design decision) or `Fix: plan`.

**Threshold:** report only `critical` and `important`. Do not search for `minor` and do not report it. Every finding needs a **Failure scenario**: the concrete input, state or call sequence in which it goes wrong and what the user then sees. No scenario you can state → no finding. No speculation: only what the diff and the sources show.

- **Claude Code:** start three subagents with the Agent tool (`general-purpose`, model sonnet) in **one message**, so they run in parallel and fresh.
- **pi (no subagents):** run the axes one after another (Correctness, Spec, Security); before each further axis, read the diff and its own sources again and do not carry over earlier findings.
- Spec axis: what the spec demands but the diff lacks (missing, partial), and whether the "Done when" criteria are met. A "Done when" whose behavior has no `observed` proof in the plan Log, the step report or `.agent/evidence/` (see `prove-it`) is `important`; the failure scenario is the unproven behavior. Not for docs-only criteria. Scope creep only if it is `important`.
- Security axis: the checklist in `SECURITY.md`, with severity as defined there.

## 4. Report

Write `.agent/reviews/<YYYY-MM-DD>-vet-<slug>.md` in the format of `REPORT-FORMAT.md` (title `# Vet: <slug>`, section "Correctness" instead of "Standards", ids as above, each finding with a **Failure scenario:** line; add a suffix if the file exists). Make sure `.agent/` is excluded from git (snippet in `agent-workspace`).
- Write the three sections **verbatim**, no merged verdict; only one summary line per axis (n critical, n important).
- Show the user the same compactly: counts per axis, the findings, the report path.

## 5. Fix

Count the findings of all three axes (`critical` + `important`); the first matching rule applies per finding. If there are more than 5, change nothing.
- **Over the limit** → change nothing: list them, say so, and stop. Suggest `/plan-commits` for the cluster.
- **`Fix: plan`** → only listed, never fixed; suggest `/plan-commits`.
- **Security (`SE`, any severity)** → ask for confirmation first, one finding at a time, because it may touch authorization, deletion or personal data; without a yes, leave it open.
- **`Fix: small`** → per finding, follow the `fix` skill (section 3: red regression test seen failing, minimal fix, project checks, keeper test stays, scaffold tests removed per `tdd`). Set the finding's Status in the report to `fixed (uncommitted)`, others stay `open`.

End with **one commit suggestion** (Conventional Commits, English) that names all fixed ids in the body. Name the touched files in `git add`, never `git add -A` (it would stage untracked secrets and unrelated changes):
```
git add <touched files>
git commit -m "fix(<scope>): <message>"
```
Nothing fixed → no commit suggestion.

**Never run `git commit` or `git push`.** Stop.
