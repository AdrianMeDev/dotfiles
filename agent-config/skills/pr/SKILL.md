---
name: pr
description: Writes the pull request body for a finished plan or branch - ticket, summary visual, implementation, tests, Merge Danger (one-way or two-way door, Blast Radius) and open points - to .agent/pr-body.md and prints the gh command for the user. Use when the user runs /pr or asks for a PR description. Also read by next-all for its draft PR.
---

# Pull request body

Respond in the user's language; the body is English unless the project says otherwise. Conventions: see the `agent-workspace` skill. The only file you write is `.agent/pr-body.md`. **Never run `git commit`, `git push` or `gh`**; print the command instead. Exception: `next-all` runs the `gh pr create` command below itself.

## 1. Inputs

- `.agent/plan.md`: Goal, `Ticket:`, `Base:`, steps with **Verify** and **Done when**, Log (deviations and the **Decisions** per step).
- `git log --oneline <Base>..HEAD` and `git diff <Base>` (no plan: base `main`; ask only if that is empty).
- Newest vet or inspect report under `.agent/reviews/`, `.agent/notes.md` (manual checks), `.agent/GLOSSARY.md` (use its terms).
- Merge Danger: judge with the `blast-radius` skill.

## 2. Title

One Conventional Commit line, `<type>(<scope>): <description>`, at most 72 chars. With a `Ticket:` key: `<type>(<scope>): <description> [KEY]`, still at most 72 chars.

## 3. Body

Facts only, no marketing, no preamble. Sections in this order:

```markdown
## Summary
<the plan's Goal in one or two sentences, then ONE visual - section 4>

## Ticket
<KEY and link/title from the plan, or "none">

## Implementation
- `<short hash>` <commit message> – <what and why, one line>
  (one bullet per commit, in order)
- Decisions: <chosen / alternative / why, from the Log; omit when none>

## Tests
- `<Verify command>` → passed (identical commands once)
- Red test of the main step: <test name and the failing line it fixed>
- Proof: <per main behavior: command or steps -> result, label per `prove-it`; evidence stays local, describe it, do not link `.agent/`>
- Manual checks still to do: <from "Done when", `not provable` proofs and `.agent/notes.md`, or "none">

## Merge Danger
**Door:** One-way Door | Two-way Door – <one line why; destructive or hard-to-reverse changes (migrations, data, public API, deleted files, config others rely on) are one-way>
**Blast Radius:** <one word>, then who breaks if it is wrong and where to look first
**Vet:** <n> fixed in `<hash>` (ids), <n> open; report `.agent/reviews/<file>.md` (local)

## Open
- <skipped or deviating steps, assumptions, risks; or "none">
```

End the body with the pull request attribution lines the environment requires, if any.

## 4. The Summary visual

Pick the smallest view that makes the key point, next to one line of text; do not stack several:

- logic or algorithm: pseudocode
- runtime control flow: call tree
- UI structure: component tree (state and module boundaries that matter)
- file responsibility or refactor: shallow file tree
- interaction or data flow: Mermaid diagram
- a change to an existing shape: a `diff` block of that shape (calls, files, props, states), not of the code
- most of it is new, or the reader needs a copyable target: the whole block

Keep only the calls, files and boundaries the reader needs.

## 5. Write and print

1. Write the body to `.agent/pr-body.md`.
2. Print the title and this command, title in single quotes (write `'` as `'\''`), without `--body`, ` -b`, ` -F`, `--repo` or ` -R` in it (rephrase):

   `gh pr create --draft --title '<title>' --body-file .agent/pr-body.md`

3. Stop. The user runs the command.
