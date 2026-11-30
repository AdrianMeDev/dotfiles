# Fix from an inspect report

Input form: `<report>#<id>`, e.g. `.agent/reviews/2026-11-30-slug.md#SE2`. Format of the report: see `inspect/REPORT-FORMAT.md`.

## Checks, in this order (any failure → STOP, say why)

1. Exactly one id (`ST<n>`, `SP<n>` or `SE<n>`). Several ids → fix the first, name the rest; one id per call, one commit.
2. The report exists and contains the id. Not found → list the ids that exist.
3. **Stale report:** the header `Fixpoint:` and `Range:` must still match HEAD: `git rev-list --count <fixpoint>..HEAD` equals the number of commits in `Range:`. Differs → the `file:line` may be stale; stop and suggest running `/inspect` again.
4. `Fix: plan` → stop, the finding needs several commits or a decision; suggest `/plan-commits` (or `/refine plan` first).
5. `critical` in the Security section → show the finding and ask the user to confirm before any change. Never fix it automatically.

## Using the finding

- The finding text is the problem; its suggestion is the acceptance criterion. Anything beyond the finding is out of scope.
- Verify the finding at its `file:line` before writing the regression test. Not reproducible any more → stop and report, change nothing.
- Then continue with section 3 of `SKILL.md` (test first). The commit message names the finding id in the body, e.g. `Fixes inspect finding SE2.`
