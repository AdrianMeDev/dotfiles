---
name: verify-setup
description: Writes or refreshes .agent/verify.md - the project's recipe to launch, health-check, drive and clean up the app for proofs, with a short feature map - and runs it once end to end before handing it over. Use when the user runs /verify-setup, or when prove-it finds no way to exercise the app. Optional argument - a feature or surface to focus on.
---

# Verify setup: a proof recipe for this project

Respond in the user's language. Conventions: see the `agent-workspace` skill. **Change no product code, run no git write commands.** You write only `.agent/verify.md`, `.agent/check.sh`, helper scripts and login state under `.agent/verify/`, and evidence under `.agent/evidence/`. The recipe is read cold by a later agent mid-task: concrete commands, no placeholders. Proof rules: the `prove-it` skill.

## 1. Gates

- `.agent/verify.md` exists → refresh mode: keep what still works, fix what drifted, say what changed.
- Production systems: never. An external test system (identity provider, sandbox) only when the user names it in section 2, and only to sign in. Credentials only from environment variables the user sets (section 3, Test login); never read `.env` or secret files, never print a credential.
- A VM target: control, reset or start only the VM the user names; never create or delete checkpoints.

## 2. Work it out with the user

Every project differs: there is no default stack or login. Read first, then ask what the repo cannot tell you, then write it down.

Answer from README, package scripts, Makefile, `docker-compose*`, `.zed/tasks.json`, `.vscode/`, CI files and existing e2e tests:

- **Stack:** one repo or several (e.g. frontends and a backend in sibling folders)? If several, ask for their paths. Per service: start command, order, port, ready signal. The recipe lives in the repo you work in and points to the others by path; never edit them.
- **Login:** does the app need one? Find what you can (auth config, login routes, OIDC settings), then ask: which mechanism (none, own form, SSO/OIDC redirect, API token, ...), which test user (seed data, a test system, none yet) and which env var names hold its credentials. No usable test user → login features stay `not provable` under Gotchas.
- **Target:** where must it run? Usually here. Installers, services, drivers or machine-wide changes (e.g. a WiX MSI) → a disposable VM reset to a clean checkpoint each run: follow `VM.md` (next to this file) and ask its questions.
- **Surface:** what does a user touch - CLI, web UI, API, desktop app, library? Pick the main one, list the rest.
- **Launch:** the project's own start command, ports, env vars with safe local defaults, seed data. How you know it is ready (a log line, a prompt, an endpoint that answers with real data).
- **Drive:** how an agent exercises it - existing e2e harness first (Playwright, Cypress, test client); for a web UI without one, a small Playwright script under `.agent/verify/` run with an already installed Playwright (adding it to the project only after asking); else plain commands, `curl`, or a browser tool the agent has.
- **Observe:** what can be captured - output and exit code, response bodies, screenshots, files written, DB rows, logs.
- **Isolate:** can it run beside the user's own instance (other port, temp data dir)? If not, say so in the recipe.

Ask in one short round, each question with your recommendation (the user may answer "decide"). Never ask for credential values, only for variable names. Note what you decided as an assumption.

## 3. Write `.agent/verify.md`

Exclude `.agent/` from git first (snippet in `agent-workspace`). Sections, in this order:

```markdown
# Verify: <project>
Updated: <YYYY-MM-DD> · Surface: <main> (also: <others>) · Target: <here | VM <name> @ <checkpoint>>

## Stack
| Service | Path | Start | Port | Ready when |
|---|---|---|---|---|
## Launch
<exact command(s), ready signal, how to stop it>
## Doctor
<one read-only check: right build, port owned by us, healthy>
## Test login
<"none", or mechanism, login URL, where the test user lives, env var names only (e.g. E2E_USER, E2E_PASSWORD), script and state file under .agent/verify/>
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

**Test login rules** (only if the app has a login): the recipe holds variable names, never values. Check they are set with `test -n "$<VAR>"`, never `echo`; unset → ask the user to export them in their shell and skip the login features. Drive the login the way the recipe says, reading credentials from the environment (e.g. `process.env` in Playwright); for a redirect login (SSO/OIDC, e.g. Keycloak) follow the redirect, sign in, wait for the way back and assert a signed-in element. Keep reusable login state (e.g. Playwright `storageState`) in `.agent/verify/`, sign in again when it expires. Screenshot after sign-in, never the filled form. On an external test system only sign in: change no users, roles or settings.

## 3b. Write `.agent/check.sh` (the fast check)

One script with the project's own lint, typecheck and fast unit tests, target under ~60 s; template: `agent-config/templates/check.sh`. Only commands that exist in this repo (package scripts, CI file, README); no app launch, no e2e, no network. `set -euo pipefail`, exit non-zero on any failure. The Claude Code Stop hook runs it before "done", and the git pre-commit hook from `agent-config/templates/pre-commit` runs it before every commit. Run it once: it must pass on a clean checkout, or name the pre-existing failures under Gotchas instead of dropping the command. Exists already → refresh it like the recipe.

## 4. Run it once

A recipe nobody ran is a draft. Launch, Doctor, drive **one** feature from the table, capture its evidence, Cleanup. Then check the evidence still exists and nothing you started is still running. Fix the recipe and repeat until it holds; clean up after every failed try. A feature that needs something you lack (login, hardware, external service) stays in the table with the prerequisite under Gotchas - never weaken its "Proven when".

## 5. Report

At most ~15 lines: the recipe path, the surface, the feature you drove with its proof block (`prove-it`), assumptions, and what stays unproven. Remind the user that `.agent/verify.md` and `.agent/check.sh` are local; copying them into the repo is their call. If `$(git rev-parse --git-path hooks)/pre-commit` is missing and the project has no hook manager (husky, lefthook, pre-commit), show the two install lines from `agent-config/templates/pre-commit` for the user to run.
