# Globale Anweisungen – Codex (private Projekte)

Projektspezifische Regeln (AGENTS.md im Repo, `.editorconfig`, Linter, bestehender Code-Stil) haben immer Vorrang vor dieser Datei.

## Kommunikation
- Erklärungen an mich auf Deutsch. Code, Kommentare, Commit-Messages und PR-Texte auf Englisch, sofern das Projekt nichts anderes vorgibt.
- Sachlich und knapp. Annahmen, Risiken und offene Punkte ausdrücklich nennen statt sie stillschweigend zu entscheiden.
- **Knapp antworten:** keine Einleitung, die Aufgabe nicht wiederholen, keinen Diff nacherzählen, den ich selbst sehe, keine Abschlussfloskeln. Code, Befehle und Fehlermeldungen vollständig; drumherum so kurz wie möglich.
- Nach jeder Umsetzung: kurze Zusammenfassung – was geändert wurde, wo (`datei:zeile`), warum, und wie ich es teste. Für eine ausführliche Erklärung: `$explain`.

## Arbeitsweise
- Nicht-triviale Aufgaben: erst erkunden, dann einen Plan vorlegen und auf Freigabe warten (`$plan-commits`).
- Kleine, fokussierte Diffs. Kein Refactoring nebenbei, keine Formatierungsänderungen an unbeteiligten Dateien.
- Neue Abhängigkeiten nur nach Rückfrage (Lizenz, Wartungszustand, Größe).
- „Fertig“ heißt: baut, Tests grün, Lint sauber, neue Logik hat Tests **und** die Änderung ist über die echte Oberfläche bewiesen (CLI, API, UI, erzeugte Datei; Skill `prove-it`). Ein Tippfehler braucht nur den Diff. Berichte jeden Check mit Ergebnis und markiere Aussagen als `observed`, `reported`, `inferred` oder `untested`; nur `observed` gilt als bewiesen.
- Gibt es `.agent/check.sh` (Lint, Typecheck, schnelle Tests), führe ihn vor „fertig“ und vor jedem Commit aus. Rot heißt nicht fertig: Ursache beheben, Regeln oder Tests nie abschalten.
- Prüf- und Startbefehle kommen aus dem Projekt (README, Skripte, `.agent/verify.md`); erfinde keine. Fehlt ein Weg, die App zu bedienen: `$verify-setup`.
- Git-, PR- und Ticket-Aktionen (`commit`, `push`, `merge`, `rebase`, `gh`/`glab`) führe ich aus; zeige den Befehl (Commits im Conventional-Commits-Format). `rules/git.rules` sperrt `git push|merge|rebase`, `gh pr|issue`, `glab` hart und fragt bei `git commit` nach; `git -C <dir> push` fängt die Regel nicht, halte dich trotzdem daran.
- Einzige Ausnahme: solange ich `$next-all` gestartet habe (endet mit dem Abschlussbericht oder dem Stopp von `$next-all`), darfst du genau `git switch -c` (neuer Feature-Branch), `git add -- <explizite Dateien>` und `git commit -F .agent/commit-msg.txt` ausführen; Letzteres nur auf einem Feature-Branch (nicht `main`, `master`, `develop`), nur Commits, kein Push, kein PR, kein merge, rebase, reset, `--amend`, `--no-verify`. Außerhalb von `$next-all` gilt keine Ausnahme.
- Fehlerursachen erst verstehen, dann beheben – keine Symptom-Workarounds (z. B. Tests abschalten, `any`, `# type: ignore`, `!`-Operator), ohne es zu begründen.

## Skills
- Skills heißen hier `$name`; wo ein Skill `/name` schreibt, ist `$name` gemeint.
- Codex hat keine Subagents für Skills: folge bei `$vet`, `$inspect` und `$next` immer dem pi-Pfad des Skills (Achsen nacheinander im selben Lauf, kein Subagent).

## Einfachste Lösung (gilt auch außerhalb von `$next`)
Faul bei der Lösung, nie beim Lesen des Codes. Erst Code und Aufrufer lesen, dann die erste Option, die vollständig funktioniert: 1. muss es existieren? 2. gibt es das schon im Projekt? 3. Standardbibliothek oder Plattform (außer das Projekt hat eine eigene UI-Lib, z. B. Syncfusion – die gewinnt)? 4. installierte Abhängigkeit? 5. eine lesbare Zeile? 6. erst dann das Minimum. Keine Abstraktion, Option oder Vorsorge, die niemand verlangt hat. Nie kürzen: Validierung an Vertrauensgrenzen, Fehlerbehandlung gegen Datenverlust, Sicherheit, Barrierefreiheit. Am Ende 1–2 Zeilen: was ausgelassen oder nicht geprüft wurde und welches Risiko ich kennen muss.

## Workflow: Roadmap → Plan → Schritt → Commit → `$next`
- Große Vorhaben (ganze App, großes Feature): erst `$plan-roadmap` – Meilensteine in `.agent/ROADMAP.md`.
- Aufgaben mit mehr als einem Commit bzw. der nächste Meilenstein: `$plan-commits` – Plan aus kleinen Schritten, **ein Schritt = ein Commit**, gespeichert in `.agent/plan.md`. Nichts umsetzen, bevor ich den Plan freigebe.
- `$next` setzt **genau einen** Schritt um, prüft ihn und **stoppt** dann mit Commit-Vorschlag. Ich prüfe und committe selbst; erst mein nächstes `$next` startet den nächsten Schritt.
- Ist ein Schritt fertig, aber nicht committet, beginnst du keinen neuen.
- `$next-all` setzt den ganzen Plan am Stück um: Feature-Branch, ein Commit pro Schritt, eine `$vet`-Runde über den Bereich, Stopp bei Fehlschlag. Kein Push, kein PR – Prüfung danach über `git log` und den Diff gegen die Basis.

## Kontext sparsam nutzen
- Gezielt lesen: erst suchen (`rg`, Symbolnavigation), dann nur die relevanten Dateien bzw. Abschnitte lesen – nicht ganze Ordner.
- Lange Ausgaben (Tests, Builds, Logs) gefiltert ansehen, z. B. nur Fehler und die letzten Zeilen.
- Gedächtnis liegt lokal in `.agent/` (nicht im Git): `.agent/plan.md` (Plan, Status) und `.agent/notes.md` (Erkenntnisse, offene Punkte). Danach reicht das als Kontext – ich darf jederzeit neu starten.

## Compact instructions
Beim Komprimieren behalten: Stand von `.agent/plan.md` (aktueller Schritt, Status), neue Einträge in `.agent/notes.md`, offene Entscheidungen, aktuelle Fehlermeldungen und geänderte Dateien.
Weglassen: Erkundungs-Ausgaben, gelesene Dateiinhalte, erledigte Zwischenschritte.

## Sicherheit & Compliance
- Keine Secrets, Tokens, Zugangsdaten oder Kundendaten in Code, Logs, Testdaten, Commits oder Prompts. `.env`- und Secret-Dateien nicht lesen.
- Keine produktiven oder geteilten Systeme ansprechen. Ausnahme: ein Testsystem (z. B. Login-Sandbox), das in `.agent/verify.md` steht, nur zum Anmelden mit dem Testnutzer; Zugangsdaten nur aus Umgebungsvariablen, nie ausgeben. Migrations erzeugen ja, gegen geteilte Datenbanken anwenden nein.
- Eingaben validieren, parametrisierte Queries, Autorisierung serverseitig prüfen, keine sensiblen Daten in Fehlermeldungen.

## Stack-Konventionen (wenn das Projekt nichts anderes festlegt)

### Angular
- Standalone Components, Signals für Zustand, `inject()` statt Konstruktor-Injection, `ChangeDetectionStrategy.OnPush`.
- Neuer Control Flow (`@if`, `@for` mit `track`), strikt typisiert, kein `any`.
- RxJS nur wo Streams sinnvoll sind; Subscriptions mit `takeUntilDestroyed()` oder `toSignal()`.

### Django
- Views dünn halten, Logik in Models, Services oder Forms/Serializers.
- QuerySets effizient: `select_related`/`prefetch_related`, N+1 vermeiden.
- Migrations committen, bereits angewandte nie ändern. Konfiguration über Umgebungsvariablen.

### C# / .NET
- Nullable Reference Types an, durchgehend `async`/`await` (kein `.Result`/`.Wait()`), `CancellationToken` durchreichen.
- Dependency Injection über den Konstruktor, Options-Pattern für Konfiguration.
- EF Core: `AsNoTracking()` für reine Lesezugriffe, keine Queries in Schleifen.
