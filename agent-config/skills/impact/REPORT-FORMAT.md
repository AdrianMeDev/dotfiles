# Report format

File: `.agent/reviews/<YYYY-MM-DD>-impact-<slug>.md`

```markdown
# Impact: <slug>
Date: <YYYY-MM-DD> · Target: <PR #n | ref> · Range: <n commits[, + uncommitted changes]> · Blast Radius: low|medium|high

## Summary
<2-3 sentences: what the change does and what it touches>

## Review first
1. `file:line` – criterion. If wrong: <one line>.

## Callers and tests
- `symbol` – <n> callers (`rg` pattern). Tests: <files | none>.

## Reading order
1. `file` – why first.
```

Rules:
- At most 3 entries under "Review first"; nothing matches → "No high-risk places." instead of padding.
- No finding verdicts or fixes: this report guides a human review, it does not replace `/inspect`.
- Unknown caller counts or tests → write "not checked", never guess.
