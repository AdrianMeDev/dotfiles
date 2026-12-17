# Report format

Compact, about 30 lines, in the user's language. Terms per `.agent/GLOSSARY.md`.

- **Step n/N done:** `<commit message>`
- **Changed:** each file with one line on what changed
- **Review first:** at most 3 places, highest Blast Radius first (`blast-radius` skill): `file:line` – criterion. If wrong: <one line>. Nothing matches → "No high-risk places."
- **Learn:** at most 3 concepts, patterns or `craft-principles` that this step applies or breaks on purpose: `file:line` – one line each, for a principle in the form of the skill (problem solved, before/after). Full explanation: `/explain`. Nothing new → omit.
- **Decisions:** at most 2 choices you made without being told by the plan or the user: chosen / alternative / why, one line each. None → omit.
- **Red test:** the failing output from before the implementation (test name and the key error line). No test possible → name the manual check instead.
- **Removed scaffold tests:** tests deleted before this suggestion per the `tdd` skill (name each, one line why); none → "none". Kept doubtful tests: say so.
- **Self-check:** result of the diff vs. **Done when** comparison; name deviations.
- **Checks:** each command -> passed / failed
- **Proof:** the block from the `prove-it` skill: claim, command or steps, result, label (`observed` | `reported` | `inferred` | `untested`), evidence path. Only `observed` counts as proven.
- **Review:** `git diff` or Zed `<space> g g`
- **Commit:**
  ```
  git add -A
  git commit -m "<message - adjusted if the implementation differs from the plan>"
  ```
  With `Ticket:` in the plan header: add `-m "Refs: <KEY>"` as a second message.
- **Next:** "After committing, run `/next` for step n+1: `<next commit message>`." Statusline or footer near or over ~150k tokens -> add: run `/clear` first.
- **Model for next:** the line from `agent-workspace` (Model recommendation) for step n+1, from its **Size:** and **Risk:**. Last step done → leave it out.
