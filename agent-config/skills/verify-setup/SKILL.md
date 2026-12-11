---
name: verify-setup
description: Writes or refreshes .agent/verify.md - the project's recipe to launch, health-check, drive and clean up the app for proofs, with a short feature map - and runs it once end to end before handing it over. Use when the user runs /verify-setup, or when prove-it finds no way to exercise the app. Optional argument - a feature or surface to focus on.
---

# Verify setup: a proof recipe for this project

Respond in the user's language. Conventions: see the `agent-workspace` skill. **Change no product code, run no git write commands.** You write only `.agent/verify.md` and evidence under `.agent/evidence/`. The recipe is read cold by a later agent mid-task: concrete commands, no placeholders. Proof rules: the `prove-it` skill.

## 1. Gates

- `.agent/verify.md` exists → refresh mode: keep what still works, fix what drifted, say what changed.
- Needs secrets, production or shared systems to start → stop and name what is missing; never read `.env` or secret files.

## 2. Read the repo, ask only what you cannot see

Answer from README, package scripts, Makefile, `docker-compose*`, `.zed/tasks.json`, `.vscode/`, CI files and existing e2e tests:

- **Surface:** what does a user touch - CLI, web UI, API, desktop app, library? Pick the main one, list the rest.
- **Launch:** the project's own start command, ports, env vars with safe local defaults, seed data. How you know it is ready (a log line, a prompt, an endpoint that answers with real data).
- **Drive:** how an agent exercises it - existing e2e harness first (Playwright, Cypress, test client), else plain commands, `curl`, or a browser tool the agent has.
- **Observe:** what can be captured - output and exit code, response bodies, screenshots, files written, DB rows, logs.
- **Isolate:** can it run beside the user's own instance (other port, temp data dir)? If not, say so in the recipe.

Missing facts → one short question round; otherwise decide and note the assumption.

## 3. Write `.agent/verify.md`

Exclude `.agent/` from git first (snippet in `agent-workspace`). Sections, in this order:

```markdown
# Verify: <project>
Updated: <YYYY-MM-DD> · Surface: <main> (also: <others>)

## Launch
<exact command(s), ready signal, how to stop it>
## Doctor
<one read-only check: right build, port owned by us, healthy>
## Drive
<how to run one action, with real commands, routes or selectors from this repo>
## Evidence
<what to capture per claim type and where: .agent/evidence/<date>-<slug>/>
## Cleanup
<stop what the recipe started, by PID or container name - never by process name; evidence stays>
## Features
| Feature | Reach it | Drive | Proven when |
|---|---|---|---|
| <3-5 user-facing features> | <route, command, menu> | <command or steps> | <observable end state> |
## Gotchas
- <prerequisite, flaky part, seed data a feature needs>
```

## 4. Run it once

A recipe nobody ran is a draft. Launch, Doctor, drive **one** feature from the table, capture its evidence, Cleanup. Then check the evidence still exists and nothing you started is still running. Fix the recipe and repeat until it holds; clean up after every failed try. A feature that needs something you lack (login, hardware, external service) stays in the table with the prerequisite under Gotchas - never weaken its "Proven when".

## 5. Report

At most ~15 lines: the recipe path, the surface, the feature you drove with its proof block (`prove-it`), assumptions, and what stays unproven. Remind the user that `.agent/verify.md` is local; copying it into the repo is their call.
