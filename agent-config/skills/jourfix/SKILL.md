---
name: jourfix
description: Writes a short, plain-language recap of finished work for the weekly Jour Fixe (Wednesday general, Thursday project) plus a draft reply to the ticket, saved to .agent/jourfix/. Use when the user runs /jourfix or asks for a summary for the Jour Fixe, a status update or a ticket reply after a plan or task is done.
---

# Jour Fixe recap and ticket reply

Respond in the user's language; the file is written in the user's language too (ticket reply: the language of the ticket text, else the user's). Conventions: see the `agent-workspace` skill. The only file you write is `.agent/jourfix/<YYYY-MM-DD>-<slug>.md`. **Never post to the tracker, never run `git`, `gh` or `glab` write commands**; the user copies the text.

## 1. Inputs

Use the first that applies, read only what you need:
1. Argument: a plan, branch, base ref or commit range.
2. `.agent/plan.md` (Goal, `Ticket:`, steps, Log with **Decisions**), `git log --oneline <Base>..HEAD`.
3. No plan: the last commits (`git log --oneline -10`) and `git diff --stat`; ask only if the subject is still unclear.

Also read when present: `.agent/pr-body.md`, the newest report in `.agent/reviews/`, `.agent/notes.md` (open points), `.agent/GLOSSARY.md` (use its terms). Do not invent: anything not confirmed in plan, commits or code is not written down.

## 2. File

```markdown
# <title in plain words> - <date>

## Projekt-Jour-Fixe (Donnerstag)
**Ziel:** <one sentence: what problem, for whom>
**Umgesetzt:** 3-5 bullets, outcomes the user sees, no file names
**Entscheidungen:** <chosen / alternative / why, one line each; omit when none>
**Offen:** <open points, risks, manual checks still to do, or "nichts">
**Als Nächstes:** <next milestone or step, or "nichts geplant">

## Allgemein-Jour-Fixe (Mittwoch)
- 1-3 bullets that help others too: a pattern or principle applied (`craft-principles`), a pitfall found, a tool or workflow that worked. Nothing project-specific. None → "nichts Übergreifendes".

## Ticket-Antwort (<KEY or "kein Ticket">)
<draft comment, see section 3>
```

## 3. Ticket reply

- 3-6 sentences, first person ("ich"), plain words, no code, no jargon the ticket author would not know.
- Order: what was done and what changes for the reader, how it was checked (tests, manual), what is open or needs their action.
- Mention the branch or PR only when its name is known; never write a URL you were not given.
- A claim only if verified (a check that ran, a commit that exists, an `observed` proof per `prove-it`). `reported`, `inferred` or `untested` → "noch zu prüfen: ...".

## 4. Style

Short sentences, outcomes before mechanics, one idea per bullet, no praise, no filler. A colleague without project context must understand every line.

## 5. Finish

Print the file path and the Ticket-Antwort block so it can be copied from the chat. Stop. Suggest `/clear` when the context is large.
