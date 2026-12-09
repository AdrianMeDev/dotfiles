# Correctness axis: checklist and severity

## Sources

- the diff and the code around it (callers, tests); only issues the diff introduces or worsens
- the `blast-radius` skill for the severity of a wrong change
- the `codebase-design` skill for interface, seam and reuse questions

## Checklist

- **Logic errors** – wrong condition, off-by-one, inverted check, wrong operator, unreachable branch.
- **Edge cases** – empty, null, zero, maximum, duplicate or unexpected input; first and last element.
- **Error handling** – swallowed errors, missing cleanup, partial state after a failure, wrong exit code.
- **State and ordering** – race conditions, stale state, wrong call order, non-idempotent re-runs.
- **Contracts** – changed signature, format or behavior that callers or tests still rely on.
- **Tests** – a changed behavior without a test that would fail if it broke.

## Severity

- `critical` – data loss, wrong result in the main path, crash or breakage for most users.
- `important` – wrong result or breakage in a realistic edge case or for a subset of users.
- anything below that is `minor`: do not report it.

## Failure scenario (required)

Each finding states one concrete sequence: the input or state, the call path, and the wrong outcome. Style, naming and refactoring wishes have no failure scenario and are not findings.
