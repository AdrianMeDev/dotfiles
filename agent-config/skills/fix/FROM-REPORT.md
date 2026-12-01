# Fix from an inspect report

Input form: `<report>#<id>`, e.g. `.agent/reviews/2026-11-30-slug.md#SE2`. Format of the report: see `inspect/REPORT-FORMAT.md`.

## Checks, in this order (any failure → STOP, say why)

1. Exactly one id (`ST<n>`, `SP<n>` or `SE<n>`). Several ids → fix the first, name the rest; one id per call, one commit.
2. The report exists and contains the id. Not found → list the ids that exist.
3. **Stale finding:** new commits since the report do not matter; judge the finding itself. Locate it by its `Anchor` (`rg` in the `file`; the `file:line` is only a hint). Anchor not found, or the problem is not reproducible any more → stale finding: stop, change nothing, suggest `/inspect` again. A `Status` other than `open` or `fixed (uncommitted)` → already handled, stop.
4. `Fix: plan` → stop, the finding needs several commits or a decision; suggest `/plan-commits` (or `/refine plan` first).
5. `critical` in the Security section → show the finding and ask the user to confirm before any change. Never fix it automatically.

## Using the finding

- The finding text is the problem; its suggestion is the acceptance criterion. Anything beyond the finding is out of scope.
- Verify the finding at its Anchor before writing the regression test. Not reproducible any more → stale finding, stop and report, change nothing.
- Then continue with section 3 of `SKILL.md` (test first). The commit message names the finding id in the body, e.g. `Fixes inspect finding SE2.`

## Status in the report

Only the `Status:` value of the finding line in the report changes; nothing else in the report.
- After the fix and green checks: `Status: fixed (uncommitted)`.
- At the start of a later `/fix` from the same report, with a clean working tree: every `fixed (uncommitted)` finding becomes `Status: fixed <hash>` with the short hash of the commit that fixed it (`git log --oneline -5`, match by the commit body naming the id; none found → HEAD).
