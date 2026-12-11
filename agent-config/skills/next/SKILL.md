---
name: next
description: Implements exactly the next open step of the commit plan in .agent/plan.md, verifies it, then stops so the user can review and commit before continuing. Use when the user runs /next or says "next step", "continue with the plan", "weiter" or "nächster Schritt". Optional arguments - a step number to jump to, "skip" to skip the current step, or "coach" / "hint" / "solution" for coach mode.
---

# Execute the next plan step

Respond in the user's language. **One step per invocation – never more.**

You may start without the conversation history (in Claude Code this skill runs in a fresh subagent to save tokens). Everything you need is in `.agent/plan.md`, git and the code – rely on those, not on memory.

## 1. Load the plan

Read `.agent/plan.md` (fallback for old projects: `.agent-plan.md` in the repository root). Conventions are in the `agent-workspace` skill.
No file, or no open steps? Say so, suggest `/plan-commits <task>`, and stop.

## 2. Gate: is the previous step committed?

If a step is marked `[c]` (coach mode, the user is implementing it): follow `COACH.md` (next to this file) – no new step starts, and uncommitted changes are expected, not a stop.

If a step is marked `[~]` (implemented, waiting for commit):

1. Run `git status --porcelain` and `git log --oneline -5`.
2. **Uncommitted changes present** (ignore `.agent/` and a legacy `.agent-plan.md`): **STOP – do not start new work.** Show:
   - the changed files,
   - a review hint: `git diff` or the Zed git panel (`<space> g g`),
   - the commit commands with the message from the plan:
     ```
     git add -A
     git commit -m "<message from the plan>"
     ```
     With a `Ticket:` in the plan header the command gets a second message: `git commit -m "<message from the plan>" -m "Refs: <KEY>"`. No ticket: nothing changes.
   - "Run `/next` again after committing."
3. **Working tree clean and HEAD is newer than the hash noted at the `[~]` marker:** mark the step `[x] – <short hash of HEAD>` and add a line to the Log section. Continue with section 3.
4. **Working tree clean but HEAD unchanged:** the changes were discarded or stashed – report this and stop; do not start new work.

The user can override the gate explicitly (e.g. "continue without commit"). Then note it in the Log and continue.

Arguments:
- a number → work on that step instead of the first open one (ask if earlier steps are still open);
- `skip` → mark the first open step `[-]`, log the reason, and stop;
- `coach` → the user writes the code of the first open step; `hint` / `solution` → help for the `[c]` step. All in `COACH.md`; `coach` on a `[~]` step still hits the gate above.

## 3. Implement exactly one step

1. Take the first `[ ]` step (or the requested one) and announce it: **"Step n/N: <commit message>"**.
2. Re-read the files involved – the user may have changed code since planning. If `.agent/GLOSSARY.md` exists, read it and use its terms in code and names; term conflicts go to `.agent/notes.md`.
3. Implement **only** what this step describes, following the project's conventions and the `craft-principles` skill (boy scout only inside touched lines), test-first per the `tdd` skill: see the test fail (keep the failing output for the report), make it pass minimally, then refactor. No test possible → name the manual check. If the step has a **Tests:** field, commit at least those keeper tests (scaffold tests are still deleted per section 5, regression tests always stay); without it, apply the keep criteria of `tdd`.
4. If the plan turns out to be wrong or the step is too big: **stop**, explain why, and propose an updated plan (split the step, reorder, add a step). Change the plan only after the user agrees. Never silently expand the scope. While implementing, note each choice the plan did not dictate (chosen / alternative / why) for the report's **Decisions**. Findings that must survive `/clear` (open points, decisions, surprises) go to `.agent/notes.md` in the format from `agent-workspace`.

## 4. Verify

Run the step's **Verify** command plus quick checks that fit (lint, type check, related tests).
Then prove the step per the `prove-it` skill: run its **Proof:** (no field: the lightest proof that covers the claim) and look at the result yourself; add one Log line per proof (claim, result, label, evidence path) so `/vet` can find it. A failed proof counts as a failed check. Neither a proof nor `not provable: <reason>` → the step is not done.
Fix failures that belong to this step. If it still fails after two attempts: stop and report the error, your diagnosis and the options.

## 5. Self-check, then stop for the commit

1. **Scaffold tests:** delete the scaffold tests per the `tdd` skill (keep keeper tests, regression tests always), re-run **Verify**, and list them under "Removed scaffold tests" in the report.
2. **Self-check** before reporting: compare `git diff` with the step's **Done when** and with the step's **Changes** (anything extra or missing?). If the plan has a `## Design` section, also compare the diff with it: touched modules, new interfaces and reused code (see `codebase-design`); name drift in the report. Plans without a Design section stay valid: skip this check. Pick the Review first places with the `blast-radius` skill.
3. Mark the step `[~] (on <short hash of current HEAD>)` in the plan file, so the next run can tell whether a commit happened.
4. Report in the format of `REPORT-FORMAT.md` (next to this file, ~30 lines – this report is all the main session keeps).
   Statusline or footer near or over ~150k tokens → tell the user to run `/clear` before the next step.
5. **Do not run `git commit` or `git push` yourself** unless the user explicitly asks for it in this turn.
6. **Stop. Do not start the next step.**

## 6. After the last step

When `/next` finds the last step committed:
- mark it `[x]`, show all commits of the plan: `git log --oneline <base>..HEAD`;
- suggest `/vet <base>` (plan's `Base:` hash) in the main session: one review round that reports only high findings and fixes the small ones; `/inspect <base>` stays optional for a full review of standards, spec and security (and `/impact <base>` as a review guide);
- if the plan has a **Milestone** that is `local` (not tracked): set it to `[x]` in the roadmap and add a Changelog line (for `tracked` roadmaps the last commit already did this – check it);
- suggest `/pr` for the pull-request description (writes `.agent/pr-body.md`, prints the `gh` command for you) and `/jourfix` for the Jour Fixe recap with a ticket reply;
- ask whether to delete the plan file;
- if the roadmap has more open milestones: name the next one and suggest **`/clear`, then `/plan-commits`**.

If, while implementing, you notice that the roadmap itself is wrong (an assumption, a decision, the order of milestones), do not change it – mention it in the report and in the Log so the user can update it with `/plan-roadmap`.
