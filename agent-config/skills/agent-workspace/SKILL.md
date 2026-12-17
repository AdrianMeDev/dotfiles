---
name: agent-workspace
description: Shared conventions for all agent workflow skills - the local .agent/ layout, the git exclude helper, the notes.md format, legacy path fallbacks, the rule that agents never run git write or tracker commands, and the context budget. Reference only; other skills (plan-roadmap, plan-commits, next, ...) point here.
---

# Agent workspace conventions

Reference for the workflow skills. Do not run it on its own.

## Layout

All agent-generated files live under `.agent/` in the project root and stay local (never committed):

```
.agent/
  plan.md        commit plan (plan-commits), executed by next; status `[ ]` `[c]` coach `[~]` waits for commit `[x]` `[-]`
  ROADMAP.md     roadmap (plan-roadmap)
  notes.md       findings that must survive /clear
  GLOSSARY.md    domain terms (grill)
  adr/           architecture decision records, NNNN-<slug>.md (grill)
  prompts/       refined prompts, <slug>.md (refine)
  reviews/       review reports, <YYYY-MM-DD>-<slug>.md (inspect, impact)
  evidence/      proof artifacts (screenshots, logs, measurements), <YYYY-MM-DD>-<slug>/ (prove-it)
  verify.md      how to launch, check and drive this project for proofs (verify-setup)
  verify/        helper scripts and login state (storageState) for verify.md, never committed
  check.sh       fast check: lint, typecheck, fast tests (verify-setup); run by the Stop and pre-commit hooks
  jourfix/       Jour Fixe recaps and ticket reply drafts, <YYYY-MM-DD>-<slug>.md (jourfix)
  retro/         retrospective reports, <YYYY-MM-DD>-<slug>.md (retro)
```

Create files and folders lazily, only when a skill needs them.

## Keep `.agent/` out of git

Before the first write into `.agent/`, make sure it is excluded. Never touch `.gitignore`.

```sh
exclude="$(git rev-parse --git-path info/exclude)"
mkdir -p "$(dirname "$exclude")"
grep -qxF '.agent/' "$exclude" 2>/dev/null || printf '.agent/\n' >> "$exclude"
```

`--git-path` resolves correctly in worktrees. Not a git repository: skip this step.

## Legacy paths (read-only fallback)

New files are always written under `.agent/`. Old locations are only read when the new one is missing:

- plan: `.agent/plan.md`, else `.agent-plan.md`
- roadmap: `.agent/ROADMAP.md`, else `docs/ROADMAP.md`, else `ROADMAP.md`

An existing tracked roadmap (e.g. `docs/ROADMAP.md`) keeps working, including its tracked/local status handling.

## notes.md format

Append one entry per finding, newest last. Keep entries short; link files as `path:line`.

```
## <YYYY-MM-DD> <short title>
- **Where:** step n / file:line
- **Finding:** what was learned, decided or left open
- **Action:** what the user or a later step should do (or "none")
```

## Git and tracker rule

Agents never run git write actions or tracker commands: no `git commit`, `push`, `merge`, `rebase`, no `gh pr|issue create`, `gh pr merge`, no `glab`. Show the exact commands (commit message, PR text) and let the user run them. Read-only git (`status`, `diff`, `log`) is fine.

Only exception: the `next-all` skill, which only the user starts. Its `SKILL.md` lists exactly which commands it may run per agent and which stay forbidden.

## Model recommendation

A skill cannot switch the running session's model. So `next`, `fix` and `next-all` end their report with one line for the **next** piece of work, and the user switches by hand:

`**Model for next:** Haiku|Sonnet|Opus – <reason, one short clause>. Switch: /clear, /model <haiku|sonnet|opus>, then <command>.`

Pick from the step's **Size:** and **Risk:** (see `plan-commits`); without them, estimate from **Changes** or the finding:

- **Haiku:** Size `S` and Risk `low` – one file, a clear recipe (docs, config, rename, a copied pattern).
- **Sonnet:** the default – Size `M`, or `S` with Risk `medium`.
- **Opus:** Size `L` or Risk `high`, or the work needs a design choice, crosses modules, or the cause is still unclear (security, migration, concurrency).

Unsure between two → the larger one. Same model as now → "keep <model>" and leave out the switch. Nothing left to do → leave out the line. pi (local models): leave out the line.

## Context budget

Stay below ~150k tokens per agent. Persist state in `.agent/plan.md` and `.agent/notes.md` instead of the conversation, read files in parts, filter long command output, and suggest `/clear` between steps. Check usage in the Claude Code statusline (context %, tokens/150k) or the pi footer.
