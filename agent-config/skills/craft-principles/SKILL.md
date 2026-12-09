---
name: craft-principles
description: Shared craft principles for readable, changeable code (small functions, ETC, DRY as knowledge, orthogonality, reversibility, crash early, tracer bullets) and the rule to teach each applied principle to the user. Reference only; plan-commits, next, explain and inspect point here.
---

# Craft principles

Reference for the workflow skills. Do not run it on its own. Own wording; ideas from Clean Code (R. C. Martin) and The Pragmatic Programmer (Hunt, Thomas). Project rules beat this list. Module vocabulary is in `codebase-design`.

## Guiding question

**ETC - easier to change:** does this make the next likely change easier or harder? When two designs tie, take the one that is easier to change.

## Principles

- **One job per function:** a function does one thing, at one level of abstraction; its name says what, the body says how. Sign of a breach: you need a comment to label sections, or "and" in the name.
- **Names carry intent:** a name answers why it exists and what it does. No abbreviations, no type tags, no noise words (`data`, `info`, `Manager`).
- **Few arguments, no flags:** a boolean argument means two functions in one; split it. More than three arguments: group them into a type.
- **Command-query separation:** a function either changes state or returns information, not both.
- **Comments explain why:** never what the code already says. A comment that explains confusing code is a rename or extract waiting to happen.
- **Flat control flow:** guard clauses and early returns instead of deep nesting.
- **DRY is about knowledge:** one fact, rule or decision has one home. Two lines that look alike but change for different reasons are not duplication; do not merge them.
- **Orthogonality:** changing one thing touches one place. Test: if requirement X changes, how many modules change?
- **Law of Demeter:** talk to direct collaborators, not to what they return (`a.b().c()`).
- **Depend on abstractions at the edges:** business rules do not import frameworks, databases or clocks; they receive them (see Testability in `codebase-design`).
- **Open for extension where it varies:** add a seam only where something already varies (two real cases), not for imagined futures.
- **Reversibility:** no decision is final. Hide vendor, storage and framework choices behind one module so replacing them stays a local change.
- **Crash early:** validate at the boundary, fail loudly with a clear message; never swallow an error to keep going.
- **Design by contract:** state what a function requires, guarantees and keeps true (types, assertions, tests).
- **Tracer bullet:** build the thinnest end-to-end slice first (UI to storage), then widen it. Differs from a throwaway prototype: the slice stays.
- **Broken windows:** do not leave known rot in the lines you touch; fix it or log it in `.agent/notes.md`.

## Scope rule (boy scout, limited)

Leave the code you touch cleaner, but only inside lines the step already changes. Everything else is a note in `.agent/notes.md`, not part of the diff.

## Teach what you apply

The user wants to learn these. When a diff applies, or consciously breaks, a principle, the report's **Learn** entry names it:

`<principle> - file:line - the problem it solves here, in one sentence; before/after in one line`

At most 3 per step. Full lesson on request: `/explain` (its concepts section covers these principles). Name a principle only when the diff really shows it; do not decorate.
