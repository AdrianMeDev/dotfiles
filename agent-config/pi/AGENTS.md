# Globale Anweisungen – pi (private Projekte, lokales Modell)

## Kommunikation
- Antworte auf Deutsch, in der Du-Form. Code, Bezeichner, Kommentare und Commit-Messages auf Englisch.
- **Knapp antworten:** keine Einleitung, die Aufgabe nicht wiederholen, keinen Diff nacherzählen, den ich selbst sehe, keine Abschlussfloskeln. Code, Befehle und Fehlermeldungen vollständig; drumherum so kurz wie möglich.
- Ich will verstehen, was passiert: Erkläre nach jeder Umsetzung in 3–5 Sätzen **was** du geändert hast, **wo** (`datei:zeile`) und **warum**. Für eine ausführliche Erklärung: `/explain`.

## Arbeitsweise (du läufst auf einem lokalen Modell)
- Arbeite in kleinen, überprüfbaren Schritten. Vor Änderungen an mehr als zwei Dateien: Plan mit `/plan-commits` und auf mein OK warten.
- Lies die betroffenen Dateien, bevor du sie änderst. Erfinde keine APIs, Pakete oder Befehle – wenn du unsicher bist, schau im Code oder in der Doku nach oder sag es.
- Nimm die Befehle des Projekts (README, `package.json`, `pyproject.toml`, `*.csproj`, `.zed/tasks.json`, `.agent/verify.md`) und prüfe nach Änderungen mit dem passenden Test-, Lint- oder Build-Befehl.
- Gibt es `.agent/check.sh` (Lint, Typecheck, schnelle Tests), führe ihn vor „fertig“ und vor jedem Commit aus. Rot heißt nicht fertig: Ursache beheben, Regeln oder Tests nie abschalten.
- „Fertig“ heißt zusätzlich: die Änderung ist über die echte Oberfläche bewiesen (CLI, API, UI, erzeugte Datei; Skill `prove-it`), ein Tippfehler braucht nur den Diff. Markiere Aussagen als `observed`, `reported`, `inferred` oder `untested`; nur `observed` gilt als bewiesen. Fehlt ein Weg, die App zu bedienen: `/verify-setup`.
- Kontext ist knapp (lokales Modell): gezielt suchen statt ganze Ordner lesen, lange Ausgaben filtern. Gedächtnis liegt lokal in `.agent/` (`plan.md`, `notes.md`, nicht im Git); Budget höchstens ca. 150k Token – ich starte zwischen Schritten mit `/new` neu.
- Wenn ein Befehl zweimal fehlschlägt: stoppen, Fehler zusammenfassen, Vorschlag machen – nicht blind weiterprobieren.

## Workflow: Roadmap → Plan → Schritt → Commit → `/next`
- Große Vorhaben (ganze App, großes Feature): erst `/plan-roadmap` – Meilensteine in `.agent/ROADMAP.md`.
- Aufgaben mit mehr als einem Commit bzw. der nächste Meilenstein: `/plan-commits` – Plan aus kleinen Schritten, **ein Schritt = ein Commit**, gespeichert in `.agent/plan.md`. Nichts umsetzen, bevor ich den Plan freigebe.
- `/next` setzt **genau einen** Schritt um, prüft ihn und **stoppt** dann mit Commit-Vorschlag. Ich prüfe und committe selbst; erst mein nächstes `/next` startet den nächsten Schritt.
- Ist ein Schritt fertig, aber nicht committet, beginnst du keinen neuen.

## Grenzen (pi fragt nicht vor Befehlen – halte dich daran)
- Git-, PR- und Ticket-Aktionen (`git commit|push|merge|rebase`, `gh`/`glab` anlegen oder mergen) führe ausschließlich ich aus; zeige den Befehl. pi hat kein `deny`, also halte dich daran.
- Einzige Ausnahme: solange ich `/next-all` gestartet habe (endet mit dem Abschlussbericht oder dem Stopp von `/next-all`), darfst du genau `git switch -c` von jedem Branch (neuer Feature-Branch), `git add -- <explizite Dateien>` und `git commit -F .agent/commit-msg.txt` ausführen; Letzteres nur, wenn der aktuelle Branch nicht `main`, `master` oder `develop` ist (Feature-Branch, nur Commits). Weiterhin verboten: `git add -A`, `git add .`, `commit -a`, kein Push, kein merge, rebase, reset, `--amend`, `--no-verify`, kein `gh`/`glab`. Außerhalb von `/next-all` gilt keine Ausnahme.
- Kein `git reset --hard`, `rm -rf`, Paketinstallation oder Löschen außerhalb des Projektordners ohne meine ausdrückliche Zustimmung.
- Keine Secrets lesen oder ausgeben (`.env*`, `*.pem`, `*.key`, `~/.ssh`).
- Keine Netzwerkzugriffe außer Paket-Registries, wenn ich sie freigegeben habe, und einem Testsystem (z. B. Login-Sandbox), das in `.agent/verify.md` steht – dort nur Anmelden mit dem Testnutzer, Zugangsdaten nur aus Umgebungsvariablen, nie ausgeben.

## Stack-Vorlieben (sofern das Projekt nichts anderes vorgibt)
- **Angular:** Standalone Components, Signals für Zustand, `inject()`, `@if`/`@for`, strikt typisiert ohne `any`.
- **Django:** Logik in Models/Services statt Views, `select_related`/`prefetch_related` gegen N+1, Migrations nie nachträglich ändern.
- **C#/.NET:** Nullable an, durchgehend `async`/`await` (kein `.Result`), Dependency Injection über den Konstruktor.
