 Roadmap: Dotfiles – eine Dev-Umgebung für Linux und Windows 11
Updated: 2026-12-11

## Vision
Mit einem Befehl entsteht auf einem frischen CachyOS/Arch, Fedora, Debian/Ubuntu oder Windows 11 (+ WSL2 Arch)
die komplette persönliche Dev-Umgebung: Shell, Editoren, Runtimes, KI-Agents, Tiling-WM und Corne.
Bedienung (Bindings) und Aussehen (Theme, Fonts, Blur) sind privat unter Linux und auf der Arbeit unter Windows gleich;
alles wird in der neuesten Version installiert und mit `dot update` aktualisiert.

## Scope
- **MVP:**
  - `install.sh` für Arch/CachyOS, Fedora, Debian/Ubuntu (Debian nur CLI + Dev-Tools) und WSL2 Arch
  - `bootstrap.ps1` für Windows 11: winget-Apps, WSL Arch und Linux-Installer darin
  - `dot install | update | doctor` auf beiden Plattformen
  - Zed-Config (inkl. Projektvorlagen) und Agent-Config (Claude Code, pi) im Setup integriert
  - Hyprland (Linux) und GlazeWM (Windows) mit identischem, testgesichertem Keybinding-Vertrag
  - Einheitliches Theme (Tokyo Night, Ioskeley, Deckkraft/Blur) für alle Tools, testgesichert
  - Vial + udev für den Corne, Layout an den Vertrag angepasst; README und CHEATSHEET aktualisiert
- **Agent-Workflow v2 (M12–M18):** Ideen aus mattpocock/skills (MIT) angepasst übernehmen – `/grill` + Glossar/ADR,
    `/refine` (Prompt-Refiner), `/fix`, `/inspect` (Standards + Spec), `/diagnose`, `/retro`; alle KI-Dateien lokal unter `.agent/`,
    Git-Schreibaktionen nur durch den Menschen, ≤ ~150k Token pro Agent durch Dateien als Gedächtnis
- **Editor-Parität (M19–M21):** VS Code als zweiter Editor mit denselben Settings, Tasten (Vim + Leader), Tasks und
    Projektvorlagen wie Zed; Zed bleibt Referenz, Lücken (Ollama-Agent, Ghost-Text, pi-ACP, Blur) sind dokumentiert
- **Agent-Workflow v3 (M22–M25):** weniger Testballast (Gerüsttests vor jedem Commit löschen, nur Bestandstests committen),
    `/vet` prüft nur hohe Findings mit konkretem Fehlerszenario und behebt sie im selben Lauf, `next-all` nutzt `/vet` und läuft
    auch in pi, Codex als drittes Agent-Ziel neben Claude Code und pi
- **Agent-Workflow v4 (M26):** Design-Disziplin und Übernahme der Arbeit – Pläne nennen berührte Module und Wiederverwendung,
    `inspect` kennt die volle Smell-Liste, `/pr` schreibt PR-Texte mit Ticket und Merge Danger, `/wait-what` erklärt Entscheidungen
- **Agent-Workflow v5 (M27):** Beweis statt Behauptung nach Lauren Tans Prinzip „prove it works“ (pstack, MIT) – Feld **Proof:** je Schritt,
    Referenz-Skill `prove-it`, `next-all` prüft Belege selbst, `/vet` meldet unbewiesene Kriterien, `/verify-setup` schreibt ein lokales Prüfrezept
- **Later:** Codex CLI selbst installieren, Skill zum Ausdünnen bestehender Testsuiten, Secrets/SSH-Keys über einen Passwortmanager, Visual Studio/Rider-Settings, macOS, Fedora Atomic, VS Code-Extensions auf der Remote-WSL-Seite (ungeprüft, siehe `vscode-config/README.md`)
- **Not planned:** Desktop auf Debian, KDE-/Treiber-/Monitor-Einstellungen verwalten, bitidentische Builds

## Architecture
- **Stack:** Bash + Python ≥ 3.11 (Linux), PowerShell 5.1/7 (Windows), GNU Stow, mise, pacman/paru · dnf · apt, winget
- **Components:**
  ```
  bootstrap.sh (curl|bash)      bootstrap.ps1 (irm|iex)
        │ clone ~/dotfiles            │ winget-Apps, Windows-Configs + Theme, wsl --install archlinux
        ▼                             ▼
  install.sh / dot ──────────── (in WSL) install.sh
   ├ detect   Distro-Familie (arch|fedora|debian), WSL, Desktop-Profil
   ├ pkg      einheitliche Schnittstelle über pacman+paru | dnf | apt
   ├ system   Basis- und Build-Pakete         ├ tools    mise: CLI-Tools + Runtimes (latest)
   ├ apps     Zed, WezTerm, Ollama, Claude, pi ├ desktop  Hyprland-Stack (nur Arch/Fedora, kein WSL)
   ├ fonts    Ioskeley                         ├ theme    GTK/Qt, Cursor, Icons, Wallpaper
   ├ agents   agent-config rendern + kopieren  ├ dotfiles Stow + Konflikt-/Backup-Logik (links.py)
   ├ corne    Vial + udev-Regel                └ update   pkg upgrade · mise up · flatpak · Plugins · Agents
  ```
- **Core data:** `manifests/packages.tsv` (logischer Name → Paketname je Distro), `mise/config.toml` (Tools),
  `manifests/keybindings.tsv` (Aktion → Linux-/Windows-Binding), `theme/tokens.toml` (Palette, Fonts, Deckkraft, Blur, Rahmen),
  Stow-Pakete, `zed-config/`, `vscode-config/` (folgt `zed-config/`, Paritätstest mit Zuordnung Zed-Aktion → VS-Code-Befehl), `agent-config/`
- **Agent-Workflow (M12+):**
  ```
  /refine ─► .agent/prompts/<slug>.md ─┬► /plan-roadmap ─► .agent/ROADMAP.md (oder docs/ROADMAP.md)
  /grill  ─► .agent/GLOSSARY.md, adr/  ├► /plan-commits ─► .agent/plan.md ─► /next (fork) ─► Mensch committet
                                       └► /fix (1 Commit)            ▲ /diagnose (fork)
  /next-all: .agent/plan.md ─► Subagent je Schritt ─► Commit ─► /vet (+ Fix-Commit) ─► Push ─► Draft-PR (nur Claude) ─► Mensch merged
  /vet [base] (Korrektheit, Spec, Security) ─► .agent/reviews/ + Fixes ─► Mensch committet
  /inspect (3 Achsen, auf Abruf) ─► .agent/reviews/   /retro ─► .agent/retro/ ─► Vorschläge für agent-config/
  Ziele: agents.py rendert agent-config/ nach ~/.claude, ~/.pi/agent und ~/.codex (nur wenn Codex vorhanden)
  Gemeinsame Regeln: Referenz-Skill agent-workspace · Gedächtnis: .agent/notes.md + Plan-Log
  ```
- **Integrations:** GitHub Releases/API, mise-Registry, AUR, Flathub, winget, WSL, Ollama, Claude Code, pi, Codex

## Decisions
| # | Decision | Why | Alternative |
|---|---|---|---|
| 1 | Systempaketmanager nur für System, Build-Basis und Desktop; Dev-CLI-Tools + Runtimes über **mise** | überall gleiche, neueste Versionen (auch auf Debian), ein Update-Befehl | native Pakete je Distro |
| 2 | Node über mise statt fnm (`.nvmrc`/`.node-version` aktiv); Python bleibt bei uv | ein Versionsmanager weniger | fnm behalten |
| 3 | Linux-WM **Hyprland**, Modifier = linkes Alt wie in GlazeWM; KDE bleibt als Fallback-Session | erstklassig auf CachyOS, Text-Config (Stow), Blur passt zum transparenten Theme, GlazeWM-Befehle 1:1 abbildbar | Sway (stabiler, i3-nah, kein Blur) |
| 4 | Keybinding-Vertrag als TSV + Paritätstest gegen Hyprland-, GlazeWM-, Zed- und WezTerm-Config | Gleichheit wird geprüft, ohne Generator-Komplexität | Configs aus Vorlage generieren |
| 5 | Ein Einstieg `dot` (Linux) / `dot.ps1` (Windows) mit identischen Verben | leicht zu merken, Update = ein Befehl | getrennte Skripte pro Modul |
| 6 | `zed-config/` wird einzige Zed-Quelle (Stow-Paket), Duplikat `zed/` entfällt; Windows liest daraus | aktuell zwei identische Kopien | beide synchron halten |
| 7 | Agent-Config wird gerendert und kopiert, nicht verlinkt; Abweichungen zeigt `dot doctor` an | Claude Code/pi schreiben selbst in `settings.json` (z. B. `/model`) → Repo sonst ständig dirty | Symlinks |
| 8 | WSL-Distro **Arch Linux** (offizielles Image), GUI-Apps nativ unter Windows (Zed Remote-WSL, WezTerm WSL-Domain) | identischer Pfad wie CachyOS | Fedora wie bisher |
| 9 | Windows-C#: .NET SDK + Zed + Claude Code nativ; Visual Studio Community als Extra `vs` | schlanker Standard, VS nur bei Bedarf | VS immer installieren |
| 10 | **Theme-Vertrag** `theme/tokens.toml`: Tokyo Night (Night), Ioskeley Mono / Term Nerd Font, ein Deckkraft- und Blur-Wert; Tools nutzen ihr natives Tokyo-Night-Theme, sonst die Token-Werte; Paritätstest prüft | einheitlicher Look ohne Generator, gleiches Muster wie #4 | tinted-theming/Base16-Generator |
| 11 | KI-Artefakte lokal unter `.agent/` (Plan, Roadmap, Glossar, ADRs, Prompts, Reviews, Retro, Notizen), ausgeschlossen über `git rev-parse --git-path info/exclude`; `.agent-plan.md` → `.agent/plan.md` mit Lese-Fallback | nichts KI-Generiertes landet ungewollt im Repo; Pfad funktioniert auch in Worktrees | committen nach `docs/`, `.gitignore` |
| 12 | Git-/Tracker-Schreibaktionen (`git commit/push/merge/rebase`, `gh pr\|issue create`, `glab`) in Claude per `deny`, in pi als Regel; `next-all` wird nicht ausgeliefert, eine lokale Kopie wird toleriert | Git bleibt allein beim Menschen, hart erzwungen statt nur erbeten | `ask` wie bisher |
| 13 | Matt-Skills als eigene, angepasste Kopien in `agent-config/skills/` (MIT-Hinweis), kein Plugin | Plugin setzt auf GitHub-Tracker und ändert sich per Auto-Update | `claude plugin install` |
| 14 | Gemeinsame Konventionen in einem Referenz-Skill `agent-workspace`, Skills verweisen darauf | Regeln einmal pflegen, nur bei Bedarf im Kontext | alles in CLAUDE.md (immer geladen) |
| 15 | Kontextbudget ≤ ~150k über Struktur: `next`/`diagnose` im Fork, Review-Achsen als frische Subagents, Erkenntnisse in Dateien, `/clear` zwischen Schritten | Leistung bleibt hoch, jeder Schritt startet ohne Altlast | Auto-Compact, lange Sitzungen |
| 16 | `/inspect` (statt `/review`) läuft in der Hauptsession ohne `context: fork` und startet die zwei Achsen per Agent-Tool als frische Subagents (parallel, Typ `general-purpose`, Modell sonnet; Haupt-Skill sonnet/medium, er orchestriert nur und schreibt den Bericht); pi: Achsen nacheinander mit frischem Lesen. Name `inspect`, weil `/review` in Claude Code eingebaut ist | Subagents starten keine weiteren Subagents (Claude-Code-Doku zu Subagents), ein Fork von `next` kann also nicht prüfen; Hauptsession-Skills können mehrere Agent-Aufrufe in einer Nachricht parallel starten; kein Namenskonflikt mit `/review` und Skill `code-review` | `/review` als Name, Prüfung im Fork |
| 17 | Der Fehlersuche-Skill heißt `diagnose` statt `debug`; die TDD-Leitlinie ist der Referenz-Skill `tdd` (`user-invocable: false`), auf den `next`, `fix` und `diagnose` verweisen | `/debug` ist in Claude Code eingebaut (wie `/review`); eine Quelle für die Test-Regeln statt Kopien in drei Skills | Name `debug`, TDD-Regeln in jedem Skill wiederholt |
| 18 | Die Statusline (`agent-config/claude/statusline.sh`) ist reines Bash ohne `jq` und nur für Claude Code; pi nutzt seinen Footer | `jq` ist weder in `packages.tsv` noch `winget.tsv` (keine neue Abhängigkeit); pi zeigt den Kontext bereits selbst | `jq`-Abhängigkeit, eigene pi-Statusline |
| 19 | VS Code (Microsoft-Build) + VSCodeVim, Leader-Tasten in `vim.*KeyBindingsNonRecursive`, kein Which-Key-Popup; Zed bleibt Referenz | Remote-WSL, Marketplace und Claude-Code-Extension gibt es nur im Microsoft-Build; eine Extension weniger, einfach testbar | VSCodium/Code-OSS; `vscode-neovim`; `VSpaceCode.whichkey` |
| 20 | `vscode-config/` von Hand gepflegt, Paritätstest gegen `zed-config/` (Keymap, Theme, Tasks); Lücken stehen als Paritätslücke in Test-Ausnahmeliste und README | gleiches Muster wie #4/#10, Zed-Kommentare bleiben erhalten | beide Keymaps aus gemeinsamer TSV generieren |
| 21 | Linux: Stow nach `~/.config/Code/User/`; Windows: Kopie nach `%APPDATA%\Code\User\`; Extensions nur ergänzen, nie entfernen; Settings Sync bleibt aus | wie Zed (#6); Repo ist einzige Quelle | strikte Extension-Liste; Settings Sync |
| 22 | `dot editor-template` schreibt `.zed/` und `.vscode/` (gleiche Task-Labels und Debug-Namen); `dot zed-template` bleibt Alias | ein Projekt ist danach in beiden Editoren gleich bedienbar | getrennter `dot vscode-template` |
| 23 | KI in VS Code: `<space> a c` = Claude-Code-Extension, `a C`/`a P` = claude/pi im Terminal; kein Continue/Copilot | keine neue Abhängigkeit; Ollama-Funktionen bleiben Zed-exklusiv | Continue mit Ollama |
| 24 | (Teile durch #27 abgelöst: `CLAUDE_ONLY_SKILLS` und `/inspect` am Ende) `next-all` wird wieder ausgeliefert, nur für Claude Code und nur vom User startbar: arbeitet `.agent/plan.md` mit frischem Subagent je Schritt ab, committet, läuft `/inspect`, pusht (nur `git push -u origin HEAD`, nie force, nicht vom Default-Branch) und legt einen Draft-PR an. `git commit`, `git push` und `gh pr create` stehen nicht mehr in `deny`, sondern nur in den `allowed-tools` des Skills; außerhalb fragt Claude Code (`defaultMode`). Force-Push, Remote-Refs löschen oder spiegeln, `merge`, `rebase`, `gh pr merge`, Tickets und `glab` bleiben `deny`, ebenso `commit --no-verify|--amend|-a`, `add -f|-A|.`, Secret-Pfade bei `add`, `switch -f|-C|--discard-changes`, `gh pr create --repo` und PR-Bodys außer `.agent/pr-body.md`. Der Skill committet nur mit `git commit -F .agent/commit-msg.txt` (keine Message und keine Optionen in der Shell). Die Muster sind bewusst grob: Sie sperren auch manche harmlosen Pushes, `git commit -m` mit ` -a`/` -n`/`--am`/`--all` im Text und PR-Titel mit `--body`, ` -b` oder ` -F`, die dann umformuliert werden müssen; pi bekommt kein Gegenstück. Löst #12 für diese drei Befehle ab | ganzer Plan ohne Warten zwischen den Schritten; Mensch reviewt und merged den PR, `/next` bleibt der Weg mit Commit durch den Menschen | `deny` behalten und Commits weiter von Hand; Skill im Fork (kann `/inspect`-Subagents nicht starten) |
| 25 | Zwei Testarten: **Gerüsttests** prüft der Agent während Rot-Grün für sich und löscht sie vor jedem Commit-Vorschlag (`next`, `fix`, `diagnose`, `next-all`); **Bestandstests** werden committet, nur wenn sie fachliches Verhalten über die öffentliche Schnittstelle, eine Bug-Regression, einen Grenzfall mit Blast Radius medium/high oder eine Autorisierungs-/Validierungsregel absichern (Kriterien in `tdd`). `plan-commits`/`plan-roadmap` nennen pro Schritt/Meilenstein **Tests:** | weniger Testballast in Produktion, Umfang wird bei der Planfreigabe entschieden; Gerüsttests über Commits hinweg würden das Gate von `next` blockieren oder Lösch-Commits erzeugen | Tests behalten und Aufräumschritt am Planende |
| 26 | Neuer Skill `/vet [base]`: drei frische Subagents (Korrektheit, Spec, Security; pi/Codex nacheinander) melden nur `critical`/`important` mit **konkretem Fehlerszenario**, `minor` wird nicht gesucht; `Fix: small`-Findings werden im selben Lauf test-first behoben (Regressionstest = Bestandstest), ein Commit-Vorschlag mit allen Ids. Security-`critical` nur nach Bestätigung, `Fix: plan` nur gelistet, > 5 Findings → nichts beheben. `/inspect` bleibt unverändert auf Abruf; `next` schlägt nach dem letzten Schritt `/vet` vor | `/inspect` erzeugte viele Findings (bis 7 important + 14 minor je Lauf) und daraus viele Fix-Commits; eine Runde mit hoher Schwelle reicht als Standard | `/inspect` mit Schwellen-Flag; `/vet` nur meldend, Fixes per `/fix` |
| 27 | `next-all` löscht Gerüsttests je Schritt, ruft am Ende `/vet` statt `/inspect`, committet dessen Fixes als eigenen Commit und pusht nicht, wenn `/vet` anhält. Wird auch nach pi und Codex ausgeliefert: dort Commits auf dem Feature-Branch, **kein Push, kein PR** (pi: Ausnahme nur für `git switch -c`/`git commit` in `pi/AGENTS.md`, nur per Text; Codex: `git commit` = `prompt`). Löst `CLAUDE_ONLY_SKILLS` aus #24 ab | ganzer Plan am Stück in allen drei Agents; Push/PR bleiben dort, wo `allowed-tools`/`deny` sie hart begrenzen | `next-all` nur Claude; voller Umfang überall nur per Text |
| 28 | **Codex** als drittes Ziel von `agents.py`/`install.ps1` (Linux + Windows): rendert `AGENTS.md`, `skills/` und `rules/` aus `agent-config/` nach `~/.codex/`, nur wenn `~/.codex` oder `codex` im PATH existiert; `config.toml`, Auth und Sitzungen werden nicht verwaltet (wie #7). `rules/`: Push, Force-Push, merge, rebase, `gh pr\|issue`, `glab` = `forbidden`, `git commit` = `prompt` | eine Quelle für alle Agents, die von Hand gepflegte `~/.codex/` ist veraltet (`.agent-plan.md`, `docs/ROADMAP.md`) | `~/.codex/` weiter von Hand; Codex auch installieren |
| 29 | Skill-Texte behalten `/x`; das Codex-`AGENTS.md` sagt einmal, dass `/x` in Skills `$x` bedeutet | kein Umschreiben beim Rendern (fehleranfällig bei Pfaden wie `/usr/bin`) | `/x` → `$x` beim Rendern ersetzen |
| 30 | **Beweis statt Behauptung:** „Fertig“ heißt zusätzlich, die Änderung ist über die echte Oberfläche (CLI, API, UI, erzeugte Datei) bewiesen; Belegart passt zur Behauptung, Tippfehler brauchen nur den Diff. Regeln im Referenz-Skill `prove-it` (eigene Worte nach pstack/lauren-poteto-rules, MIT), Labels `observed`/`reported`/`inferred`/`untested`, nur `observed` gilt | grüne Tests und Builds sind Stellvertreter; die offenen manuellen Abnahmen in M22–M25 zeigen, dass Belege fehlen | nur `tdd` und **Verify** wie bisher; Stop-Hook in Claude Code |
| 31 | Feld **Proof:** je Planschritt neben **Verify:**; `next` loggt den Beweis im Plan, `next-all` führt ihn selbst erneut aus (Subagent-Beweis = `reported`), `/vet` meldet ein **Done when** ohne `observed`-Beleg als `important` | Worker-Meldungen allein sind kein Beleg; `/vet` braucht eine Quelle im Plan | Beweis nur im Bericht; `/vet` ohne Beleg-Prüfung |
| 32 | `/verify-setup` schreibt das Prüfrezept (Launch, Doctor, Drive, Evidence, Cleanup, Features) **lokal** nach `.agent/verify.md` und spielt es einmal durch; Belege unter `.agent/evidence/` | gleiche Ablage wie Plan und Roadmap (#11); Übernahme ins Repo bleibt Entscheidung des Nutzers | Projekt-Skill `verify-<app>` im Repo committen |
| 33 | `/verify-setup` erarbeitet **Stack** (Nachbar-Repos per Pfad, Startreihenfolge, Ports) und **Test login** pro Projekt mit dem Nutzer (Auth-Mechanismus, Testnutzer, Variablennamen; eine Fragerunde mit Empfehlung), kein Standard-Auth. Im Rezept nur Variablennamen, Werte setzt der Nutzer in der Shell; Login-Zustand (z. B. Playwright `storageState`) nur unter `.agent/verify/`; auf einem Testsystem nur anmelden. Ausnahme in `CLAUDE.md`, `pi/AGENTS.md`, `codex/AGENTS.md` für ein in `.agent/verify.md` genanntes Testsystem | Stack und Login sind projektspezifisch (z. B. mehrere Repos, Login über eine Sandbox ohne Seed-Nutzer); keine Secrets in Dateien | fester Standard (z. B. Keycloak) in den Skills, Zugangsdaten im Rezept |
| 34 | `/verify-setup` kennt ein **VM-Ziel** (`skills/verify-setup/VM.md`) für Installer, Dienste und systemweite Änderungen: VM und Checkpoint nennt der Nutzer, je Lauf Checkpoint zurücksetzen, Steuerung vom Host per PowerShell Direct (Beispiel Hyper-V), stille Installation mit ausführlichem Log als Beweis, Gast-Zugangsdaten nur als Variablennamen; der Agent legt keine Checkpoints an oder löscht sie | ein Installer (z. B. WiX-MSI) lässt sich nur auf einem sauberen System beweisen, nicht auf dem Entwicklerrechner | Installer auf dem Host testen; Installer-UI per Computer-Use durchklicken |

## Risks & unknowns
| Risk | Impact | Mitigation |
|---|---|---|
| Hyprland ändert Config-Syntax („immer neueste Version“) | Desktop nach Update kaputt | Config-Prüfung in Tests und `dot doctor`, KDE-Fallback-Session, Update zeigt Changelog-Hinweis |
| Alt-Bindings kollidieren mit Apps (Zed, Menüs) oder mit reservierten Windows-Tasten | uneinheitliche Bedienung | Vertrag prüft Kollisionen mit Zed/WezTerm-Keymaps; Spike als erster Schritt in M6 |
| Nicht jedes Tool kann Blur/Transparenz/eigene Farben (Claude Code nur eingebaute Themes, Blur hängt von Compositor bzw. Windows-Backdrop ab) | Look nicht überall 100 % gleich | dokumentierte Ausnahmeliste im Theme-Test, nächstliegende Variante (z. B. Acrylic unter Windows) |
| Firmen-Windows: winget/WSL eingeschränkt, Proxy, Managed Settings für Claude | Bootstrap bricht ab | `-DryRun` + Vorabprüfung, klare Fehlermeldungen, User-Scope-Installationen bevorzugen |
| Neueste Versionen statt Pins | weniger reproduzierbar | Neovim-Lockfile bleibt, `dot update` listet Versionsänderungen, mise-Lockfile optional |
| GUI, Windows und Hardware (Corne) nicht im Container testbar | Fehler erst am Zielsystem | Container-Matrix für Linux-CLI, Pester + Windows-Runner für DryRun, manuelle Abnahmeliste |
| Bestehende Fedora-only-Tests (`tests/test_install.py`) | Umbau bricht Tests | Tests in M1 auf Distro-Matrix umstellen, bevor Module wachsen |
| Ein geforkter Skill (`next`) kann keine weiteren Subagents starten (bestätigt, Entscheidung #16) | `/inspect` mit zwei Achsen nicht aus `next` heraus möglich | `/inspect` läuft in der Hauptsession, `next` schlägt es am Meilensteinende nur vor |
| pi: 32k Kontext, keine Subagents, keine `deny`-Regeln | neue Skills sprengen den Kontext oder umgehen die Git-Sperre | Skills kurz halten, Fallback „Achsen nacheinander“, Regel in `pi/AGENTS.md`; Container-Test prüft Skill-Größe |
| `next-all`/`handoff` kommen evtl. zusätzlich per claude.ai-Sync oder Plugin (`anthropic-skills:`, `next-all:next-all`) | alte `next-all`-Fassung committet ohne die neuen Stopp-Regeln | Plugin `next-all:next-all` selbst deaktivieren; `deny` sperrt weiter Force-Push/merge/rebase; `dot doctor` meldet fremde Skills, Entfernen in claude.ai manuell |
| Retro auf Session-Logs (`~/.claude/projects/*.jsonl`) ist sehr groß | Retro sprengt selbst das Budget | Retro liest primär `.agent/notes.md`, Plan-Log, Reviews; Logs nur gefiltert (Fehler, teure Tool-Calls) |
| Umzug `.agent-plan.md` → `.agent/plan.md` | laufende Pläne in Projekten werden nicht gefunden | Lese-Fallback auf den alten Pfad, Hinweis zum Verschieben |
| VSCodeVim/VS Code belegen Tasten anders (`ctrl-k` ist Akkord-Präfix, `ctrl-h/j/l` belegt) | Leader- oder Pane-Tasten greifen nicht oder brechen Standard-Akkorde | `ctrl-hjkl` nur im Normal/Visual-Modus und in Panels (`when`-Klauseln wie Zed-Kontexte); Spike als erster Schritt in M20 |
| Nicht jede Zed-Aktion hat einen VS-Code-Befehl (z. B. Zoom, Docks, Inline-Blame-Toggle) | Parität nur teilweise | Zuordnung im Test, Lücken explizit in Ausnahmeliste + README statt Ersatzaktion |
| VS Code ist nicht überall Distro-Paket (Arch: AUR `visual-studio-code-bin`, Fedora: Microsoft-Repo, Debian: kein Desktop) | Installation bricht ab | Paketzeile je Distro, Fedora über Microsoft-RPM-Repo; Container-Matrix prüft nur Config/Links, GUI manuell |
| Agent stuft zu viele Tests als Gerüsttest ein | Fachlogik ohne Bestandstest | Kriterien in `tdd`, Feld **Tests:** wird bei der Planfreigabe geprüft, Bericht nennt gelöschte Gerüsttests, Regressionstests sind immer Bestand |
| `/vet` behebt ohne menschlichen Blick zwischen Finding und Fix | falscher oder zu breiter Fix | roter Regressionstest zuerst, ≤ 5 Findings, Security-`critical` nur nach Bestätigung, Mensch committet (bei `next-all`: Draft-PR) |
| Codex ändert Skill-, Rules- oder Subagent-Format schnell (`multi_agent` deprecated, `multi_agent_v2`) | Skills/Regeln werden still ignoriert | Spike als erster Schritt in M25, Test prüft gerenderte Struktur, Fallback „Achsen nacheinander“ wie pi |
| `next-all` in pi nur per Text abgesichert | pi committet außerhalb von `next-all` | Ausnahme eng auf `git switch -c`/`git commit` im Skill begrenzt, kein Push/PR, Feature-Branch-Pflicht im Skill |
| VS Code schreibt bei UI-Änderungen in die verlinkte `settings.json`/`keybindings.json` | Repo wird dirty | wie bei Zed akzeptiert; README-Hinweis, Änderungen bewusst committen |

## Milestones

### M1 [x] Multi-Distro-Kern
- **Goal:** `install.sh` läuft auf Arch/CachyOS, Fedora und Debian/Ubuntu statt nur auf Fedora.
- **Includes:** `detect` (Familie, WSL, Profil desktop/headless), `pkg`-Abstraktion (paru bzw. yay vorhanden, sonst paru bootstrappen), `manifests/packages.tsv`, `system`-Modul pro Familie, Fedora-Sperre entfernen, Tests umbauen, Podman-Container-Matrix + GitHub-Actions-CI
- **Done when:** `./install.sh --only system` läuft real in `archlinux`-, `fedora`- und `debian`-Containern grün; `--dry-run` auf diesem CachyOS zeigt einen Arch-Plan
- **Depends on:** –
- **Size:** L, ~7 commits

### M2 [x] Tools über mise + `dot`-Befehl
- **Goal:** Alle Dev-Tools in neuester Version über mise; Installation, Update und Diagnose über `dot`.
- **Includes:** globale mise-Config (Neovim, Node LTS, uv, Starship, tree-sitter, lazygit, ripgrep, fd, fzf, bat, delta …), Migration fnm → mise in zsh, `dot install|update|doctor`, Update-Pfad pro Familie
- **Done when:** frischer Container → `dot install` → `nvim`, `node`, `uv` vorhanden; `dot update` aktualisiert System, mise und Plugins; `dot doctor` zeigt Versionen und Probleme
- **Depends on:** M1
- **Size:** M, ~6 commits

### M3 [x] Zed integrieren
- **Goal:** Die neue Zed-Config ist Teil des Setups – Linux per Stow, Windows aus derselben Quelle.
- **Includes:** `zed-config/` als einzige Quelle, `zed/` entfernen, eigenen Installer ablösen, `dot zed-template angular|django|dotnet PFAD`, Windows-Installer-Pfade anpassen, Zed-Paket je Distro
- **Done when:** nach `dot install` sind die Zed-Dateien verlinkt, `dot zed-template dotnet /tmp/x` legt `.zed/` an, Windows-Tests grün
- **Depends on:** M2
- **Size:** S, ~4 commits

### M4 [x] Agent-Config integrieren
- **Goal:** Claude Code, pi und Ollama werden installiert und mit der Agent-Config versorgt.
- **Includes:** `agents`-Modul (Skills mit Claude-Frontmatter rendern, kopieren mit Backup, idempotent), Claude Code (nativer Installer), pi (npm über mise-Node), Ollama + Modelle optional, `dot update` aktualisiert die Agents, `dot doctor` meldet lokale Abweichungen
- **Done when:** frischer Container → `~/.claude` und `~/.pi/agent` befüllt; zweiter Lauf erzeugt keine Backups; `claude --version` und `pi --version` laufen
- **Depends on:** M2
- **Size:** M, ~5 commits

### M5 [x] Einheitliches Theme: Terminal, Editoren, CLI
- **Goal:** Ein Theme-Vertrag gilt für alle Terminal-, Editor- und CLI-Tools.
- **Includes:** `theme/tokens.toml` (Palette, Fonts, Größen, Deckkraft, Blur, Rahmen/Radius), Theme-Paritätstest mit Ausnahmeliste, Zed zurück auf Tokyo Night + Ioskeley + Transparenz/Blur (neue Config nutzt One Dark/`.ZedMono`), WezTerm (0.75) und Zed auf einen Deckkraftwert, Neovim, tmux, Starship, fzf, bat/delta, lazygit, btop, yazi, Claude Code/pi
- **Done when:** Paritätstest grün; WezTerm, Zed und Neovim nebeneinander mit gleichen Farben, Fonts und gleicher Deckkraft
- **Depends on:** M2, M3
- **Size:** M, ~6 commits

### M6 [x] Keybinding-Vertrag + Hyprland-Desktop
- **Goal:** Hyprland auf Arch/Fedora mit denselben Bindings wie GlazeWM und dem Theme aus M5.
- **Includes:** `manifests/keybindings.tsv` + Paritätstest, Stow-Paket `hypr/` (Hyprland mit Blur/Rahmen aus Tokens, Waybar wie Zebar, Launcher auf `Alt+Space` wie Flow, Mako, Hyprlock/Hypridle, Clipboard-Verlauf, Screenshot), `theme`-Modul (GTK/Qt dunkel, Cursor, Icons, Wallpaper), `desktop`-Modul nur auf Desktop-Profil, GlazeWM-Bindings an den Vertrag angleichen
- **Done when:** auf CachyOS in die Hyprland-Session einloggen, alle Vertrags-Bindings funktionieren, GTK-/Qt-Apps dunkel im Tokyo-Night-Look; beide Paritätstests grün; KDE-Session startet weiterhin
- **Depends on:** M1, M5
- **Size:** L, ~8 commits

### M7 [x] Windows nativ neu aufbauen
- **Goal:** `bootstrap.ps1` richtet Windows 11 mit einem Befehl ein, im selben Look, und hält es aktuell.
- **Includes:** winget-Liste (WezTerm, Zed, GlazeWM, Zebar, Flow, PowerShell 7, Git, .NET SDK, Ollama, Claude Code), Extra `vs`, Zed- und Agent-Config nativ, Theme aus Tokens (Dark Mode, GlazeWM-Rahmen/Transparenz, Zebar, Flow-Theme, WezTerm-Acrylic), `dot.ps1 install|update|doctor` (gezieltes `winget upgrade`), Pester-Tests + Windows-CI-Runner
- **Done when:** frische Win11-VM: `bootstrap.ps1` liefert die Windows-Seite komplett und optisch wie Linux; `dot.ps1 update` aktualisiert sie; CI grün
- **Depends on:** M3, M4, M5, M6
- **Size:** L, ~8 commits

### M8 [x] WSL2-Arch-Integration
- **Goal:** Der Windows-Bootstrap richtet WSL Arch ein und startet darin den Linux-Installer.
- **Includes:** `wsl --install archlinux`, Benutzer + sudo, `.wslconfig` (mirrored networking für Ollama), WezTerm-Default-Domain Arch, Zed Remote-WSL, `dot.ps1 update` aktualisiert auch WSL
- **Done when:** frische Win11-VM: ein Befehl → WezTerm öffnet zsh in Arch, Zed öffnet ein WSL-Projekt mit LSP, Claude läuft in WSL
- **Depends on:** M2, M7
- **Size:** M, ~5 commits

### M9 [x] Ein-Befehl-Bootstrap + Zusatztools
- **Goal:** Ein Befehl auf frischem CachyOS oder Windows, ohne vorher manuell zu klonen.
- **Includes:** `bootstrap.sh` (curl|bash, HTTPS-Clone nach `~/dotfiles`, startet `dot install`), zsh als Login-Shell (mit Rückfrage), Zusatztools: eza, yazi, tealdeer, just, lazydocker/podman-tui
- **Done when:** frischer Container und frische CachyOS-VM: ein Befehl → komplette Umgebung; zweiter Lauf ändert nichts
- **Depends on:** M2, M3, M4, M5, M6, M8
- **Size:** M, ~4 commits

### M10 [x] Corne
- **Goal:** Vial installiert, Corne ohne root nutzbar, Layout zum Vertrag passend.
- **Includes:** `corne`-Modul (Vial: AUR bzw. AppImage mit Digest-Prüfung, udev-Regel; Windows: Vial-Release), `corne_v4.vil` um Layer für WM-/Navigations-/Zahlen-Bindings ergänzen, Layer-Doku
- **Done when:** Vial erkennt den Corne unter Linux ohne sudo und unter Windows; neues Layout geladen, alle Vertrags-Bindings mit dem Corne erreichbar
- **Depends on:** M6
- **Size:** S, ~4 commits

### M11 [x] Doku + Cheatsheet
- **Goal:** README und CHEATSHEET beschreiben den neuen Stand vollständig.
- **Includes:** README neu (Bootstrap, Distros, `dot`, Windows, Theme), `windows/README.md`/`MANUAL.md` aktualisieren, `zed-config/`/`agent-config/`-READMEs angleichen, CHEATSHEET: Hyprland = GlazeWM, `dot`, Zed/Agents, Corne-Layer
- **Done when:** jedes Binding im CHEATSHEET steht im Vertrag (Test), Installationsanleitung auf frischer VM nachvollzogen
- **Depends on:** M1, M2, M3, M4, M5, M6, M7, M8, M9, M10
- **Size:** S, ~3 commits

### M12 [x] Lokale `.agent/`-Ablage + Git-Sperre
- **Goal:** Alle KI-Dateien liegen lokal unter `.agent/`, und Agents können nichts committen, pushen oder Tickets anlegen.
- **Includes:** Referenz-Skill `agent-workspace` (Layout, Exclude-Helfer, Format `notes.md`, Git-Regel, Kontextbudget), `plan-roadmap`/`plan-commits`/`next` auf `.agent/` umstellen (Fallback alter Pfad), `deny`-Regeln in `claude/settings.json`, Regel in `pi/AGENTS.md` und `CLAUDE.md`, `next-all` in `LEGACY` von `scripts/agents.py`, `dot doctor` meldet fremde Skills, Tests/Container-Check anpassen
- **Done when:** in einem Testprojekt schreibt `/plan-commits` nach `.agent/plan.md` und `.agent/` steht in `info/exclude`; `git commit` durch Claude wird abgelehnt; `bash scripts/check.sh` grün
- **Depends on:** M4
- **Size:** M, ~6 commits

### M13 [x] `/grill` mit Glossar und ADRs
- **Goal:** Ein Interview in Runden schärft Pläne und baut nebenbei Glossar und ADRs auf.
- **Includes:** Skill `grill` (grilling + domain-modeling: Frontier-Runden mit Empfehlung, Fakten selbst nachschlagen, `.agent/GLOSSARY.md` + `.agent/adr/` inline, ADR nur bei schwer umkehrbar + überraschend + echter Abwägung), `plan-roadmap` nutzt Grill-Runden statt fester Fragenliste, `plan-commits`/`next` lesen das Glossar
- **Done when:** `/grill` an einer Beispielidee: nummerierte Runden mit Empfehlung, Glossareintrag im Format mit `_Avoid_`; `/plan-roadmap` fragt in Runden
- **Depends on:** M12
- **Size:** M, ~4 commits

### M14 [x] Prompt-Refiner `/refine` + `/fix`
- **Goal:** Aus eigenem Prompt + Kontext (Ticket, Pfade) entsteht im Dialog ein optimaler Prompt für Roadmap, Plan oder Fix.
- **Includes:** Skill `refine` (Ziel `roadmap|commits|fix`, Grill-Runden, Vorlage je Ziel: Ziel, Kontext, Akzeptanzkriterien, Grenzen, Glossarbegriffe; Ausgabe `.agent/prompts/<slug>.md`), `plan-roadmap`/`plan-commits`/`fix` nehmen einen Prompt-Pfad an, Skill `fix` (kleine Korrektur, Test zuerst, ein Commit-Vorschlag, stoppt), pi-Prompts
- **Done when:** `/refine fix "<Ticket-Text>"` stellt Fragen und schreibt eine Prompt-Datei; `/fix .agent/prompts/<slug>.md` setzt um, prüft und stoppt mit Commit-Vorschlag
- **Depends on:** M13
- **Size:** M, ~5 commits

### M15 [x] `/inspect` auf zwei Achsen
- **Goal:** Änderungen werden getrennt gegen Standards und gegen Spec (Planschritt/Meilenstein/Prompt) geprüft.
- **Includes:** Spike Subagents aus Skill/Fork, Skill `inspect` (Fixpunkt, Standards-Quellen + Fowler-Smell-Liste, Spec aus `.agent/plan.md`/Roadmap/Prompt, zwei frische Subagents, Bericht nach `.agent/reviews/<datum>-<slug>.md`, nicht zusammenmischen), pi-Fallback nacheinander, `pi/prompts/review.md` durch `inspect.md` ersetzen, `next` schlägt `/inspect` nach dem letzten Schritt vor
- **Done when:** `/inspect main` auf einem Branch liefert getrennte Abschnitte „Standards“ und „Spec“ und eine Datei unter `.agent/reviews/`
- **Depends on:** M12
- **Size:** M, ~4 commits

### M16 [x] `/diagnose` + TDD-Leitlinie
- **Goal:** Schwere Fehler werden diszipliniert eingegrenzt; `next` und `fix` arbeiten rot-grün-refactor.
- **Includes:** Skill `diagnose` nach diagnosing-bugs (rote Feedback-Schleife → minimieren → Hypothesen → instrumentieren → fix → Regressionstest), läuft im Fork, Befunde in `.agent/notes.md`; TDD-Leitlinie (gute/schlechte Tests) als Referenz-Skill `tdd` für `next`/`fix`
- **Done when:** `/diagnose` an einem eingebauten Fehler: reproduzierender Test zuerst, Ursache in `notes.md`, Fix + Regressionstest
- **Depends on:** M12
- **Size:** S, ~3 commits

### M17 [x] `/retro` + Kontextbudget sichtbar
- **Goal:** Nach Meilenstein oder Sitzung kommen konkrete Verbesserungen für Skills, Checks und Steuerdateien – sortiert nach Schwere.
- **Includes:** Skill `retro` (Kategorien Navigation, automatische Checks, Standards, CLAUDE.md-Größe, Tool-Ökonomie, No-Ops, Informationszugang; Quellen `notes.md`, Plan-Log, Reviews, gefilterte Logs; Ausgabe `.agent/retro/`, ändert nichts selbst), Referenz writing-for-agents, Statusline mit Kontextverbrauch, Budget-Hinweis in `next`/`plan-commits`
- **Done when:** `/retro` nach einem Meilenstein liefert priorisierte Vorschläge mit Zielpfad in `agent-config/`; Statusline zeigt Kontext in %
- **Depends on:** M15
- **Size:** M, ~4 commits

### M18 [x] Workflow-Doku + Router
- **Goal:** Der neue Ablauf ist auf einen Blick verständlich und der passende Skill schnell gefunden.
- **Includes:** `agent-config/README.md` (Ablauf, `.agent/`-Layout, Git-Regel, Kontextstrategie), Skill `flow` (welcher Skill passt wann, kurz), CHEATSHEET-Abschnitt Agents, MIT-Hinweis für übernommene Inhalte
- **Done when:** README und CHEATSHEET nennen jeden Skill; `/flow "kleiner Bug im Login"` empfiehlt `/refine fix` → `/fix`
- **Depends on:** M13, M14, M15, M16, M17
- **Size:** S, ~3 commits

### M19 [ ] VS Code-Basis: Installation + Settings
- **Goal:** Nach `dot install` (Linux) bzw. `dot.ps1 install` (Windows) startet VS Code mit Tokyo Night, Ioskeley, Vim und denselben Editor-Settings wie Zed.
- **Includes:** Paket `vscode` in `packages.tsv`/`winget.tsv`, Stow-Paket `vscode-config/` (`settings.json`, `extensions.txt`), Windows-Kopie nach `%APPDATA%\Code\User`, Extensions ergänzen im `apps`-Modul und `dot update`, Settings-Parität (Theme, Fonts, Zeilennummern, Autosave, Format on Save, Formatter je Sprache, basedpyright/ESLint, Ausschlüsse, Terminal, Git-Blame), VS-Code-Fall in `tests/test_theme.py`, `dot doctor` (Links, fehlende Extensions), Container-Matrix prüft Links
- **Done when:** `dot install` verlinkt `~/.config/Code/User/settings.json`, fehlende Extensions werden installiert, `dot doctor` meldet nichts; Theme-Paritätstest grün; Windows-Pester grün
- **Depends on:** M3, M5
- **Size:** M, ~5 commits

### M20 [ ] Keybinding-Parität Zed ↔ VS Code
- **Goal:** Jede Zed-Taste (Leader, `ctrl-hjkl`, Projekt-Panel, Debug, Tabs, `jk`) löst in VS Code dieselbe Aktion aus oder ist dokumentierte Paritätslücke.
- **Includes:** Spike `when`-Klauseln/Akkord-Konflikte, Leader-Tasten in VSCodeVim-Settings, `keybindings.json` (global, Panels, Terminal, Debug, Tabs), globale Tasks (Claude Code, pi, lazygit …) in User-`tasks.json`, Paritätstest Zed-Aktion → VS-Code-Befehl mit Ausnahmeliste, Kollisionsprüfung gegen `manifests/keybindings.tsv`, README `vscode-config/` + CHEATSHEET-Spalte
- **Done when:** Paritätstest grün und schlägt bei einer neuen Zed-Taste ohne Gegenstück fehl; manuell: `<space> f f`, `<space> g g`, `<space> a c`, `ctrl-h/l`, `jk` verhalten sich in beiden Editoren gleich
- **Depends on:** M19
- **Size:** M, ~5 commits

### M21 [~] Projektvorlagen für beide Editoren
- **Goal:** `dot editor-template <typ> PFAD` macht ein Angular-, Django- oder .NET-Projekt in Zed und VS Code gleich bedienbar (`<space> r r/b/t/l/f`, gleiche Debug-Konfigurationen).
- **Includes:** `vscode-config/projects/<typ>/.vscode/{tasks,launch,settings}.json` mit gleichen Labels/Namen wie `.zed/`, `dot editor-template` (+ Alias `zed-template`, `--dry-run`/`--backup`), Paritätstest Task-Labels und Debug-Namen, Container-Matrix (Kopie + Idempotenz), README/CHEATSHEET
- **Done when:** `dot editor-template dotnet /tmp/x` legt `.zed/` und `.vscode/` an, zweiter Lauf meldet „aktuell“; Test Labels/Debug-Namen Zed = VS Code grün; `dot zed-template` funktioniert weiter
- **Depends on:** M20
- **Size:** M, ~4 commits

### M22 [~] Bestandstests statt Testballast
- **Goal:** Agents committen nur noch Bestandstests; Gerüsttests verschwinden vor jedem Commit-Vorschlag.
- **Includes:** Begriffe Gerüsttest/Bestandstest und Behaltekriterien in `tdd`; `next`, `fix`, `diagnose` löschen Gerüsttests vor dem Commit-Vorschlag und nennen sie im Bericht; Feld **Tests:** je Schritt in `plan-commits` und je Meilenstein in `plan-roadmap`; Notiz „Testsuiten ausdünnen“ als späterer Kandidat
- **Tests:** `tests/test_agents.py` prüft Feld **Tests:** in den Planvorlagen und Verweise auf `tdd`
- **Done when:** `/plan-commits` erzeugt Schritte mit **Tests:**; `/next` an einem Beispielschritt committet nur Tests, die ein Kriterium aus `tdd` erfüllen, und der Bericht nennt entfernte Gerüsttests; `bash scripts/check.sh` grün
- **Depends on:** M16
- **Size:** S, ~3 commits

### M23 [~] `/vet`: hohe Findings prüfen und beheben
- **Goal:** Eine Review-Runde nach dem Plan meldet nur kritische und hohe Findings mit konkretem Fehlerszenario und behebt sie im selben Lauf.
- **Includes:** Skill `vet` (Fixpunkt wie `inspect`, Achsen Korrektheit/Spec/Security als frische Subagents, Schwelle, Fix-Regeln aus #26, Bericht in `.agent/reviews/` im Format von `inspect` mit Status), pi-Prompt `vet.md`, `next` §6 schlägt `/vet` vor, `flow`, `agent-config/README.md`, CHEATSHEET
- **Tests:** `tests/test_agents.py` prüft Rendering von `vet` nach Claude und pi
- **Done when:** `/vet main` auf einem Branch mit eingebautem Bug meldet kein `minor`, behebt den Bug mit rotem Regressionstest und endet mit einem Commit-Vorschlag; mit > 5 Findings ändert es nichts; Security-`critical` fragt vorher
- **Depends on:** M22
- **Size:** M, ~4 commits

### M24 [~] `next-all` mit `/vet`, auch in pi
- **Goal:** `next-all` arbeitet den Plan mit Bestandstests und abschließender `/vet`-Runde ab, in Claude mit Push/Draft-PR, in pi nur mit Commits.
- **Includes:** `next-all` nach #27 (Gerüsttest-Regel über `next`, `/vet` statt `/inspect`, Fix-Commit, Stopp ohne Push), Push/PR-Abschnitt nur für Claude Code, `CLAUDE_ONLY_SKILLS` entfernen, pi-Prompt `next-all.md`, Ausnahme in `pi/AGENTS.md`, Entscheidung #24 ergänzen, README/CHEATSHEET/`flow`
- **Tests:** `tests/test_agents.py` prüft `next-all` im pi-Ziel und dass `allowed-tools` nur in Claude landet
- **Done when:** `dot install --only agents` legt `next-all` in Claude und pi ab; `/next-all` in Claude endet mit `/vet`-Fix-Commit und Draft-PR, in pi mit Commits auf dem Feature-Branch ohne Push; hält `/vet` an, wird nicht gepusht
- **Depends on:** M23
- **Size:** M, ~4 commits

### M25 [~] Codex als drittes Agent-Ziel
- **Goal:** `dot install`/`install.ps1` richten Codex aus `agent-config/` ein: dieselben Skills, aktuelle Regeln, Git-Sperre.
- **Includes:** Spike Codex-Skill-, Rules- und Subagent-Format (0.171), Ziel `codex` in `scripts/agents.py` (nur wenn vorhanden, `CODEX_HOME` beachten) und `install.ps1 -Only codex`, `agent-config/codex/AGENTS.md` (aus dem jetzigen `~/.codex/AGENTS.md`, auf `.agent/` und #29 aktualisiert), `agent-config/codex/rules/git.rules` nach #28, `dot doctor`/`dot update`, Container-Matrix, README/CHEATSHEET
- **Tests:** `tests/test_agents.py` (Rendering, kein Ziel ohne Codex, `config.toml` unberührt), Pester für `-Only codex`
- **Done when:** `dot install --only agents --backup` ersetzt die von Hand gepflegten `~/.codex/{AGENTS.md,skills,rules}`, `config.toml`/`auth.json` bleiben unberührt; `$next` und `$vet` sind in Codex aufrufbar; `git push` wird abgelehnt, `git commit` fragt nach; ohne Codex rendert nichts nach `~/.codex`
- **Depends on:** M24
- **Size:** M, ~5 commits

### M26 [x] Agent-Workflow v4: Design, PR, Ownership
- **Goal:** Arbeits-Skills erzeugen wiederverwendbaren, gut gestalteten Code und prüfbare PRs; der Nutzer sieht jede Entscheidung des Agents.
- **Includes:** Sync mit mattpocock/skills `1fffdf0`, Referenz-Skill `codebase-design`, Plan-Abschnitt `## Design`, vollständige Smell-Basis in `inspect`, Feld `Ticket:` mit Commit-Footer, **Decisions:** im `next`-Bericht, Skill `pr` (löst `next-all/PR-FORMAT.md` ab), Skill `wait-what`, README/CHEATSHEET/`flow`
- **Tests:** `tests/test_agents.py` prüft Rendering der neuen Skills nach Claude, pi und Codex sowie die neuen Felder in den Vorlagen
- **Done when:** `/plan-commits` erzeugt `## Design`; `/pr` schreibt `.agent/pr-body.md` mit allen Sektionen; der `next`-Bericht zeigt Decisions und Ticket-Footer; `bash scripts/check.sh` grün (bis auf die vorbestehenden Dry-Run-Fehler)
- **Depends on:** M25
- **Size:** M, ~8 commits

### M27 [~] Agent-Workflow v5: Beweis statt Behauptung
- **Goal:** Kein Agent meldet „fertig“ ohne Beleg von der echten Oberfläche; Vermutungen sind als solche markiert.
- **Includes:** Referenz-Skill `prove-it` (+ NOTICE), `agent-workspace` mit `evidence/` und `verify.md`, Feld **Proof:** in `plan-commits`/`plan-roadmap`/`refine`, Beweis in `next`/`fix`/`diagnose`, `next-all` führt Beweise selbst aus, `/vet`-Spec-Achse, `pr`/`jourfix`, Skill `verify-setup` + pi-Prompt, „Fertig heißt“ in `CLAUDE.md`, `pi/AGENTS.md`, `codex/AGENTS.md`, README/CHEATSHEET/WORKFLOW/`flow`
- **Tests:** `tests/test_agents.py` prüft Rendering von `prove-it` und `verify-setup` nach Claude, pi und Codex, Feld **Proof:**, Verweise in den Ausführern und die Regel in allen drei Anweisungsdateien
- **Done when:** `/next` an einem Beispielschritt mit CLI-Verhalten liefert einen **Proof:**-Block mit ausgeführtem Befehl und Ausgabe (`observed`); ein Tippfehler-Schritt startet nichts und belegt per Diff; `/verify-setup` auf diesem Repo schreibt `.agent/verify.md` und spielt es einmal durch; `bash scripts/check.sh` grün (bis auf die bekannten Windows-Fehler)
- **Depends on:** M26
- **Size:** M, ~6 commits

## Definition of done (every milestone)
- `bash scripts/check.sh` grün (ShellCheck, Syntax, Secret-Scan, Python-Tests; Pester, falls pwsh vorhanden)
- Container-Matrix grün für betroffene Distros; `--dry-run` schreibt nichts
- Wiederholter Lauf ist idempotent, bestehende Dateien nur mit `--backup` ersetzt
- Neue/geänderte Configs halten Keybinding- und Theme-Vertrag ein (sobald vorhanden)
- Keine Secrets oder privaten Daten im Repo; betroffene README-Abschnitte aktualisiert
- Agent-Skills (ab M12): laufen in Claude Code und pi (ab M25 auch Codex), keine Git-Schreibaktion, schreiben nur unter `.agent/`, `dot install --only agents` idempotent

## Changelog
- 2026-11-21: roadmap created
- 2026-11-21: einheitliches Theme ergänzt (Entscheidung #10, neuer M5, Theme-Anteile in M6/M7), Meilensteine neu nummeriert
- 2026-11-21: Depends on/Size wieder als eigene Bullets, Abhängigkeiten ohne Bereiche (baton-kompatibel)
- 2026-11-21: M1 Multi-Distro-Kern abgeschlossen
- 2026-11-21: M2 Tools über mise + `dot`-Befehl abgeschlossen (Container-Matrix prüft install → update → doctor)
- 2026-11-21: M3 Zed integrieren abgeschlossen (Zed-Config via Stow `zed-config`, `dot zed-template`, Distro-Paket auf Arch, Windows-Pfade und Container-Matrix aktualisiert)
- 2026-11-21: M4 Agent-Config integrieren abgeschlossen (`agents`-Modul, Claude Code, pi, optional Ollama, `dot update`/`dot doctor`, Container-Matrix prüft Agents und Idempotenz)
- 2026-11-21: M5 Einheitliches Theme: Terminal, Editoren, CLI abgeschlossen (`theme/tokens.toml`, Theme-Paritätstests, Zed/WezTerm/Neovim/tmux/Starship/fzf/bat/delta/lazygit/btop/yazi/Claude Code/pi, Container-Matrix prüft Theme-Links, `bat`-Cache und pi-Theme)
- 2026-11-21: M6 Keybinding-Vertrag + Hyprland-Desktop abgeschlossen (`manifests/keybindings.tsv` + Paritätstests, Stow-Paket `hypr/` mit Lua-Config für Hyprland >= 0.57, `desktop`- und `theme`-Modul, `dot doctor` und Container-Matrix prüfen Hyprland)
- 2026-11-21: M7 done (Native Windows 11 setup with bootstrap.ps1 and dot.ps1)
- 2026-11-21: M8 WSL2-Arch-Integration abgeschlossen (`wsl --install archlinux`, `windows/wsl-bootstrap.sh`, `.wslconfig` mit `networkingMode=mirrored`, WezTerm-Arch-Domain, Zed Remote-WSL, `dot.ps1 update`/`doctor` für WSL, Arch-Container-Check)
- 2026-11-21: M9 Ein-Befehl-Bootstrap + Zusatztools implementiert (Linux `curl | bash`, Windows `irm | iex`, zsh-Rückfrage, eza/yazi/tealdeer/just/lazydocker, Bootstrap-Containerprüfungen); frische CachyOS-VM-Abnahme siehe README, manuelle Freigabe offen.
- 2026-11-21: M10 Corne abgeschlossen (`corne`-Modul mit Vial + udev-Regel, Windows-Vial-Release in `%LOCALAPPDATA%\Vial` + `dot.ps1 update`/`doctor`, `corne_v4.vil` mit 6 Layern und Vertragsparität in `tests/test_corne_layout.py`, Doku in `docs/CORNE.md`, `README.md` und `windows/README.md`).
- 2026-11-21: M11 Doku + Cheatsheet abgeschlossen (README/`windows/README.md`/Config-READMEs aktualisiert, CHEATSHEET mit Hyprland = GlazeWM, `dot`, Zed + Agents, mise/CLI-Tools und Corne-Layern; `tests/test_keybindings.py` prüft alle WM-Bindings im CHEATSHEET gegen `manifests/keybindings.tsv`; frische-VM-Abnahme laut README-Checkliste manuell offen)
- 2026-11-21: Review-Nachbesserungen (gsettings-Fallback im theme-Modul, `-NoWsl` ohne WSL-Abfrage, konsolenbreiten-unabhängiger Pester-Test, manuelle Abnahme-Checkliste `docs/ACCEPTANCE.md`)
- 2026-11-27: Agent-Workflow v2 geplant (M12–M18, Entscheidungen #11–#15) nach Recherche von mattpocock/skills
- 2026-11-27: M12 Lokale `.agent/`-Ablage + Git-Sperre abgeschlossen (Skill `agent-workspace`, Pläne unter `.agent/`, `deny`-Regeln für git/gh/glab, `next-all` entfernt, `dot doctor` meldet fremde Skills)
- 2026-11-27: `next-all` nicht mehr ausgeliefert, lokale Kopie bleibt bei `dot install` erhalten
- 2026-11-27: M13 `/grill` mit Glossar und ADRs abgeschlossen (Skill `grill`, `plan-roadmap` fragt in Runden, `plan-commits`/`next` lesen das Glossar)
- 2026-11-27: M14 `/refine` + `/fix` abgeschlossen (Skills `refine` und `fix`, Prompt-Pfad als Eingabe für `plan-roadmap`/`plan-commits`, pi-Prompts, Doku)
- 2026-11-27: M15 `/inspect` auf zwei Achsen abgeschlossen (Skill `inspect` mit getrennten Achsen Standards/Spec, zwei frische Subagents in Claude Code, pi nacheinander, Bericht unter `.agent/reviews/`, `next` schlägt `/inspect` vor, `/review` in `/inspect` umbenannt; manuelle Abnahme `/inspect main` offen)
- 2026-11-27: M16 `/diagnose` + TDD-Leitlinie abgeschlossen (Skills `diagnose` im Fork und `tdd` als Referenz, `next`/`fix` arbeiten rot-grün-refactor, pi-Prompt, Doku; `/debug` in `/diagnose` umbenannt, Entscheidung #17; manuelle Abnahme `/diagnose` an eingebautem Fehler offen)
- 2026-11-27: M17 `/retro` + Kontextbudget sichtbar abgeschlossen (Skills `retro` im Fork und `writing-for-agents` als Referenz, Statusline mit Kontext %, Budget-Hinweise in `next`/`plan-commits`, Entscheidung #18; manuelle Abnahme offen: `/retro` nach M17 liefert Vorschläge mit Zielpfad, Statusline zeigt Kontext in %, pi-Footer-Kontext ungeprüft)
- 2026-11-27: M18 Workflow-Doku + Router abgeschlossen (Skill `flow`, README mit Überblick/`.agent/`-Layout/Lizenz, CHEATSHEET-Befehlstabelle, Tests leiten Skill-Liste aus `skills/` ab; manuelle Abnahme offen: `/flow "kleiner Bug im Login"` empfiehlt `/refine fix` -> `/fix` in Claude und pi)
- 2026-12-04: Editor-Parität Zed ↔ VS Code geplant (M19–M21, Entscheidungen #19–#23) nach `/grill`
- 2026-12-04: M19 VS Code-Basis umgesetzt (Stow-Paket `vscode-config/`, Installation Linux/Windows, Extensions ergänzen, Settings-Parität mit Zed-Paritätstest, `dot doctor`); bleibt `[ ]`, bis Windows-Pester im CI grün ist; Remote-WSL-Extensions unter Scope „Later“
- 2026-12-04: M20 Keybinding-Parität Zed ↔ VS Code umgesetzt (VSCodeVim-Leader und -Motions in `settings.json`, `keybindings.json` für Panes/Terminal/Tabs/Debug/Explorer, globale `tasks.json` mit Zed-Labels, Paritätstest `tests/test_vscode_keys.py` mit `GAPS`/`TASK_GAPS`, Kollisionsprüfung gegen `manifests/keybindings.tsv`, Windows-Kopie und `dot doctor` für alle drei Dateien, README und CHEATSHEET-Spalte „VS Code“); manuelle Abnahme offen: `<space> f f`, `<space> g g`, `<space> a c`, `ctrl-h/l`, `jk` in VS Code wie in Zed, Befehls-IDs ohne lokalen VS-Code-Check (`vscode-config/README.md`, Abschnitt „Offen“), Pester im Windows-CI; bleibt `[ ]`, bis M19 abgeschlossen ist und die manuelle Abnahme erfolgt ist
- 2026-12-04: M20-Nacharbeit: `<space> p r` öffnet zuletzt genutzte Projekte im aktuellen Fenster (`window.openFoldersInNewWindow: "off"`), `g w` springt per Extension jumpy2 (`jumpy2.toggle`, Normal + Visual) statt Paritätslücke; Paritätstest leitet VimControl-Akkorde an VSCodeVim; manuelle Abnahme beider Tasten offen; bleibt `[ ]`
- 2026-12-05: M21 Projektvorlagen für beide Editoren umgesetzt (`vscode-config/projects/<typ>/.vscode/{tasks,launch,settings}.json` mit Zed-Labels und Debug-Namen, `dot editor-template` schreibt `.zed/` und `.vscode/`, `dot zed-template` als Alias, Paritätstest `tests/test_vscode_projects.py`, Container-Matrix prüft Kopie und Idempotenz, README/CHEATSHEET); manuelle Abnahme offen: Debug-Konfigurationen und Tasks in echtem VS Code (`vscode-config/README.md`, Abschnitt „Offen“); bleibt `[~]`, bis M20 abgeschlossen ist
- 2026-12-05: `/next-all` wieder ausgeliefert (nur Claude Code: Claude-only-Skills im Renderer, Subagent je Schritt, Commits, `/inspect`, Push, Draft-PR; commit/push/`gh pr create` aus `deny` in die `allowed-tools` des Skills, Force-Push-Sperre an jeder Position), Entscheidung #24 löst #12 teilweise ab; manuelle Abnahme offen: `git commit` außerhalb des Skills fragt nach, Glob mitten im `deny`-Muster greift (`.agent/notes.md`)
- 2026-12-09: Agent-Workflow v3 geplant (M22–M25, Entscheidungen #25–#29) nach `/grill`: Gerüst-/Bestandstests, `/vet`, `next-all` mit `/vet` auch in pi, Codex als drittes Ziel
- 2026-12-09: M22 abgeschlossen: `tdd` trennt Gerüst- und Bestandstests mit vier Behaltekriterien, `next`/`fix`/`diagnose` löschen Gerüsttests vor dem Commit-Vorschlag und nennen sie im Bericht, Feld **Tests:** in `plan-commits` und `plan-roadmap`; manuelle Abnahme offen: `/next` an einem Beispielschritt
- 2026-12-09: M23 `/vet` umgesetzt (Skill `vet` mit Achsen Korrektheit/Spec/Security als frische Subagents, nur `critical`/`important` mit Fehlerszenario, Fix-Regeln aus #26, pi-Prompt, `next` §6 und `flow` schlagen `/vet` vor, README/CHEATSHEET); manuelle Abnahme offen: `/vet main` auf einem Branch mit eingebautem Bug, > 5 Befunde, Security-`critical`; bleibt `[~]`
- 2026-12-09: M24 `next-all` mit `/vet` umgesetzt (gerüsttestfrei je Schritt, `/vet <Base>` mit Fix-Commit, kein Push bei offenen Befunden, auch in pi mit Prompt und enger `AGENTS.md`-Ausnahme, README/CHEATSHEET/`flow`); manuelle Abnahme offen: `/next-all` end to end in Claude (Draft-PR) und pi (nur Commits), offener `/vet`-Befund ohne Push; bleibt `[~]`
- 2026-12-09: M25 Codex als drittes Agent-Ziel umgesetzt (`agents.py` rendert `~/.codex`/`$CODEX_HOME` nur wenn Codex vorhanden, `git.rules` nach #28, `install.ps1 -Only codex`, `dot update` ruft `codex update`, README/CHEATSHEET); manuelle Abnahme offen: `dot install --only agents --backup` gegen das echte `~/.codex` (Checksummen `config.toml`/`auth.json`), `$next`/`$vet` in Codex, `git push` abgelehnt, `git commit` fragt; Container-Matrix rot wegen veralteter Deny-Regel-Prüfung in `scripts/container-entry.sh:112` (vorbestehend, Codex-Block dort noch nicht belegt); Pester für `-Only codex` noch nicht ausgeführt (kein pwsh lokal), Windows-CI muss bestätigen; bleibt `[~]`
- 2026-12-09: M26 Agent-Workflow v4 abgeschlossen (Sync mit mattpocock/skills `1fffdf0`, `codebase-design`, `## Design` in Plänen, Fowler-Smell-Basis in `inspect`, `Ticket:` mit Commit-Footer, **Decisions:** im `next`-Bericht, Skill `pr` statt `next-all/PR-FORMAT.md`, Skill `wait-what`, README/CHEATSHEET/`flow`)
- 2026-12-09: M25 Nachtrag: Container-Prüfung vergleicht `~/.claude/settings.json` mit dem Repo statt veralteter Deny-Liste, Pester-Parsefehler (`r[''codex'']`) behoben; Windows-CI muss `-Only codex` bestätigen; M25 bleibt `[~]`
- 2026-12-11: M27 Agent-Workflow v5 umgesetzt (Entscheidungen #30–#32: `prove-it`, Feld **Proof:**, `next-all` prüft Belege selbst, `/vet` meldet unbewiesene Kriterien, `/verify-setup` mit lokalem `.agent/verify.md`, „Fertig heißt“ in allen drei Anweisungsdateien); manuelle Abnahme offen: `/next` mit Proof-Block, Tippfehler-Schritt, `/verify-setup` auf diesem Repo; bleibt `[~]`
- 2026-12-11: M27 Nachtrag (Entscheidung #33): `/verify-setup` deckt mehrere Repos (Stack) und Login pro Projekt im Gespräch ab (Fragerunde zu Auth-Mechanismus, Testnutzer, Variablennamen; Login-Zustand unter `.agent/verify/`); manuelle Abnahme offen: `/verify-setup` in einem Projekt mit mehreren Repos und Login
- 2026-12-11: M27 Nachtrag (Entscheidung #34): VM-Ziel für `/verify-setup` (`VM.md`, Hyper-V-Beispiel: Checkpoint, PowerShell Direct, `msiexec /qn /l*v`); manuelle Abnahme offen: `/verify-setup` an einem WiX-Installer auf einem Hyper-V-Host
