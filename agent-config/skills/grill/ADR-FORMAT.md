# ADR format

Files: `.agent/adr/NNNN-<slug>.md`, numbered sequentially (`0001-...`). Scan the folder for the highest number and add one. Create the folder lazily.

```md
# {Short title of the decision}

{1-3 sentences: context, what was decided, and why.}
```

An ADR can be one paragraph. Optional, only when they add value: **Considered options** (rejected alternatives worth remembering), **Consequences** (non-obvious effects).

## When a decision changes

The code says what the app does; an ADR adds why. When the code moves on from an ADR, write a new ADR for the new decision, list the old approach under Considered options ("we did this, dropped it, because ...") and delete the old ADR; git keeps it. Also delete any ADR that fails the bar below.

## When to write one

All three must be true: hard to reverse, surprising without context, a real trade-off. Typical: architectural shape, integration patterns, technology with lock-in, boundary decisions, deliberate deviations from the obvious path, constraints not visible in code, non-obviously rejected alternatives.
