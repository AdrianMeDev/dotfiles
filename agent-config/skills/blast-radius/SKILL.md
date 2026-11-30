---
name: blast-radius
description: Shared criteria for judging the Blast Radius of a change - how much breaks, and for whom, if it is wrong - and for picking the few places to review first. Reference only; plan-commits, next, fix, inspect and impact point here.
---

# Blast Radius

Reference for the workflow skills. Do not run it on its own. Terms per `.agent/GLOSSARY.md`.

## The question

For each changed place ask: **what happens if this is wrong?** The more that breaks, and the harder it is to notice or undo, the higher the Blast Radius.

## Criteria, in this order

1. Auth, permissions, access checks.
2. Migrations, data deletion, irreversible writes.
3. Public API, contracts, file or message formats.
4. Shared code: count callers with `rg` and name the number.
5. Config, environment, deploy, CI.
6. Concurrency, transactions, ordering.
7. Money, personal data.
8. Swallowed errors, silent fallbacks.

Earlier criteria win ties. A change matching none is low.

## Scale

- **high:** matches criteria 1-3, or any criterion with wide reach (many callers, every run, production data).
- **medium:** matches criteria 4-8 with limited reach.
- **low:** local, easily reverted, covered by a test, nothing else depends on it.

## Review focus

Pick at most **3 places** per change, highest Blast Radius first. Give each `file:line`, the matching criterion and the answer to "what happens if this is wrong?" in one line. If nothing matches, say so instead of padding the list.
