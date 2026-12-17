---
name: next-all
description: Works through the whole commit plan in .agent/plan.md without stopping between steps - creates the feature branch, implements, verifies and commits every open step, runs one /vet round over the range and commits its small fixes as one extra commit, then (Claude Code only) pushes and opens a draft pull request unless /vet stops. Started by the user with /next-all. Optional argument - a step number to start from.
---

# Work through the whole plan

Respond in the user's language. Conventions: see the `agent-workspace` skill. Running `/next-all` is the user's explicit go for this run: it is the **only** exception to the git and tracker rule there, and only for the commands below. Push and PR run only in Claude Code (`allowed-tools`, `deny`); other agents commit on the feature branch and show the commands. Everything else in that rule stays forbidden: no force push, `merge`, `rebase`, `reset`, `--amend`, `--no-verify`, `gh pr merge`, no issues, no `glab`.

You run in the main session and only orchestrate. Each step is implemented by a **fresh subagent**; you verify, commit and keep the plan. Keep only the subagents' short reports in your context, filter long output. No subagent tool (e.g. pi): implement the steps one after another yourself, re-reading each step fresh, following `next` sections 3-5.1, and skip the subagent prompt.

## 1. Load the plan and check the start

1. Read `.agent/plan.md` (fallback for old projects: `.agent-plan.md`). No file or no open `[ ]` step → say so, suggest `/plan-commits <task>`, stop.
2. `git status --porcelain` (ignore `.agent/` and a legacy `.agent-plan.md`) and `git log --oneline -5`.
   - Uncommitted changes → **stop**. Never stash, discard or commit foreign work.
   - A `[~]` step: HEAD newer than its noted hash → mark it `[x] – <hash>`, log it, continue; otherwise stop.
   - A `[c]` or `[!]` step → stop and name it.
3. Claude Code only: `gh auth status`. Fails → note "no push" and still do the steps (section 5 then shows the commands).
4. Argument = step number → start there; earlier open steps → ask first.

## 2. Branch

- Current branch is the default branch (`main`, `master`, `develop`) or detached → `git switch -c <branch>`: the plan's `Branch:` value if set, else `feat/<kebab slug of the plan title>`. Never commit on the default branch.
- Already on a non-default branch → use it.
- Write `Branch: <name>` and `Base: <short hash of the start commit>` into the plan header (replace placeholders).

## 3. Loop over the open steps, in order

For each `[ ]` step:

1. Announce in one line: **"Step n/N: <commit message>"**.
2. Start one subagent with the Agent tool (`general-purpose`, model sonnet). Prompt: "Implement step n of `.agent/plan.md` following sections 3, 4 and 5.1 of the `next` skill (test-first per `tdd`, Review first per `blast-radius`). Do not edit `.agent/plan.md`, do not commit, do not start another step. Return: status `done` | `blocked: <reason>` | `plan-wrong: <proposal>`, the changed files, the red test, the checks with results, the proof block per `prove-it`, and the report of the `next` skill's REPORT-FORMAT.md without the Commit and Next lines; scaffold tests are deleted before you report and listed in it."
3. Status not `done` → section 4.
4. Check the diff yourself: `git status --porcelain` lists only files that belong to the step's **Changes** (plus its tests). Anything else → section 4.
5. Run the step's **Verify** command. Fails → one fix round by a new subagent with the error output; still failing → section 4.
   Then rerun the step's **Proof:** yourself (`prove-it`): the subagent's proof is only `reported` until you saw it. No Proof field → rerun the subagent's proof command. Fails or missing (and no `not provable`) → treated like a failed Verify.
6. Commit: `git add -- <the step's files>`, write the message to `.agent/commit-msg.txt` (Write tool), then exactly `git commit -F .agent/commit-msg.txt` – no `-m`, no other options. Message: the plan's, in Conventional Commits format (normalize type, scope, imperative, ≤72 chars), then a blank line and `Refs: <KEY>` when the plan has a `Ticket:`, then the commit attribution lines the environment requires. Hook fails → fix the cause once, retry; never `--no-verify`.
7. Mark the step `[x] – <short hash>`, add a Log line (deviations, notes from the report, the report's **Decisions** so the PR can show them, and the proof with its label so `/vet` can find it), continue.

Small deviations (a file elsewhere, an extra tiny change) are fine: keep the commit self-contained and log it.

## 4. Stop rules

Stop the whole run, leave the current step's changes **uncommitted**, mark it `[!]`, log the reason and report – no push, no PR – when:

- the subagent is `blocked` or `plan-wrong` and it needs a decision that belongs to the user: product behavior, a new dependency, a destructive or data-changing action, an architecture change, a step much bigger than planned;
- Verify or the rerun proof still fails after the fix round;
- the diff touches files outside the step, or secrets would be committed;
- the context budget (~150k) is near: then stop after the last commit instead and tell the user to `/clear` and run `/next-all` again.

Report: commits so far, the stopped step, error and diagnosis, the options. Never "fix" by skipping or disabling tests.

## 5. Finish: vet, fix commit, push and draft PR - Claude Code only

When no open step is left:

1. Run `/vet <Base>` (the `vet` skill, here in the main session; it starts its own subagents). Security findings still ask you for confirmation there; wait for the answer. Its `Fix: small` fixes stay uncommitted for step 3.
2. **`/vet` stops** when it reports more than 5 findings, any finding stays `open` (`Fix: plan`, security without a yes, a failed fix) or a check fails after its fixes. Then: commit the fixed findings (step 3) if there are any, **no push, no PR**, report the open findings and show the push and PR commands below for later.
3. Fixed findings → one commit. First `git status --porcelain`: every changed file must be in the range's diff or a fixed finding's `file:line`; anything else, or secrets → section 4 (stop, nothing staged). Then `git add -- <those files>` and check `git diff --cached --name-only` lists exactly them. Message `fix(<scope>): <message>` with all fixed ids in the body, written to `.agent/commit-msg.txt`, then exactly `git commit -F .agent/commit-msg.txt` (same rules as section 3.6). Add a Log line.
4. "no push" from section 1, or any agent other than Claude Code → show the commands instead of running them; the run ends after the commits.
5. `git branch --show-current` is empty or the default branch (`main`, `master`, `develop`) → no push; report it and show the commands.
6. Only on Claude Code, otherwise stop here. With zero open findings: `git push -u origin HEAD` (exactly this, no other options or refspec; never force; fails → show the commands and stop). Write the body and title per the `pr` skill (sections 2-4) to `.agent/pr-body.md`, then `gh pr create --draft --title '<title>' --body-file .agent/pr-body.md` – title in single quotes (write `'` as `'\''`), without `--body`, ` -b`, ` -F`, `--repo` or ` -R` in it (rephrase; `deny` blocks them).

Final report, compact:

- **Branch / PR:** name and URL (or the commands not run and why)
- **Commits:** `git log --oneline <Base>..HEAD`
- **Vet:** counts per axis and severity, fixed ids and the fix commit, open findings, report path
- **Checks:** each Verify command → passed / failed
- **Proof:** per step, the proof you reran (`observed`) apart from what only a subagent reported (`reported`); `not provable` steps with their manual check
- **Open:** stopped or skipped steps, manual checks from `.agent/notes.md`, risks
- **Model for next:** the line from `agent-workspace` (Model recommendation) for the follow-up: the stopped `[!]` or next open step (command `/next`), else the first open `/vet` finding (command `/fix <report>#<id>`). Nothing open → leave it out.
- **Next:** review the draft PR; plan step `Risk: high` → suggest `/impact <Base>`; ask whether to delete the plan file; open roadmap milestone → `/clear`, then `/plan-commits`.

**Never** mark the PR ready, merge it, or push again after the PR without the user.
