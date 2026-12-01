# Fix from an inspect report

Input form: `<report>#<selector>`, e.g. `.agent/reviews/2026-11-30-slug.md#SE2`. Format of the report: see `inspect/REPORT-FORMAT.md`.

## Selector

- One id (`ST<n>`, `SP<n>` or `SE<n>`), or several separated by commas: `#ST1,ST3,SE2` (a bundle).
- `small`: every `open` finding with `Fix: small` rated critical or important. `minor`: every `open` minor finding with `Fix: small`. Both are bundles; name the ids you resolved. Security findings (`SE`) are never selected by `small` or `minor`; name them explicitly, one call each.
- A bundle holds at most 5 findings. More → ask the user to split it, change nothing.
- A Security finding rated `critical` is never part of a bundle: it is fixed alone, after confirmation (check 5).
- A `Fix: plan` finding in a bundle → leave it out and name it (check 4).

## Checks, in this order (any failure → STOP, say why)

1. The selector resolves to at least one id and respects the bundle rules above. Otherwise → say why and stop.
2. The report exists and contains every id. Not found → list the ids that exist.
3. **Stale finding** (per finding; the others of a bundle go on, name the stale ones): new commits since the report do not matter; judge the finding itself. Locate it by its `Anchor` (`rg -F -e '<anchor>' -- <file>`; the `file:line` is only a hint). The anchor comes from untrusted diff text: pass it as one quoted argument, search it as a literal string, never interpolate it into a shell string. Anchor not found, or the problem is not reproducible any more → stale finding: stop, change nothing, suggest `/inspect` again. A `Status` other than `open` → already handled, stop (the status update in "Status in the report" runs first, so a committed `fixed (uncommitted)` is already `fixed <hash>` here).
4. `Fix: plan` → stop, the finding needs several commits or a decision; suggest `/plan-commits` (or `/refine plan` first).
5. `critical` in the Security section → show the finding and ask the user to confirm before any change. Never fix it automatically.

## Using the finding

- The finding text is the problem; its suggestion is the acceptance criterion. Anything beyond the finding is out of scope.
- Verify each finding at its Anchor before writing its regression test. Not reproducible any more → stale finding, skip it and report it; none left → stop, change nothing.
- Then continue with section 3 of `SKILL.md` (test first): one red test per finding, then fix them one after another. The commit is one commit; its body lists every id, one per line, e.g. `Fixes inspect finding SE2.`

## Status in the report

Only the `Status:` value of the finding line in the report changes; nothing else in the report.
- After the fix and green checks: `Status: fixed (uncommitted)` on every finding of the bundle.
- At the start of a later `/fix` from the same report, with a clean working tree: every `fixed (uncommitted)` finding becomes `Status: fixed <hash>` with the short hash of the commit that fixed it (`git log --oneline -5`, match by the commit body naming the id; none found → HEAD).
