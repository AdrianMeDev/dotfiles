# Pull request format

Title: the plan title as one Conventional Commit line (`<type>(<scope>): <description>`, ≤72 chars).
Body in English unless the project says otherwise; facts only, no marketing. Sections:

```markdown
## Summary
<one or two sentences: the plan's Goal>

- `<short hash>` <commit message> – <one line: what and why>
  (one bullet per commit, in order)

## Testing
- `<Verify command>` → passed (per step; identical commands once)
- Manual checks still to do: <from the plan's "Done when" and `.agent/notes.md`, or "none">

## Inspect
Report: `.agent/reviews/<file>.md` (local, not in the repo)
| Axis | critical | important | minor |
|---|---|---|---|
| Standards | n | n | n |
| Spec | n | n | n |
| Security | n | n | n |

<each important finding: id, `file:line`, one line>

## Open
- <skipped or deviating steps, assumptions from the plan, risks; or "none">
```

End the body with the pull request attribution lines the environment requires, if any.
