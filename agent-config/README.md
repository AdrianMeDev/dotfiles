# pi (privat, lokal) + Claude Code (Arbeit) + Codex – Konfiguration, Commit-Workflow & Erklär-Skills

| | **pi** | **Claude Code** |
|---|---|---|
| Einsatz | private Projekte | Arbeit |
| Modell | lokal über Ollama (nichts verlässt den Rechner) | Claude (`sonnet`, bei Bedarf `/model opus`) |
| Sicherheit | **fragt nicht vor Befehlen** – Regeln stehen nur als Anweisung in `AGENTS.md` | Berechtigungsregeln: erlauben / nachfragen / verbieten |
| Befehle (gleich in beiden) | `/flow` `/grill` `/refine` `/plan-roadmap` `/plan-commits` `/next` `/next-all` `/pr` `/jourfix` `/fix` `/diagnose` `/inspect` `/vet` `/impact` `/retro` `/explain` `/explain-project` `/wait-what` `/verify-setup` | `/flow` `/grill` `/refine` `/plan-roadmap` `/plan-commits` `/next` `/next-all` `/pr` `/jourfix` `/fix` `/diagnose` `/inspect` `/vet` `/impact` `/retro` `/explain` `/explain-project` `/wait-what` `/verify-setup` |
| In Zed | `<space> a p` | `<space> a c` |

Codex ist ein drittes Ziel (siehe Abschnitt 1): dieselben Skills, aufgerufen als `$name`.

```
agent-config/
├── pi/                     → ~/.pi/agent/
│   ├── settings.json       Standard: Ollama + qwen3-coder:30b, Theme tokyo-night, Projekt-Vertrauen fragen
│   ├── models.json         Ollama-Modelle (Kontext, Tokens)
│   ├── AGENTS.md           globale Anweisungen (privat)
│   ├── themes/             tokyo-night.json (Tokyo Night)
│   └── prompts/            /flow /grill /refine /plan-roadmap /plan-commits /next /next-all /pr /jourfix /fix /diagnose /inspect /vet /impact /retro /explain /explain-project /wait-what /verify-setup /commit
├── claude/                 → ~/.claude/
│   ├── settings.json       Modell, Theme (dark-ansi), Vim, Berechtigungen, Statusline, Hooks
│   ├── statusline.sh       Statusline: Modell, Kontext %, Tokens/150k (Bash ohne jq, nur Claude Code)
│   ├── hooks/lint-file.sh  PostToolUse: lintet jede geänderte Datei mit dem Linter des Projekts (ruff, ESLint, ShellCheck), meldet nur
│   ├── hooks/stop-check.sh Stop/SubagentStop: führt `.agent/check.sh` vor „fertig“ aus, blockiert einmal bei Rot
│   └── CLAUDE.md           globale Anweisungen (Arbeit)
├── codex/                  → ~/.codex/ (oder $CODEX_HOME; nur wenn Codex vorhanden)
│   ├── AGENTS.md           globale Anweisungen (`/x` in Skills heißt `$x`, Skills im pi-Pfad ohne Subagents)
│   └── rules/git.rules     Execpolicy: `git push|merge|rebase`, schreibende `gh pr|issue`- und `glab mr|issue`-Befehle verboten (Lesen bleibt erlaubt), `git commit` fragt nach
├── skills/                 → in alle Tools (Englisch, antworten in deiner Sprache)
│   ├── agent-workspace/    Referenz: `.agent/`-Layout, Git-Regel, Kontextbudget (kein Befehl)
│   ├── flow/               Router: empfiehlt zum Anliegen den passenden Befehl bzw. die Befehlskette (ändert nichts)
│   ├── grill/              Interview in Runden → Glossar und ADRs (MIT-Hinweis in NOTICE.md)
│   ├── refine/             rohen Prompt in Runden schärfen → .agent/prompts/<slug>.md (+ PROMPT-FORMAT.md)
│   ├── plan-roadmap/       großes Feature / ganze App → Meilensteine (.agent/ROADMAP.md)
│   ├── plan-commits/       Aufgabe oder nächsten Meilenstein in Commit-große Schritte planen
│   ├── next/               genau einen Schritt umsetzen, dann für Commit stoppen
│   ├── next-all/           ganzen Plan abarbeiten, committen, /vet mit Fix-Commit; Push + Draft-PR nur Claude Code (Body nach `pr`)
│   ├── pr/                 PR-Body (Ticket, Umsetzung, Tests, Merge Danger) → .agent/pr-body.md + gh-Befehl zum Ausführen durch dich (MIT-Hinweis in NOTICE.md)
│   ├── jourfix/            Jour-Fixe-Zusammenfassung (Projekt + Allgemein) und Ticket-Antwort → .agent/jourfix/ (nur Text zum Kopieren)
│   ├── fix/                kleine Korrektur: Test zuerst, ein Commit-Vorschlag, Stopp
│   ├── diagnose/           schwerer Fehler: rote Feedback-Schleife → Hypothesen → Fix + Regressionstest, Befund in notes.md
│   ├── blast-radius/       Referenz: Kriterien für Blast Radius und Review-Fokus (kein Befehl)
│   ├── codebase-design/    Referenz: tiefe Module, Interface, Seam, erst wiederverwenden (kein Befehl; MIT-Hinweis in NOTICE.md)
│   ├── craft-principles/   Referenz: kleine Funktionen, ETC, DRY, Orthogonalität, Crash early, Tracer Bullets; Lernhinweis im Report (kein Befehl)
│   ├── tdd/                Referenz: rot-grün-refactor, gute/schlechte Tests (kein Befehl; MIT-Hinweis in NOTICE.md)
│   ├── prove-it/           Referenz: Beweis über die echte Oberfläche, Belegarten, Labels observed/reported/inferred/untested (kein Befehl; MIT-Hinweis in NOTICE.md)
│   ├── inspect/            Review auf drei Achsen (Standards, Spec, Security) → .agent/reviews/ (+ STANDARDS.md, REPORT-FORMAT.md)
│   ├── vet/                Review-Runde mit hoher Schwelle: nur critical/important mit Fehlerszenario → .agent/reviews/ (+ CORRECTNESS.md)
│   ├── verify-setup/       Prüfrezept für Proofs: Launch, Doctor, Drive, Evidence, Cleanup, Features → .agent/verify.md, einmal durchgespielt (+ VM.md für Installer in einer VM; MIT-Hinweis in NOTICE.md)
│   ├── impact/             Review-Leitfaden für Diff oder PR: Aufrufer, Tests, Review-Fokus, Lesereihenfolge → .agent/reviews/ (nur lesend)
│   ├── retro/              Retrospektive: priorisierte Verbesserungen mit Zielpfad → .agent/retro/ (+ REPORT-FORMAT.md)
│   ├── writing-for-agents/ Referenz: Regeln für Skills und CLAUDE.md/AGENTS.md (kein Befehl; MIT-Hinweis in NOTICE.md)
│   ├── explain/            Implementiertes verständlich erklären
│   ├── wait-what/          letzte Nachricht einfach neu erklären, mit Kontext und Glossar-Begriffen (nur Nutzer, schreibt nichts; MIT-Hinweis in NOTICE.md)
│   └── explain-project/    ganzes Projekt erklären (Onboarding)
├── WORKFLOW.md             Leitfaden: alle Skills, Hauptweg, Arbeitsregeln für gute Ergebnisse
├── templates/PROJEKT-ANWEISUNGEN.md   Vorlage für CLAUDE.md / AGENTS.md im Projekt
├── templates/check.sh      Beispiel für `.agent/check.sh` (Lint, Typecheck, schnelle Tests; schreibt `/verify-setup`)
├── templates/pre-commit    Git-Hook: `.agent/check.sh` vor jedem Commit, für alle Tools (pro Projekt kopieren)
└── install.ps1             Windows nativ: Standalone-Wrapper (Gesamtsetup: `bootstrap.ps1` / `windows/dot.ps1 install`)
```

## 1. Installieren

```bash
dot install --only agents            # Linux / WSL: Config nach ~/.claude und ~/.pi/agent
dot install --only agents --backup   # abweichende Dateien sichern und ersetzen
dot install                          # alles, inkl. Claude Code und pi (Modul apps)
```
**Codex als drittes Ziel:** `agents` rendert nach `~/.codex` (bzw. `$CODEX_HOME`) nur, wenn dieses Verzeichnis existiert oder `codex` im PATH liegt; sonst entsteht nichts unter `~/.codex`. Geschrieben werden `AGENTS.md`, `rules/git.rules` und `skills/` (ohne Claude-Frontmatter, byte-gleich zu pi). Nie angefasst werden `config.toml`, `auth.json` und `rules/default.rules` (Codex schreibt sie selbst); `skills/.system` bleibt unberührt, verwaltet wird `skills/synced`. Handgepflegte Dateien ersetzt nur `--backup`. Skills rufst du in Codex als `$next`, `$vet` usw. auf; Codex folgt dem pi-Pfad (keine Subagents, Achsen nacheinander). Windows: `.\agent-config\install.ps1 -Only codex`; `dot update` ruft `codex update`, falls `codex` im PATH ist.
**Grenze von `git.rules`:** `prefix_rule` prüft nur Präfixe. `git -C <dir> push` (Option vor dem Unterbefehl) wird nicht erkannt; Aliase und Skripte sind ebenfalls nicht abgedeckt. Wie bei pi bleibt die Regel dort Anweisung in `AGENTS.md`.
Das Modul `agents` rendert die Skills (Claude-Frontmatter aus `claude-frontmatter.txt`) und ist
idempotent; `dot update` aktualisiert Tools und Agenten, `dot doctor` meldet lokale Abweichungen.
Ollama: `dot install --only apps --extras ollama,ollama-models`.
Windows nativ: `.\bootstrap.ps1` bzw. `.\windows\dot.ps1 install` aus dem Repo-Root (nur
Agent-Config ohne Gesamtsetup: `.\agent-config\install.ps1` als Standalone-Wrapper). **Arbeitest du
in WSL** (auch über Zed), installiere in WSL – dort laufen pi, Claude Code und Codex. Backups liegen
unter `~/.local/state/dotfiles/backups/`.

## 2. pi lokal einrichten

1. **Modelle laden:**
   ```bash
   ollama pull qwen3-coder:30b    # Standard, kann Tools benutzen
   ollama pull gpt-oss:20b        # optional: denkt vor dem Antworten nach
   ollama pull qwen2.5-coder:7b   # optional: schnell, für kleine Aufgaben
   ```
2. **Kontextlänge von Ollama erhöhen – wichtig!** pi spricht Ollama über die OpenAI-kompatible
   Schnittstelle an; dort gilt Ollamas Server-Einstellung. Ist sie zu klein, „vergisst“ das Modell
   Dateien und Anweisungen. Setze vor dem Start von Ollama:
   - Linux/WSL: `export OLLAMA_CONTEXT_LENGTH=32768` (z. B. in `~/.config/zsh/local.zsh` oder im systemd-Service)
   - Windows: Umgebungsvariable `OLLAMA_CONTEXT_LENGTH` = `32768` setzen, Ollama neu starten

   Der Wert muss zu `contextWindow` in `pi/models.json` passen.
3. **WSL + Ollama unter Windows:** `bootstrap.ps1` bzw. `windows/dot.ps1 install` konfiguriert
   `%UserProfile%\.wslconfig` automatisch mit `networkingMode=mirrored` unter `[wsl2]`, damit pi in
   WSL `localhost:11434` erreicht (alternativ manuell setzen oder Ollama direkt in WSL installieren).
4. **Test:** `pi` starten, `/model` zeigt die Ollama-Modelle (`Ctrl+S` speichert die Wahl als Standard).

**Weniger VRAM?** In `settings.json` `defaultModel` auf `qwen2.5-coder:7b` stellen.
**Sicherheit:** pi führt Befehle ohne Nachfrage aus und hat keine Sandbox. Für private Projekte
okay, wenn alles in Git ist; für fremde Repos pi in einem Container laufen lassen.

## 3. Claude Code für die Arbeit

- **Modell:** `sonnet` als Standard; für schwierige Aufgaben `/model opus`.
- **Stil:** Standard und knapp (Regel in `CLAUDE.md`). Erklärungen gibt es gezielt mit `/explain`.
  Wer beim Arbeiten mitlernen will: `/output-style explanatory` – kostet aber bei jeder Antwort mehr Tokens.
- **Berechtigungen** (`claude/settings.json`):
  - *läuft ohne Nachfrage:* git lesen, Build, Tests, Lint, Format für npm/Angular, Django/pytest/ruff, .NET
  - *fragt nach:* reset, checkout, Pakete installieren, Migrations anwenden, docker, kubectl; außerdem `git commit|push` und `gh pr create` (kein Eintrag, `defaultMode` fragt) – nur `/next-all` darf sie per `allowed-tools` ohne Nachfrage. Restrisiko: ein „don't ask again“ oder ein Modus mit automatischer Freigabe hebt die Nachfrage auf; ein `ask`-Eintrag würde vermutlich auch `/next-all` ausbremsen (`ask` vor `allowed-tools`, nicht verifiziert)
  - *verboten:* `git merge|rebase` (auch `git -C <dir> …`), Force-Push (`--force*`, `--for*`, `-f`, gebündelt wie `-uf`, `+<ref>`), Remote-Refs löschen oder spiegeln (`--delete`, `-d`, `:<ref>`, `--mirror`, `--prune`) – jeweils auch mit Optionen vor `push` (`git -C <dir>`, `-c`, `--git-dir`); die Muster sind bewusst grob und sperren auch harmlose Pushes wie `--follow-tags` oder `-u origin feat/x` mit nachgestellter Option; `git commit --no-verify|--amend|-n|-a|--all`, `git add -f|--force|-A|--all|.` sowie `git add -- .|./|:<magic>` und Secret-Pfade (`secrets/`, `*.pem`, `*.key`, `.env*`, `appsettings.*.local.json`), `git switch -f|-C|--force|--discard-changes`, `gh pr create --repo|-R` und Body-Quellen außer `--body-file .agent/pr-body.md` (`--body`, `-b`, `-F`, `--body-file=`, doppeltes `--body-file`), `gh pr merge`, `gh issue create`, `glab *`, sudo, `.env`/Secrets/Schlüssel und `~/.ssh`, `~/.aws`, `~/.azure`, `~/.kube` lesen
- **Firmenvorgaben gehen vor:** Verteilt deine Firma eigene Einstellungen (Managed Settings),
  überschreiben die diese Datei. `/status` zeigt, was aktiv ist.
- **Pro Projekt:** `templates/PROJEKT-ANWEISUNGEN.md` als `CLAUDE.md` ins Repo legen (oder `/init`
  ausführen und abgleichen). Persönliche Ausnahmen nur in `.claude/settings.local.json`.
- **Hooks (deterministische Checks):** Regeln im Text vergisst der Agent, ein roter Check blockiert ihn.
  - `hooks/lint-file.sh` (PostToolUse auf Edit/Write) lintet die geänderte Datei: ruff nur mit Ruff-Konfiguration im Projekt, ESLint nur aus `node_modules/.bin`, ShellCheck für `*.sh`. Er meldet Befunde an Claude zurück und ändert nie die Datei (kein Format-Rauschen im Diff). C# deckt `.agent/check.sh` ab.
  - `hooks/stop-check.sh` (Stop und SubagentStop, also auch in `/next` und `/fix`) führt `.agent/check.sh` aus, wenn der Arbeitsbaum von `HEAD` abweicht und sich seit dem letzten grünen Lauf geändert hat (`.agent/.check-ok`). Bei Rot blockiert er einmal und gibt die Ausgabe zurück; der zweite Stopp in Folge geht immer durch (keine Endlosschleife). Ohne `.agent/check.sh` passiert nichts.
  - `.agent/check.sh` schreibt `/verify-setup` aus den Befehlen des Projekts (Vorlage `templates/check.sh`, Ziel unter ~60 s).
  - **pre-commit für alle Tools:** pi und Codex haben keine Claude-Hooks, darum pro Projekt `templates/pre-commit` nach `.git/hooks/pre-commit` kopieren (Befehle im Kopf der Datei). Er führt `.agent/check.sh` vor jedem Commit aus und ersetzt lokal die CI, solange sie nur manuell läuft. `--no-verify` ist in Claude Code ohnehin gesperrt. Hat das Projekt husky, lefthook oder pre-commit: `.agent/check.sh` dort aufrufen.

## 4. Workflow: Roadmap → Plan → Schritt → Commit

### Auf einen Blick

```
Idee unklar?          /grill  →  großes Vorhaben?  /plan-roadmap  →  /plan-commits  →  /next → committen → …  →  /vet  →  /retro
Aufgabe mit Commits?  /plan-commits  →  /next        ganz autonom?  /plan-commits  →  /next-all  →  Draft-PR prüfen (pi: Commits prüfen)
Kleiner Fehler?       /refine fix  →  /fix        Schwerer Fehler?  /diagnose
Jour Fixe / Ticket?   /jourfix
Verstehen?            /explain · /explain-project · /wait-what (letzte Nachricht neu erklären)
```

**Kompakter Leitfaden mit allen Skills und Arbeitsregeln:** `WORKFLOW.md`.

**Unsicher, welcher Befehl passt?** `/flow <anliegen>` empfiehlt Befehl bzw. Kette mit einer Begründung
(z. B. „kleiner Bug im Login“ → `/refine fix` → `/fix`). Er führt nichts aus und schreibt keine Datei.
Die Git-Regel steht unter „`.agent/`-Ablage und Git-Regel“, die Kontextstrategie in Abschnitt 7.

Drei Ebenen, jede mit eigener Datei:

| Ebene | Befehl | Datei | Inhalt |
|---|---|---|---|
| Großes Ganzes | `/plan-roadmap <was>` | `.agent/ROADMAP.md` | Vision, Umfang, Architektur, Entscheidungen, Risiken, **Meilensteine** |
| Nächster Meilenstein | `/plan-commits` | `.agent/plan.md` | 3–8 Schritte, **ein Schritt = ein Commit** |
| Umsetzen | `/next` | Code + dein Commit | genau ein Schritt, dann Stopp |
| Prompt schärfen (optional) | `/refine <roadmap\|commits\|fix> <text>` | `.agent/prompts/<slug>.md` | Ziel, Kontext, Akzeptanzkriterien, Grenzen, Glossarbegriffe |
| Kleine Korrektur | `/fix <prompt-pfad\|text>` | Code + dein Commit | Test zuerst, minimaler Fix, ein Commit, Stopp |
| Schwerer Fehler | `/diagnose <prompt-pfad\|text>` | Code + dein Commit, Befund in `.agent/notes.md` | rote Feedback-Schleife, Hypothesen, Fix + Regressionstest, Stopp |
| Review-Runde | `/vet [base]` | `.agent/reviews/<datum>-vet-<slug>.md` | nur `critical`/`important` mit Fehlerszenario (Korrektheit, Spec, Security); `Fix: small` wird test-first behoben, ein Commit-Vorschlag |
| Prüfen | `/inspect [base] [prompt-pfad]` | `.agent/reviews/<datum>-<slug>.md` | getrennt: Standards, Spec und Security; Befunde mit Id und `Fix: small\|plan`, keine Codeänderung |
| Einordnen | `/impact [ref\|PR-nr]` | `.agent/reviews/<datum>-impact-<slug>.md` | Aufrufer, Tests, Review-Fokus, Lesereihenfolge; nur lesend, auch für fremde PRs |
| Verbessern | `/retro [meilenstein\|sitzung]` | `.agent/retro/<datum>-<slug>.md` | priorisierte Vorschläge mit Zielpfad, ändert nichts selbst |

```
/plan-roadmap Vereins-App: Mitglieder, Termine, Beiträge   → Fragen beantworten → Roadmap M0…M5
   Roadmap anpassen, dann committen ("docs: add roadmap") oder lokal behalten
/clear
/plan-commits        → nimmt automatisch den nächsten offenen Meilenstein (M0) → Schritte
/clear
/next → committen → /next → committen → …
   letzter Schritt: Meilenstein wird in der Roadmap auf [x] gesetzt (im selben Commit)
/vet <base>          → Review-Runde (Korrektheit, Spec, Security), behebt kleine Befunde test-first (Base-Hash steht im Plan)
/inspect <base>      → optional: vollständiges Review gegen Standards, Spec und Security
/fix .agent/reviews/<datei>.md#small  → alle wichtigen `Fix: small`-Befunde (max. 5; `#minor` für Minor, `SE` nur einzeln) als ein Commit, Test zuerst (größere Befunde: /plan-commits)
/clear
/plan-commits        → M1 …
```

- **`/plan-roadmap`** fragt in `/grill`-Runden (Nutzer, MVP, Vorgaben, Stack, Hosting …): nummerierte
  Fragen mit Empfehlung, „ja“ übernimmt sie, „entscheide du“ geht auch. `/grill <Idee>` allein schärft
  eine Idee vorab, löst Begriffe in `.agent/GLOSSARY.md` auf und legt schwer umkehrbare Entscheidungen
  als ADR in `.agent/adr/` ab; `/plan-commits` und `/next` nutzen das Glossar. Meilensteine sind **vertikale Scheiben**: Jeder liefert
  etwas Benutzbares von der Datenbank bis zur Oberfläche, nicht „erst alle Models“. Bei einer neuen App
  ist **M0 das Gerüst**: Projekt anlegen, Lint, Tests, ein Durchstich, CI, Zed-Tasks.
- **Roadmap ändern:** `/plan-roadmap` erneut aufrufen – er aktualisiert statt neu anzufangen, erledigte
  Meilensteine bleiben, Änderungen landen im Changelog.
- **`/plan-commits` mit Argument:** `/plan-commits M3` plant einen bestimmten Meilenstein,
  `/plan-commits <freie aufgabe>` funktioniert weiter ohne Roadmap (Bugfix, Kleinkram).
- **Roadmap-Status per Commit:** Ist die Roadmap im Repo, setzt der erste Schritt den Meilenstein auf
  `[~]` und der letzte auf `[x]` – die Roadmap ändert sich also nie außerhalb eines Commits.
- In Claude Code läuft `/plan-roadmap` mit **Opus** und hohem Denkaufwand, weil Fehler in dieser Phase
  am teuersten sind. Das gilt nur für die Antwort auf den Aufruf; danach geht es mit Sonnet weiter.
- Die Roadmap bleibt bewusst kurz (unter ~150 Zeilen), weil sie bei jedem Meilenstein wieder gelesen
  wird. Details gehören in `.agent/plan.md`.

### Workflow nach Aufgabengröße

`/refine <ziel>` ist bei jeder Größe optional und schärft vorab den Prompt.

| Größe | Kette |
|---|---|
| Kleine Korrektur | `/fix` → committen |
| Kleine bis mittlere Umsetzung | `/plan-commits` → `/next` → committen → … → `/vet` |
| Freigegebenen Plan am Stück | `/plan-commits` → `/next-all` → Claude Code: Draft-PR prüfen und selbst mergen; pi: Commits prüfen, selbst pushen |
| Großes Feature | `/grill` → `/plan-roadmap` → je Meilenstein `/plan-commits` → `/next` … → `/vet` → `/retro` |
| Selbst lernen | `/next coach` (du schreibst den Code, Agent liefert roten Test, Hinweise, Feedback) |

### Wie tief prüfen?

`/next` und `/fix` nennen im Bericht **Review first** (max. 3 Stellen nach Blast Radius) und **Learn**.

| Anlass | Prüftiefe |
|---|---|
| Normaler Schritt | `git diff`, zuerst die Stellen aus Review first |
| Schritt mit `Risk: high` | `git diff` und Review first genügen; `/impact` nicht pro Schritt |
| Plan komplett | `/vet <base>` (nur hohe Befunde, behebt kleine selbst); `/inspect <base>` für das volle Review gegen Standards, Spec und Security; optional `/impact <base>` vor dem PR |
| Befunde aus `/inspect` | `Fix: small` → `/fix <bericht>#small` (ein Bündel, ein Commit); `Fix: plan` → `/plan-commits` |
| Fremder PR | `/impact <PR-nr>` (nur lesend) |
| Code nicht verstanden | `/explain`, oder `/next coach` und selbst schreiben |

### `/refine` und `/fix`

```
/refine fix "Ticket-Text …"        → Runden mit Empfehlung → .agent/prompts/<slug>.md
/fix .agent/prompts/<slug>.md      → fehlschlagender Test → minimaler Fix → prüfen → STOPP (Commit-Vorschlag)

/refine roadmap "…"  → /plan-roadmap .agent/prompts/<slug>.md
/refine commits "…"  → /plan-commits .agent/prompts/<slug>.md
```

- **`/refine`** nutzt die `/grill`-Runden, schlägt ohne Ziel eines vor und schreibt nur die Prompt-Datei
  (Vorlage: `skills/refine/PROMPT-FORMAT.md`), keinen Code. Existiert die Datei, fragt er vor dem Überschreiben.
- **`/plan-roadmap` und `/plan-commits`** lesen eine existierende Datei als Aufgabe; passt `Target:` nicht, gibt es einen Hinweis.
- **`/fix`** stoppt bei dreckigem Arbeitsbaum oder einem `[~]`-Schritt und fasst `.agent/plan.md` nie an.
  Ist die Korrektur größer als ein Commit, empfiehlt er `/plan-commits <prompt-pfad>`.

### `/diagnose`

```
/diagnose "Export bricht ab, wenn der Name ein Komma enthält"   → Schleife → Hypothesen → Fix → STOPP (Commit-Vorschlag)
```

- Phasen: rote Feedback-Schleife (schneller, deterministischer Test oder Befehl) → minimieren → Hypothesen ranken →
  instrumentieren (temporäre Logs markiert, am Ende entfernt) → Fix nach Skill `tdd` → Regressionstest.
- Ursache und verworfene Hypothesen landen in `.agent/notes.md`. Ohne Treffer nach einer festen Zahl Hypothesen bricht er mit Bericht ab.
- Gates wie `/fix` (sauberer Baum, kein `[~]`-Schritt), fasst `.agent/plan.md` nie an. Ist der Fix größer als ein Commit: Befund in `notes.md`, Vorschlag `/plan-commits`.
- `next` und `fix` arbeiten ebenfalls rot-grün-refactor nach dem Referenz-Skill `tdd`. Der Name `diagnose` vermeidet den Konflikt mit dem eingebauten `/debug`.
- **Gerüst- vs. Bestandstests:** `tdd` trennt Gerüsttests (Hilfsmittel beim Entwickeln) von Bestandstests (Verhalten über die öffentliche Schnittstelle, Regression eines behobenen Fehlers, Randfall mit Blast Radius mittel/hoch, Berechtigungs-/Validierungsregel). `next`, `fix` und `diagnose` löschen Gerüsttests vor dem Commit-Vorschlag und nennen sie im Bericht; Regressionstests bleiben. Welche Tests ein Schritt committet, legt das Feld **Tests:** in `plan-commits` (je Schritt) und `plan-roadmap` (je Meilenstein) vorab fest; `next` liest es, falls vorhanden.

### `/inspect`

```
/inspect main                          → Änderungen seit main prüfen
/inspect .agent/prompts/<slug>.md      → Spec = diese Prompt-Datei, Fixpunkt aus dem Plan (sonst main)
```

- Fixpunkt: `git merge-base <base> HEAD`; ohne Argument der `Base:`-Hash aus `.agent/plan.md`, sonst `main`.
  Ungecommittete Änderungen werden einbezogen und als solche gekennzeichnet.
- **Drei Achsen, getrennt:** *Standards* (`CLAUDE.md`/`AGENTS.md`, `.editorconfig`, Linter, Code-Stil, Glossar,
  Smell-Liste in `skills/inspect/STANDARDS.md`) und *Spec* (Prompt-Datei, sonst Plan-Schritte + Meilenstein, sonst
  Roadmap; ohne Quelle steht „no spec found“) und *Security* (Checkliste in `skills/inspect/SECURITY.md`). Claude Code startet pro Achse einen frischen Subagenten (parallel,
  läuft im Hauptgespräch, nicht im Fork); pi prüft die Achsen nacheinander.
- Der Bericht liegt unter `.agent/reviews/<datum>-<slug>.md` (Format: `skills/inspect/REPORT-FORMAT.md`), die
  Abschnitte werden nicht vermischt. `/inspect` ändert keinen Code und führt keine Git-Schreibaktion aus.
- Jeder Befund hat eine Id (`ST<n>` Standards, `SP<n>` Spec, `SE<n>` Security), einen `Anchor:` (Symbol oder Textauszug,
  zeilenunabhängig), `Status:` und `Fix: small` (ein Commit, keine Entwurfsentscheidung) oder `Fix: plan`.
  `/fix <bericht>#<id>` setzt einen Befund um, `#ST1,ST3,SE2`, `#small` oder `#minor` bündeln bis 5 Befunde in einen Commit
  (ein roter Test je Befund, Ids im Commit-Body). `critical` Security läuft immer allein nach Rückfrage; `plan`-Befunde
  gehen an `/plan-commits`.
- **Veraltet** ist ein Befund nur, wenn sein Anchor fehlt oder das Problem nicht mehr reproduzierbar ist, nicht nach
  einer Commit-Anzahl; frühere Fixes aus demselben Bericht blockieren also nicht. `Status:` läuft `open` → `fixed (uncommitted)` → `fixed <hash>`.
- **Vor dem Push** schlägt `/fix` bei genau einem Ursprungs-Commit `git commit --fixup=<hash>` vor (dazu `git rebase -i --autosquash <base>`,
  das führst du aus); sonst ein normaler `fix(...)`-Commit.
- **Erneutes `/inspect`** mit gleichem Fixpunkt verlinkt den alten Bericht (`Previous:`) und listet erledigte Befunde als „resolved since“.
- `/next` schlägt `/vet` nach dem letzten Schritt vor; `/inspect` bleibt das Review auf Abruf. Der Name `inspect` vermeidet den Konflikt mit dem
  eingebauten `/review` von Claude Code.

### `/vet`

```
/vet main       → eine Review-Runde seit main
/vet            → Fixpunkt aus dem `Base:`-Hash des Plans, sonst main
```

- **Schwelle:** nur `critical` und `important`; `minor` wird weder gesucht noch gemeldet. Jeder Befund braucht ein **Failure scenario** (konkrete Eingabe oder Abfolge und was der Nutzer sieht), sonst ist es kein Befund.
- **Drei Achsen, getrennt:** Korrektheit (`skills/vet/CORRECTNESS.md`, Ids `CO<n>`), Spec (`SP<n>`) und Security (`skills/inspect/SECURITY.md`, `SE<n>`). Claude Code startet je Achse einen frischen Subagenten, pi prüft nacheinander. Bericht unter `.agent/reviews/<datum>-vet-<slug>.md` im Format von `inspect`.
- **Beheben im selben Lauf:** `Fix: small` test-first (roter Regressionstest bleibt als Bestandstest), Status `fixed (uncommitted)`, am Ende ein Commit-Vorschlag mit allen Ids. Mehr als 5 Befunde: nichts ändern, auflisten (`/plan-commits`). `Fix: plan` wird nur gelistet. Security-`critical` fragt vorher einzeln nach.
- **Unterschied zu `/inspect`:** `/inspect` prüft zusätzlich Standards, meldet auch `minor` und ändert nie Code; `/vet` ist die kurze Runde vor dem PR. Beide führen keine Git-Schreibaktion aus.

### `/retro`

```
/retro            → aktueller Plan/Meilenstein auswerten → Bericht in .agent/retro/
```

- Quellen in dieser Reihenfolge: `.agent/notes.md`, Plan-Log, `.agent/reviews/`, danach nur gefilterte Session-Logs
  (Fehler, abgelehnte Tool-Calls, große Ausgaben – nie ganz gelesen).
- Sieben Kategorien: Navigation, automatische Checks, Standards, CLAUDE.md-Größe, Tool-Ökonomie, No-Ops, Informationszugang.
  Der Bericht ist nach Schwere sortiert, jeder Vorschlag nennt Zielpfad (`agent-config/...` oder Projektdatei) und Beleg.
- Ändert nichts außer dem Bericht und führt keine Git-Schreibaktion aus. Textvorschläge folgen dem Referenz-Skill `writing-for-agents`.
- Claude Code: läuft im frischen Subagenten (`context: fork`, Sonnet, Effort `medium`), nur von dir aufrufbar.

### Details zu `/plan-commits` und `/next`

```
/plan-commits Warenkorb mit Mengenänderung    → Plan, nichts wird umgesetzt
   (Plan anpassen: einfach sagen, was anders sein soll)
/next                                          → Schritt 1 umsetzen + prüfen → STOPP
   git diff  /  Zed <space> g g  → prüfen, dann selbst committen
/next                                          → prüft: committet? → Schritt 2 → STOPP
...
/next                                          → nach dem letzten Commit: Übersicht + PR-Text
```

- **Design, Ticket, Decisions, PR:** `/plan-commits` schreibt einen Abschnitt `## Design` (berührte Module, neue Interfaces, wiederverwendeter Code; Regeln in `skills/codebase-design`) und im Kopf optional `Ticket: <KEY>` (aus dem Prompt oder dem Branch-Namen; `/next` hängt dann `-m "Refs: <KEY>"` an den Commit-Befehl). Der `/next`-Bericht nennt unter **Decisions:** jede Wahl, die der Plan nicht vorgab (gewählt / Alternative / Grund), und Abweichungen vom Design. `/pr` schreibt aus dem fertigen Plan `.agent/pr-body.md` (Ticket, Umsetzung, Tests, Merge Danger) und zeigt den `gh`-Befehl zum Ausführen. Ältere Pläne ohne diese Felder bleiben gültig. Eine Nachricht nicht verstanden: `/wait-what`.
- **Proof:** Jeder Planschritt hat neben **Verify:** (Tests) ein Feld **Proof:** – Befehl oder Klickpfad auf der echten Oberfläche und die erwartete Beobachtung (Referenz-Skill `prove-it`). `/next` führt ihn aus, `/next-all` führt ihn selbst erneut aus statt dem Subagenten zu glauben, `/vet` meldet ein **Done when** ohne `observed`-Beleg als `important`. Fehlt ein Weg, die App zu bedienen, schreibt `/verify-setup` ein lokales Rezept nach `.agent/verify.md`. Mehrere Repos (z. B. zwei Frontends, ein Backend) stehen im Abschnitt **Stack** mit Pfad, Startbefehl und Port. Stack und Login erarbeitet `/verify-setup` pro Projekt mit dir: Es liest, was das Repo verrät, und fragt den Rest (Auth-Mechanismus, Testnutzer, Variablennamen) in einer Runde mit Empfehlung. Im Rezept stehen nur Variablennamen wie `E2E_USER`/`E2E_PASSWORD`; die Werte exportierst du selbst in der Shell, bevor du den Agent startest (nicht im Repo). Ein Redirect-Login (z. B. Keycloak) läuft per Playwright, der Login-Zustand bleibt unter `.agent/verify/`, auf dem Testsystem ändert der Agent nichts. Installer, Dienste oder systemweite Änderungen (z. B. ein WiX-MSI) prüft der Agent in einer Wegwerf-VM (`skills/verify-setup/VM.md`, Beispiel Hyper-V): Checkpoint zurücksetzen, VM starten, MSI per PowerShell Direct kopieren, `msiexec /qn /l*v` ausführen, Exit-Code, Log und installierten Zustand als Beleg sichern, zurück auf den Checkpoint. VM-Name, Checkpoint und die Variablennamen der Gast-Zugangsdaten legst du pro Projekt mit dem Agent fest; der Agent muss auf dem Windows-Host mit Hyper-V-Rechten laufen.
- **Modellempfehlung:** Jeder Planschritt hat ein Feld **Size:** (`S|M|L`). Am Ende des Berichts nennen `/next`, `/fix` und
  `/next-all` eine Zeile **Model for next:** für den nächsten Schritt bzw. Fix: Haiku (`S` und Risk `low`), Sonnet (Standard),
  Opus (`L`, Risk `high` oder Designentscheidung). Ein Skill kann das Modell der laufenden Session nicht wechseln, also wechselst
  du selbst: `/clear`, `/model <name>`, dann den genannten Befehl. `/next` und `/fix` laufen mit `model: inherit`, damit der
  Subagent dein gewähltes Modell nutzt. Ältere Pläne ohne Size bleiben gültig; dann schätzt der Agent aus **Changes** und **Risk**.
- **Ein Schritt = ein Commit.** Jeder Schritt ist klein, hat einen Zweck, lässt das Projekt
  baubar mit grünen Tests und bringt seine eigene Commit-Message (Conventional Commits) mit.
- **Der Plan liegt in `.agent/plan.md`** im Projekt – lesbar und von Hand änderbar.
  `.agent/` steht in `info/exclude` (`git rev-parse --git-path info/exclude`), landet also nie im Repo. Dadurch überlebt
  er auch eine neue Session oder einen Wechsel zwischen pi und Claude Code.
  Status: `[ ]` offen · `[c]` Coach-Modus, du implementierst · `[~]` umgesetzt, wartet auf Commit · `[x]` committet · `[-]` übersprungen.
- **Commit-Sperre:** Liegt ein Schritt fertig, aber noch nicht committet vor, startet `/next`
  nichts Neues, sondern zeigt dir die Commit-Befehle. Der Agent committet nie selbst.
- **Varianten:** `/next 4` springt zu Schritt 4 · `/next skip` überspringt den aktuellen ·
  „weiter ohne Commit“ hebt die Sperre einmalig auf. Passt der Plan unterwegs nicht mehr, stoppt
  der Agent und schlägt eine Plan-Änderung vor.
- Claude Code fragt beim ersten Mal pro Repo, ob es in `.git/info/exclude` schreiben darf – das ist gewollt.

### `/next-all`: ganzen Plan abarbeiten (Draft-PR nur in Claude Code)

```
/plan-commits <aufgabe>   → Plan prüfen und freigeben
/next-all                 → Branch, je Schritt: Subagent setzt um → Verify → Commit → … → /vet → Fix-Commit → Push → Draft-PR
                            du: PR reviewen, auf „ready“ setzen und mergen (pi: Commits prüfen, selbst pushen)
```

- **Ablauf:** startet nur bei sauberem Baum, legt auf `main`/`master`/`develop` einen Branch an
  (`git switch -c`, Plan-`Branch:` oder `feat/<slug>`) und schreibt `Branch:`/`Base:` in den Plan. Jeden offenen
  Schritt setzt ein frischer Subagent nach den `next`-Regeln um (Test zuerst); der Skill in der Hauptsession
  prüft den Diff, führt **Verify** aus, committet (Conventional Commits) und markiert `[x] – <hash>`.
  Gerüsttests löscht jeder Schritt vor dem Commit (`next` §5.1). Am Ende `/vet <Base>`; seine `Fix: small`-Korrekturen
  werden ein eigener `fix(...)`-Commit. Nur in Claude Code folgen `git push -u origin HEAD` und `gh pr create --draft` (Body nach dem Skill `pr`).
- **Kein Push, wenn `/vet` anhält:** mehr als 5 Befunde, ein Befund bleibt `open` (`Fix: plan`, unbestätigtes Security, Fix gescheitert)
  oder ein Check scheitert nach den Fixes. Dann nur Commits (soweit behoben), der Skill zeigt Push- und PR-Befehle.
  Security-Befunde fragen auch hier nach Bestätigung.
- **Abbruch ohne Push** (Schritt bleibt uncommittet, `[!]` im Plan, Grund im Log): Entscheidung nötig (Produktverhalten,
  neue Abhängigkeit, destruktiv, Architektur, Schritt viel größer als geplant), Verify scheitert auch nach einer
  Korrekturrunde, Diff berührt fremde Dateien oder Secrets, Kontextbudget fast erreicht (dann nach dem letzten Commit:
  `/clear`, erneut `/next-all`). Fehlendes `gh auth` → kein Push, der Skill zeigt die Befehle.
- **Rechte:** commit (nur `git commit -F .agent/commit-msg.txt`), push (nur `git push -u origin HEAD`) und `gh pr create --draft` (nur mit `--body-file .agent/pr-body.md`) gibt nur der Skill per `allowed-tools` frei;
  außerhalb fragt Claude Code. Force-Push, merge, rebase, `gh pr merge`, Tickets und `glab` bleiben gesperrt.
  Den PR auf „ready“ setzen und mergen machst du.
- **Alte Fassung abschalten:** Ist das Plugin `next-all:next-all` installiert, deaktiviere es selbst (`/plugin`),
  sonst gibt es zwei Skills gleichen Namens. Eine lokale `~/.claude/skills/next-all` ersetzt
  `dot install --only agents --backup` (alte Fassung wird vorher gesichert).
- **pi-Variante:** pi hat weder Subagents noch `deny`-Regeln. `/next-all` setzt die Schritte nacheinander in derselben
  Session um (Prompt `prompts/next-all.md`), committet auf dem Feature-Branch und pusht nie, legt keinen PR an. Die Grenze ist nur
  Text: `pi/AGENTS.md` erlaubt während `/next-all` ausschließlich `git switch -c` und `git commit -F .agent/commit-msg.txt`.
  Das kleine Kontextfenster deckt die Budget-Regel ab (nach dem letzten Commit stoppen, `/new`, erneut starten).
  Eine lokale `~/.pi/agent/skills/next-all` ersetzt `dot install --only agents --backup` wie jede geänderte Datei.

### `.agent/`-Ablage und Git-Regel

Alles, was Agents erzeugen, liegt lokal unter `.agent/` im Projekt (nie im Repo):

```
.agent/
├── plan.md         Commit-Plan (/plan-commits, /next)
├── ROADMAP.md      Meilensteine (/plan-roadmap; alternativ getrackt in docs/ROADMAP.md)
├── notes.md        Befunde, offene Punkte (/next, /fix, /diagnose)
├── GLOSSARY.md     Begriffe (/grill)        adr/       Entscheidungen (/grill)
├── prompts/        geschärfte Prompts (/refine)
├── reviews/        Review-Berichte (/inspect)
├── evidence/       Belege für Proofs: Screenshots, Logs, Messungen (prove-it)
├── verify.md       Prüfrezept: App starten, prüfen, bedienen, aufräumen (/verify-setup)
├── verify/         Hilfsskripte (z. B. Playwright) und Login-Zustand für das Rezept
└── retro/          Retro-Berichte (/retro)
```

`plan.md`, `ROADMAP.md`, `notes.md` (Befunde aus `/next`, `/fix` und `/diagnose`), `GLOSSARY.md` und `adr/` (aus `/grill`),
`prompts/` (aus `/refine`), `reviews/` (aus `/inspect`), `retro/` (aus `/retro`), `evidence/` (Belege nach `prove-it`) und `verify.md` (aus `/verify-setup`). Die Konventionen stehen einmal im Skill `agent-workspace`.

- **Git gehört dir:** Agents committen, pushen, mergen oder legen PRs/Tickets nie selbst an – sie
  zeigen nur die Befehle. Einzige Ausnahme ist `/next-all` (startet nur der User): Es
  committet auf dem Feature-Branch; nur in Claude Code pusht es (`git push -u origin HEAD`) und legt einen Draft-PR an. Claude Code sperrt merge, rebase,
  Force-Push, `gh pr merge`, Tickets und `glab` per `deny` und fragt bei commit/push/`gh pr create` nach (über `defaultMode`, kein `ask`-Eintrag; `claude/settings.json`);
  pi hat keine Sperre, dort gilt die Regel (und die enge Ausnahme für `/next-all`, ohne Push/PR) nur als Anweisung in `AGENTS.md`. Umgehungen über Aliase
  oder Skripte, die git aufrufen, sind nicht abgedeckt.
- **Alte Pfade:** `.agent-plan.md` und `docs/ROADMAP.md` werden weiter gelesen; geschrieben wird nur
  unter `.agent/`. Migration eines laufenden Plans: `mv .agent-plan.md .agent/plan.md`.
- **Fremde Skills:** `dot doctor` meldet Skills, die nicht aus dem Repo stammen (`synced/` ausgenommen), nur als
  Hinweis. `next-all` wird nach `~/.claude` und `~/.pi/agent` gerendert (siehe `/next-all` oben) und gilt dort nicht als fremd.

## 5. Verstehen: `/explain` und `/explain-project`

| Ziel | Befehl (pi und Claude Code gleich) |
|---|---|
| Was gerade umgesetzt wurde (z. B. der letzte Schritt) | `/explain` |
| Bestimmte Datei / Funktion / Commit / Plan-Schritt | `/explain src/app/cart/cart.service.ts` · `/explain HEAD~1` · `/explain step 2` |
| Einfacher / kürzer / tiefer | `/explain simpler` · `/explain short` · `/explain deeper` (deutsch geht auch) |
| Ganzes Projekt (neu im Repo) | `/explain-project` |
| Nur ein Bereich | `/explain-project backend` |

Beide springen auch von selbst an, wenn du „erklär mir das“ oder „ich bin neu in dem Projekt“ schreibst.
Sie ändern keinen Code und speichern nur auf Wunsch eine Markdown-Datei unter `docs/`.

**`/explain` liefert:** Kernaussage in einem Satz → Analogie → Ablauf mit `datei:zeile` (und
Diagramm) → wichtige Code-Stellen in Klartext → nötige Konzepte (z. B. Signals, QuerySets,
async/await) → warum so und welche Alternative → Stolperfallen → selbst ausprobieren
(Befehl/Breakpoint) → 3 Verständnisfragen mit Antworten am Ende.

**`/explain-project` liefert:** Zweck → Tech-Stack-Tabelle → Ordner-Landkarte → Architektur-Diagramm
→ ein Anwendungsfall Ende-zu-Ende → Muster und Konventionen → Starten/Testen/Debuggen mit den echten
Befehlen → Glossar → Lesereihenfolge → 3 Einstiegsaufgaben (gutes Futter für `/plan-commits`) →
offene Fragen fürs Team.

**Tipp:** Nach jedem `/next` und vor dem Commit `/explain` – so verstehst du jeden Commit, bevor er
in die Historie geht.

## 6. Weitere Befehle (nur pi)

`/commit` Commit-Message vorschlagen (committet nicht selbst).
In Claude Code gibt es dafür „schreib mir eine Commit-Message“. Das Code-Review übernimmt `/inspect` (beide Tools).

In pi sind die Workflow-Befehle kleine Prompt-Vorlagen, die den gleichnamigen Skill laden;
`/skill:next` usw. funktioniert dort ebenfalls.

## 7. Tokens sparen (mehr aus dem Abo holen)

Der Verbrauch entsteht vor allem durch den **Kontext**: Claude Code schickt bei jeder Anfrage den
ganzen bisherigen Verlauf mit, inklusive gelesener Dateien und Testausgaben. Die Antworttexte sind
nur ein kleiner Teil. Deshalb setzt diese Konfiguration am Kontext an:

| Maßnahme | Wirkung |
|---|---|
| `/next` läuft in einem **frischen Subagenten** (`context: fork`, Modell der Session per `model: inherit`, Effort `medium`) | Wie ein automatisches `/clear` pro Schritt: Dateien, Testausgaben und Fehlversuche bleiben im Subagenten, deine Session behält nur den kurzen Bericht |
| `/fix` läuft wie `/next` im **frischen Subagenten** (`context: fork`, Modell der Session, Effort `medium`) | Reproduktion und Testläufe belasten deine Session nicht |
| `/diagnose` läuft im **frischen Subagenten** (`context: fork`, Sonnet, Effort `high`) | Logs und Fehlversuche der Fehlersuche belasten deine Session nicht |
| `/retro` läuft im **frischen Subagenten** (`context: fork`, Sonnet, Effort `medium`) | Große Session-Logs werden nur gefiltert im Subagenten gelesen |
| `/explain-project` läuft im **read-only Explore-Subagenten** | Die ganze Projekt-Erkundung belastet deine Session nicht |
| **Statusline** (`claude/statusline.sh`): Modell · Kontext % · Tokens/150k, gelb ab 60 % des Budgets, rot ab 150k | Das Budget von ~150k ist sichtbar; `plan-commits` schneidet Schritte danach, `next` rät nahe/über dem Budget zu `/clear`. In pi zeigt der Footer den Kontext (noch nicht verifiziert, siehe `.agent/notes.md`) |
| Plan in `.agent/plan.md` | Nach der Freigabe des Plans ist `/clear` jederzeit gefahrlos |
| Kein `Explanatory`-Stil, Knapp-Regel in `CLAUDE.md` | Weniger Text pro Antwort, ohne die Lesbarkeit zu verlieren |
| `Compact instructions` in `CLAUDE.md` | Wenn komprimiert wird, bleibt das Richtige erhalten |
| Standardmodell `sonnet` | Opus nur gezielt mit `/model opus` |
| **Modellempfehlung** am Ende von `/next`, `/fix` und `/next-all` (Regel in `skills/agent-workspace`) | Haiku für kleine, klare Schritte, Sonnet als Standard, Opus für große oder riskante – du wechselst selbst mit `/clear` und `/model` |

**Empfohlener Ablauf in Claude Code:**
```
/plan-commits <aufgabe>  → Plan anpassen, freigeben
/clear                   → Planungs-Erkundung verwerfen (Plan liegt in der Datei)
/next → committen → /next → committen → …   (jeder Schritt startet frisch)
/clear                   → vor der nächsten, unabhängigen Aufgabe
```

**Gewohnheiten, die am meisten bringen:**
- **`/clear` statt `/compact`**, wenn du nichts aus dem Verlauf brauchst: `/compact` muss den ganzen
  Verlauf lesen und ist selbst eine große Anfrage, `/clear` kostet nichts.
- **Nach längeren Pausen** lieber neu starten: Der Zwischenspeicher (Prompt-Cache) läuft ab, und die
  erste Nachricht danach verarbeitet den kompletten Kontext neu.
- **Konkret fragen** („Validierung in `login()` in `auth.ts`“) statt „verbessere das“ – das spart Suchen.
- **`/usage`** zeigt, was dein Kontingent frisst, mit Empfehlungen. Mit `f` setzt Claude einen Teil
  davon direkt um. `/context` zeigt, was den Kontext gerade füllt.
- Nach `/explain` ein `/clear`, wenn du danach etwas anderes machst.

**Und Caveman?** Das ist eine Skill, die Claude im Telegrammstil antworten lässt. Sie kürzt nur die
Antworttexte, nicht den Kontext. Unabhängige Messungen fanden 12–23 % weniger Ausgabe-Tokens, bei
einem Anteil der Ausgabe am Gesamtverbrauch von etwa 1–3 %. Die Skill selbst kostet zusätzlichen
Kontext pro Anfrage und beißt sich mit `/explain`. Die Knapp-Regel in `CLAUDE.md` holt den Großteil
davon ohne diese Nachteile.

**pi:** Lokal kostet ein Token nichts, aber ein kleiner Kontext macht das Modell schneller und
genauer. Starte zwischen den Schritten mit `/new` neu – `/next` liest alles Nötige aus `.agent/plan.md`.

## 8. Herkunft & Lizenz

Die Skills `grill`, `tdd`, `diagnose`, `retro`, `codebase-design`, `pr`, `wait-what` und `writing-for-agents` sind angepasste Übernahmen aus
[mattpocock/skills](https://github.com/mattpocock/skills) (Commit 6f7f783, MIT-Lizenz, Copyright (c) 2026 Matt Pocock);
der jeweilige Lizenztext steht in `skills/<name>/NOTICE.md`. `inspect`, `refine`, `fix` und `flow` sind eigene
Umsetzungen nach Ideen aus mattpocock/skills, ohne übernommenen Text, daher ohne `NOTICE.md`.
`prove-it` ist in eigenen Worten geschrieben, nach Ideen aus Lauren Tans pstack
([backnotprop/pstack](https://github.com/backnotprop/pstack), Spiegel von cursor/plugins/pstack, MIT-Lizenz, Copyright (c) 2026 Lauren Tan)
und [unicodef1wn/lauren-poteto-rules](https://github.com/unicodef1wn/lauren-poteto-rules) (MIT-Lizenz, Copyright (c) 2026 unicodef1wn); Hinweis in `skills/prove-it/NOTICE.md`.
`verify-setup` folgt in eigenen Worten der Idee von pstacks `create-verification-skill` und `maintain-verification-skill` (gleiche Lizenz); Hinweis in `skills/verify-setup/NOTICE.md`.
Die Summary-Visuals von `pr` stammen aus dem Skill `show-me` von Dex Horthy (humanlayer), wie in mattpocock/skills genannt.
