---
name: codebase-design
description: Shared vocabulary for designing deep, reusable modules - interface, depth, seam, adapter - and the rule to reuse existing code before building new. Reference only; plan-commits, next and inspect point here.
---

# Codebase design

Reference for the workflow skills. Do not run it on its own. Design **deep modules**: a lot of behaviour behind a small interface, placed at a clean seam, testable through that interface. Use these terms exactly; do not substitute "component", "service", "API" or "boundary".

## Glossary

- **Module:** anything with an interface and an implementation - function, class, package, slice. Scale-agnostic.
- **Interface:** everything a caller must know to use the module correctly: signature, invariants, ordering, error modes, required config. Wider than the type signature.
- **Implementation:** the code inside a module.
- **Depth:** behaviour a caller or test can exercise per unit of interface they must learn. **Deep** = much behaviour behind a small interface; **shallow** = interface nearly as complex as the implementation.
- **Seam:** a place where behaviour can change without editing in that place; where a module's interface lives.
- **Adapter:** a concrete thing that satisfies an interface at a seam; named by its role (slot it fills), not its content.
- **Leverage:** what callers get from depth. **Locality:** change, bugs and knowledge concentrate in one place.

## Reuse before build

Before adding a helper, service or component, search for an existing one (`rg` for names, similar behaviour, the same data). Extend or call it; build new only when nothing fits, and say why in the plan or report. Two near-copies are a missing module, not a convention.

## Deep vs shallow

When designing an interface ask: can I reduce the number of methods, simplify the parameters, hide more complexity inside? Avoid pass-through modules that only forward calls.

- **Deletion test:** imagine deleting the module. Complexity vanishes -> it was a pass-through. It reappears in N callers -> it earned its keep.
- **The interface is the test surface:** callers and tests cross the same seam. Wanting to test past the interface means the module has the wrong shape.
- **One adapter is a hypothetical seam, two adapters a real one.** Add a seam only where something actually varies.

## Testability

1. Accept dependencies, do not create them (`process(order, gateway)`, not `new Gateway()` inside).
2. Return results, do not mutate arguments or hide side effects.
3. Keep the surface small: fewer methods, fewer parameters, fewer tests.

## Avoid

- Depth as implementation-lines per interface-line: it rewards padding.
- "Interface" as only the `interface` keyword or public methods.
- "Boundary": overloaded with bounded context; say seam or interface.
