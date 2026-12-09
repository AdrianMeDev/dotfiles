# Standards axis: sources and smells

## Sources (use what exists)

- `CLAUDE.md` / `AGENTS.md` in the repository, and the user's global instructions
- `.editorconfig`, linter and formatter configs, `scripts/check.sh` or the CI config
- the existing code style around the changed lines (naming, structure, tests)
- `.agent/GLOSSARY.md` (terms used in code and names)
- `craft-principles` skill (the principles below are its violations)
- design vocabulary (module, interface, depth, seam) and reuse before build: `codebase-design` skill
- project rules beat general smells; a smell is only a finding if it is introduced or worsened by the diff

## Code smells (names are common vocabulary, descriptions are our own)

- **Long function** – does several things; needs a comment to explain its sections. → fix: extract named steps.
- **Long parameter list** – callers must remember order and meaning. → fix: group related values into one object.
- **Duplicated code** – the same logic in two places that will drift. → fix: extract one shared helper.
- **Large class / module** – many unrelated responsibilities. → fix: split by responsibility.
- **Feature envy** – a function mostly works on another module's data. → fix: move the logic next to the data.
- **Primitive obsession** – raw strings or numbers where a small type would carry meaning. → fix: introduce a small type.
- **Shotgun surgery** – one change forces edits in many places. → fix: gather the scattered parts into one module.
- **Dead code** – unused branches, parameters, imports, commented-out code. → fix: delete it.
- **Speculative generality** – hooks and options nobody uses yet. → fix: remove what nobody uses.
- **Magic values** – unexplained literals. → fix: name the literal as a constant.
- **Unclear naming** – names that hide intent or contradict the glossary. → fix: rename to the intent or glossary term.
- **Weak tests** – new logic without tests, or tests that cannot fail. → fix: add a test that can fail for the new behavior.
- **Error handling** – swallowed errors, secrets or sensitive data in messages, unvalidated input. → fix: handle or propagate, validate input, keep sensitive data out of messages.
- **Data clumps** – the same few values travel together through signatures or fields. → fix: bundle them into one type.
- **Repeated switches** – the same case distinction on one kind of value appears in several places. → fix: centralize it in one place or use polymorphism.
- **Divergent change** – one module changes for several unrelated reasons. → fix: split it per reason to change.
- **Message chains** – a caller walks a long chain (`a.b().c().d()`) and knows the structure behind it. → fix: ask the first object for what you need.
- **Middle man** – a module only forwards calls and adds nothing. → fix: let callers use the target directly.
- **Flag argument** – a boolean parameter switches between two behaviours. → fix: split into two functions.
- **Mixed levels of abstraction** – one function mixes high-level steps with low-level detail. → fix: extract the detail into named steps.
- **Deep nesting** – more than ~3 levels of `if`/loops. → fix: guard clauses, early return, extract.
- **Query with side effect** – a function returns information and also changes state. → fix: separate command and query.
- **What-comment** – a comment repeats or excuses the code. → fix: rename or extract; keep only comments that say why.
- **Knowledge duplicated** – the same rule or fact lives in two places in different shapes (validation, constants, schema vs. code). → fix: give it one home.
- **Hard-wired choice** – vendor, storage or framework calls spread through business code. → fix: hide it behind one module.
- **Silent failure** – invalid state is tolerated or an error swallowed so the program continues. → fix: validate at the boundary and fail loudly.
- **Refused bequest** – a subtype ignores or overrides most of what it inherits. → fix: use composition or drop the inheritance.

## Severity

A smell is a judgement call, at most `minor` unless a Failure scenario exists (a concrete input or state in which it causes a wrong result). Project rules override this list.
