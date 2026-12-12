# Workflow-Leitfaden: so arbeitest du mit den Skills

Kurzfassung für den Alltag. Details und Optionen: `README.md` Abschnitt 4. Unsicher, was passt? `/flow <anliegen>`.

## 1. Die Grundidee

- **Du entscheidest, der Agent führt aus.** Plan freigeben, Schritt prüfen, selbst committen. Git-, PR- und Ticket-Aktionen macht der Agent nicht (Ausnahme: `/next-all`, nur von dir gestartet).
- **Ein Schritt = ein Commit = ein `/next`.** Kleine Diffs lassen sich prüfen. Große nicht.
- **Gedächtnis liegt in Dateien, nicht im Chat:** `.agent/plan.md`, `.agent/notes.md`, `.agent/ROADMAP.md`. Darum ist `/clear` zwischen den Schritten gefahrlos und spart Tokens.
- **Test zuerst:** erst roter Test, dann minimaler Code (`tdd`). Ein Bericht ohne roten Test ist ein Warnsignal.
- **Beweis statt Behauptung:** grüne Tests sind ein Stellvertreter. Jeder Schritt hat ein Feld **Proof:**; der Agent führt die Änderung über die echte Oberfläche aus und zeigt den Beleg (`prove-it`). Nur `observed` gilt als bewiesen, `reported`/`inferred`/`untested` prüfst du selbst. Kann der Agent die App nicht bedienen: `/verify-setup`.
- **Prüfen statt erinnern:** wiederkehrende Fehler werden zur Lint-Regel oder zum Check, nicht zu mehr Text. Hooks linten jede geänderte Datei und führen `.agent/check.sh` vor „fertig“ und vor jedem Commit aus (README Abschnitt 3).
- **Gute Prompts sparen Runden:** ein geschärfter Auftrag (`/refine`) ist billiger als drei Korrekturen.

## 2. Alle Skills auf einen Blick

### Befehle, die du aufrufst

| Phase | Skill | Wofür | Ergebnis |
|---|---|---|---|
| Orientieren | `/flow` | passenden Befehl bzw. Kette empfehlen | nur Empfehlung |
| Klären | `/grill` | Idee oder Entscheidung in Fragerunden prüfen | `.agent/GLOSSARY.md`, `.agent/adr/` |
| Klären | `/refine` | rohen Auftrag oder Ticket schärfen | `.agent/prompts/<slug>.md` |
| Planen | `/plan-roadmap` | großes Vorhaben in Meilensteine | `.agent/ROADMAP.md` |
| Planen | `/plan-commits` | Aufgabe oder Meilenstein in Commit-Schritte | `.agent/plan.md` |
| Umsetzen | `/next` | genau einen Schritt, dann Stopp | Code + Commit-Vorschlag |
| Umsetzen | `/next coach` | du schreibst, der Agent liefert roten Test, Hinweise, Feedback | du lernst |
| Umsetzen | `/next-all` | ganzen Plan autonom, mit `/vet` | Commits (Claude Code: Draft-PR) |
| Korrigieren | `/fix` | kleine Korrektur, Test zuerst | Code + Commit-Vorschlag |
| Korrigieren | `/diagnose` | schwerer oder flaky Fehler | Fix, Regressionstest, Befund in `notes.md` |
| Prüfen | `/vet` | eine Review-Runde, nur wichtige Befunde, behebt Kleines | `.agent/reviews/` |
| Prüfen | `/inspect` | volles Review: Standards, Spec, Security | `.agent/reviews/` |
| Prüfen | `/verify-setup` | Rezept, mit dem der Agent die App startet und bedient, um Änderungen zu beweisen, plus schneller Check | `.agent/verify.md`, `.agent/check.sh` |
| Prüfen | `/impact` | Review-Leitfaden für Diff oder PR, auch fremde | `.agent/reviews/` |
| Abschließen | `/jourfix` | Kurzfassung für Jour Fixe (Mi allgemein, Do Projekt) und Ticket-Antwort zum Kopieren | `.agent/jourfix/<datum>-<slug>.md` |
| Abschließen | `/pr` | PR-Beschreibung mit Merge Danger | `.agent/pr-body.md` + `gh`-Befehl |
| Lernen | `/explain` | Code so erklären, dass du ihn selbst änderst | Erklärung |
| Lernen | `/explain-project` | ganzes Projekt für Einsteiger | Erklärung |
| Lernen | `/wait-what` | letzte Agent-Nachricht einfach neu erklären | Erklärung |
| Verbessern | `/retro` | Skills und Anweisungen nach einem Meilenstein verbessern | `.agent/retro/` |

### Referenz-Skills (kein Befehl, andere Skills laden sie)

| Skill | Inhalt | Genutzt von |
|---|---|---|
| `agent-workspace` | `.agent/`-Layout, Git-Regel, Kontextbudget | alle Workflow-Skills |
| `tdd` | rot-grün-refactor, gute und schlechte Tests | `next`, `fix`, `diagnose` |
| `prove-it` | Beweis über die echte Oberfläche statt Stellvertreter, Belegarten, Labels | `plan-commits`, `next`, `next-all`, `fix`, `diagnose`, `vet`, `pr`, `jourfix` |
| `codebase-design` | tiefe Module, Interface, Seam, erst wiederverwenden | `plan-commits`, `next`, `inspect`, `vet` |
| `craft-principles` | ETC, kleine Funktionen, DRY, Orthogonalität, Crash early, Tracer Bullets | `plan-commits`, `plan-roadmap`, `next`, `explain`, `inspect` |
| `blast-radius` | wie viel bricht bei einem Fehler, wo zuerst prüfen | `plan-commits`, `next`, `fix`, `inspect`, `impact` |
| `writing-for-agents` | Regeln für Skills, `CLAUDE.md`, `AGENTS.md` | `retro`, beim Schreiben von Skills |

## 3. Der Hauptweg

```
Idee unklar?        /grill
Ticket oder grob?   /refine <roadmap|commits|fix> <text>
Groß (Wochen)?      /plan-roadmap  →  je Meilenstein ↓
Plan                /plan-commits  →  Plan lesen, anpassen, freigeben
Umsetzung           /clear → /next → prüfen → selbst committen → /clear → /next → …
Plan fertig         /vet <base>  →  (optional /inspect <base>, /impact <base>)
PR                  /pr  →  gh-Befehl selbst ausführen
Jour Fixe / Ticket  /jourfix  →  Text kopieren, Ticket-Antwort selbst posten
Danach              /retro
```

Kleine Aufgabe: `/fix` oder `/plan-commits` → `/next` → committen. Fehler: klein `/fix`, schwer `/diagnose`.

## 4. Wie du das Beste herausholst

**Vor dem Plan**
1. Bei Unklarheit `/grill`: Begriffe und schwer umkehrbare Entscheidungen jetzt klären, nicht im Code.
2. Aufträge mit Ziel, Akzeptanzkriterien und Grenzen formulieren (`/refine` macht das für dich).
3. Große Vorhaben in **vertikale Scheiben** schneiden: erst ein dünner Durchstich von UI bis Datenbank (Tracer Bullet), dann verbreitern.

**Den Plan prüfen, bevor du freigibst**
4. Pro Schritt: ein klarer Commit-Titel, ein `Verify`-Befehl, ein `Done when`. Fehlt eins, nachfragen.
5. Schritte mit `Risk: high` zuerst und besonders genau ansehen. Zu große Schritte splitten lassen.
6. Der Abschnitt `## Design` nennt betroffene Module und wiederverwendeten Code. Existiert schon etwas Passendes? Dann nicht neu bauen.

**Pro Schritt**
7. `/clear` vor jedem `/next`, spätestens bei ~150k Token (Statusline).
8. Den Bericht von oben lesen: **Review first** (dort zuerst im Diff schauen), **Red test**, **Self-check**, **Decisions**, **Learn**.
9. Selbst committen mit dem vorgeschlagenen Conventional-Commit. Erst dann `/next`. Nicht zwei Schritte stapeln.
10. Etwas unklar? `/wait-what` für die letzte Nachricht, `/explain` für den Code, `/next coach`, wenn du es selbst schreiben willst.

**Am Ende**
11. `/vet <base>` immer. `/inspect` bei Risiko oder vor wichtigen Releases. `/impact` vor dem PR oder für fremde PRs.
12. Befunde nach `Fix: small` mit `/fix <bericht>#small` bündeln, `Fix: plan` mit `/plan-commits`.
13. `/pr` schreibt die Beschreibung, die Merge-Danger-Einschätzung (Einbahnstraße oder Tür in beide Richtungen) prüfst du selbst.
14. `/retro`: wiederkehrende Fehler des Agenten werden zuerst zur Lint-Regel, dann zum Test oder Check, erst zuletzt zur Regel in `CLAUDE.md`/`AGENTS.md`; nie zur Dauerkorrektur im Chat.

## 5. Lernen nebenbei (Clean Code, Pragmatic Programmer)

- Der Bericht von `/next` und `/fix` nennt unter **Learn** höchstens 3 Prinzipien aus `craft-principles`, die der Schritt anwendet: Prinzip, `datei:zeile`, gelöstes Problem, vorher/nachher.
- Vertiefen: `/explain` (Abschnitt "Concepts" erklärt die Prinzipien am echten Diff). Selbst üben: `/next coach`.
- `/inspect` zeigt dieselben Prinzipien als Smells (z. B. Flag argument, Silent failure), also die Gegenprobe.
- Leitfrage für jeden Diff, den du prüfst: *Macht das die nächste Änderung leichter oder schwerer?* (ETC)

## 6. Typische Fehler

| Fehler | Besser |
|---|---|
| Plan ungelesen freigeben | Schritte, Verify, Risk und Design prüfen |
| Mehrere Schritte ohne Commit | ein Schritt, ein Commit, dann `/next` |
| Alles in einem langen Chat | `/clear` zwischen Schritten, Gedächtnis liegt in `.agent/` |
| Agent rät bei einem Bug | `/diagnose` statt Raten; erst Ursache, dann Fix |
| Review nur über den Chat | `/vet` bzw. `/inspect` mit gespeichertem Bericht |
| Auf `/next-all` bei unklarem Plan setzen | erst `/next` einzeln, `/next-all` nur bei gut verstandenem Plan |
| Gleiche Korrektur wiederholt | `/retro`: Lint-Regel oder Check, Text in `CLAUDE.md`/`AGENTS.md` nur als letzte Wahl |
| Alte Roadmap ohne Proof-Felder | `/verify-setup`, dann `/plan-roadmap` (Update-Modus bringt offene Meilensteine aufs neue Format), dann `/plan-commits` |
| Refactoring "nebenbei" | als Notiz in `.agent/notes.md`, eigener Schritt im Plan |

## 7. Beispiel: neues Feature

```
/grill Mitglieder-Export als CSV         → Begriffe, Entscheidungen
/refine commits <ticket-text>            → .agent/prompts/export.md
/plan-commits .agent/prompts/export.md   → 5 Schritte, du gibst frei
/clear
/next   → Bericht lesen → git add -A && git commit -m "feat(export): add CSV writer"
/clear
/next   → … (Schritt 2 bis 5)
/vet <base>                              → Befunde, kleine werden behoben, du committest
/pr                                      → .agent/pr-body.md, gh-Befehl selbst ausführen
/jourfix                                 → .agent/jourfix/…md: Do-Teil, Mi-Teil, Ticket-Antwort
/retro                                   → Verbesserungen für Skills und CLAUDE.md
```
