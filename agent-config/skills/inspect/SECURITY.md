# Security axis: sources and checklist

## Sources (use what exists)

- the user's global instructions (section "Sicherheit & Compliance") and `CLAUDE.md` / `AGENTS.md` of the repository
- the `blast-radius` skill, criteria 1 (auth, permissions), 2 (irreversible writes) and 7 (money, personal data)
- only issues the diff introduces or worsens; no general audit of untouched code

## Checklist

- **Input validation** – external input (request, file, CLI argument, message) used without validation or type check.
- **Queries** – string-built SQL or shell commands; queries must be parametrized, commands must not take unescaped input.
- **Authorization** – access checked only on the client or not at all; it must be enforced server-side, per resource.
- **Secrets and customer data** – tokens, passwords, keys or real customer data in code, logs, test data, fixtures or prompts; `.env` or secret files committed.
- **Error messages** – stack traces, paths, SQL or personal data exposed in error messages or responses.
- **Irreversible writes** – migrations or deletions run against shared systems, or without a way back.
- **Dependencies** – new packages without a stated reason (license, maintenance, size).

## Severity

- **critical:** exploitable now (missing authorization, injection, leaked secret) or touches Blast Radius criterion 1, 2 or 7 (`blast-radius` skill) without protection.
- **important:** weakens a protection or lacks a check that the code around it has.
- **minor:** hardening without a concrete attack path.
Each finding names the checklist item and what an attacker or a mistake can do. No speculation: only what the diff shows.
