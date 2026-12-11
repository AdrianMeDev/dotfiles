---
name: prove-it
description: Proof guideline - before calling work done, exercise the real surface (CLI, API, UI, file) and show evidence that matches the claim; label what is observed, inferred or untested. Reference only; plan-commits, next, next-all, fix, diagnose, vet, pr and jourfix point here.
---

# Prove it

Reference for the workflow skills. Do not run it on its own.

A green test, a build or "it compiles" is a proxy. Done means you ran the changed behavior the way its user does and looked at the result yourself.

## Match the evidence to the claim

Pick the lightest row that covers the claim. A typo is not a reason to start the app.

| Claim | Proof |
|---|---|
| Text, docs, comments | the diff, plus links or anchors it touches |
| Config, rendering, file output | run the tool, then read the produced file or `diff` it against the expected one |
| Logic behind a public interface | the keeper test per the `tdd` skill, seen red first |
| Behavior of a CLI, script or service | run the real command or request; quote command, exit code and the relevant output lines |
| UI looks | a screenshot of the changed state |
| UI interaction | the exercised sequence (steps, then the resulting state); one final screenshot is not enough |
| Performance | before/after measurements on the same setup, run count and spread; name what limits the number |
| Installer, service, machine-wide change | silent install in a VM reset to a clean checkpoint: exit code, verbose log, the installed state; uninstall/upgrade if they matter (`verify-setup`, `VM.md`) |
| Bug fix | reproduce it on the reported surface before the fix, repeat the same steps after |

Tests stay under **Verify**; the proof is the extra look at the real surface. Both can be the same command when the surface is the test itself (a library).

## Rules

- **Use the project's own commands.** Run, setup and test commands come from the repo (README, package scripts, Makefile, `.zed/tasks.json`, `.agent/verify.md`). Never invent one. None found: say so, name the manual check and suggest `/verify-setup`.
- **A failed check: suspect the check first.** Wrong directory, stale build, cached output, wrong port. Then suspect the code.
- **Read the real value,** not a file mtime, a log line that says "ok" or the agent's own summary.
- **Login:** follow the recipe's Test login. Credentials only from environment variables; never print them or write them into reports, logs or evidence. Login state stays under `.agent/verify/`.
- **Side effects count:** a file written, a row inserted, a message sent. Check them, not just the screen.
- **Worker output is a claim.** What a subagent reports is `reported`, until you ran its proof yourself.
- **No proof possible** (missing access, hardware, production-only state): write `not provable: <reason>` and the exact manual check for the user. Never weaken the check to make it pass.
- **Keep it reproducible:** a command the reviewer can rerun beats a one-off look.

## Labels

Every claim in a report carries one label:

- `observed` - you ran it in this session and saw the result;
- `reported` - a subagent or tool said so, you did not rerun it;
- `inferred` - follows from code you read, not run;
- `untested` - nobody checked it yet.

Only `observed` counts as proven.

## Evidence

Short output goes into the report: command, exit code, at most 10 relevant lines. Anything larger (screenshots, logs, traces, measurements) goes to `.agent/evidence/<YYYY-MM-DD>-<slug>/`; the report names the path. Excluded from git like all of `.agent/` (see `agent-workspace`).

## Proof block

Reports use this block (one line per claim):

```
**Proof:**
- <claim> - `<command or steps>` -> <result> [observed | reported | inferred | untested] (<evidence path, if any>)
```

`not provable: <reason>` replaces the command, followed by the manual check.
