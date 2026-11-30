# Coach mode

The user writes the implementation; you prepare, hint and review. Same rules as `SKILL.md`: one step, never run `git commit`/`git push`, terms per `.agent/GLOSSARY.md`, user's language.

## `/next coach` - start

1. Gates from `SKILL.md` section 2 apply (a `[~]` step with uncommitted changes still stops you). Take the first `[ ]` step and announce it: **"Step n/N (coach): <commit message>"**.
2. Write only the red test for the step (per the `tdd` skill) and run it. Keep the failing output. No test possible: name the manual check.
3. Mark the step `[c] (on <short hash of current HEAD>)` and add a Log line.
4. Report (about 15 lines): the red test output, the places to change (`file:line`, picked with the `blast-radius` skill), 2-3 hints (what to do, not the code), and: "Implement it yourself, then run `/next`. Stuck: `/next hint`."

## `/next hint` and `/next solution`

Only for a `[c]` step. Level is kept in the plan Log (the fork has no history):
- `hint`: read the Log, give the next more concrete hint (level 1 idea, level 2 approach, level 3 pseudo-code), log "hint level n".
- `solution`: show the full solution as text in the report, log "solution shown". Do not write it into the files; the user types it in.

## `/next` on a `[c]` step - review

1. Run the step's **Verify** command and the red test from before. Read `git diff`.
2. Feedback in two lists:
   - **Must fix:** failing tests, wrong behavior, missing **Done when** items, high-Blast-Radius problems (`blast-radius` skill).
   - **Could improve:** naming, structure, small simplifications, with `file:line`.
3. Never rewrite the user's code: name the place and the reason, show at most a 1-3 line snippet when needed.
4. Any Must fix: the step stays `[c]`, stop. The user fixes it and runs `/next` again.
5. No Must fix: do the self-check from `SKILL.md` section 5, mark `[~] (on <short hash of current HEAD>)`, report in `REPORT-FORMAT.md` (the red test and the user's code go into one commit), stop.
