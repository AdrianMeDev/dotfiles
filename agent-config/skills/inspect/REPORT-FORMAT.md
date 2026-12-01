# Report format

File: `.agent/reviews/<YYYY-MM-DD>-<slug>.md`

```markdown
# Inspect: <slug>
Date: <YYYY-MM-DD> · Fixpoint: <hash> (<base given or source>) · Range: <n commits[, + uncommitted changes]>
Previous: <earlier report path with the same fixpoint | none>
Resolved since <previous report>: <ids | none>   (only if Previous is set)
Sources: standards: <files used> · spec: <prompt path | plan steps + milestone | roadmap milestone | none found> · security: <files used>

## Standards
<one summary line: n critical, n important, n minor>

- ST1 [critical|important|minor] `file:line` – problem. Suggestion: ... Fix: small|plan
  Anchor: <symbol or short code excerpt> · Status: open

## Spec
<one summary line, or "no spec found">

- SP1 [critical|important|minor] `file:line` – problem (missing | partial | beyond spec | criterion not met). Suggestion: ... Fix: small|plan
  Anchor: <symbol or short code excerpt> · Status: open

## Security
<one summary line: n critical, n important, n minor>

- SE1 [critical|important|minor] `file:line` – problem (checklist item; what can go wrong). Suggestion: ... Fix: small|plan
  Anchor: <symbol or short code excerpt> · Status: open
```

Rules:
- The three sections are the subagents' results, verbatim; do not merge, reorder or rate across axes.
- No finding in an axis → "No findings."
- Ids count up per axis: `ST<n>`, `SP<n>`, `SE<n>`. `Fix: small` = one commit, no design decision; `Fix: plan` = several commits or a decision first.
- Findings without a `file:line` (e.g. a missing file) name the expected path instead.
- `Anchor` is line-independent: the enclosing symbol (function, class, key) or a short, literal code excerpt that stays findable when lines shift. `/fix` locates the finding by it; file without a symbol → a unique excerpt of at most one line.
- `Status` starts as `open`; only `/fix` changes it later (`fixed (uncommitted)`, `fixed <hash>`).
- `Previous:` only if an earlier report has the same fixpoint hash. Add one line under the header `Resolved since <previous report>: <ids>` (resolved since = its findings with status `fixed`, or whose anchor no longer shows the problem); new findings get fresh ids continuing the previous count.
