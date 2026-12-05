# VS Code-Setup

VS Code als zweiter Editor neben Zed: Tokyo Night, Ioskeley Mono, VSCodeVim, dieselben Editor-Settings, dieselben
Tasten (Leader, `ctrl-hjkl`, Tabs, Debug, Explorer, `jk`) und dieselben globalen Tasks.
Zed (`zed-config/`) ist die Referenz. Projektvorlagen (`dev: …`-Tasks, Debug-Konfigurationen) kopiert
`dot editor-template` (siehe [Projektvorlagen](#projektvorlagen)).

```
vscode-config/
├── .config/Code/User/settings.json   globale Settings und VSCodeVim-Tasten (Stow, --no-folding)
├── .config/Code/User/keybindings.json Tasten außerhalb von VSCodeVim (Panes, Terminal, Tabs, Debug, Explorer)
├── .config/Code/User/tasks.json      globale Tasks mit denselben Labels wie Zed
├── extensions.txt                    Extension-IDs, sortiert; nur Ergänzen, nie Entfernen
├── projects/<typ>/.vscode/           Projektvorlagen angular, django, dotnet: tasks.json, launch.json, settings.json
├── .stow-local-ignore                README.md, extensions.txt, projects/ und sich selbst nicht verlinken
└── README.md
```

## Installation

| System | Ablauf |
|---|---|
| Linux | `dot install` (Modul `apps`, Profil `desktop`) installiert VS Code (Arch AUR `visual-studio-code-bin`, Fedora `code` aus dem Microsoft-Repo; Debian und Profil `headless` ohne VS Code), Modul `dotfiles` verlinkt `settings.json`, `keybindings.json` und `tasks.json` nach `~/.config/Code/User/` |
| Windows | `.\windows\dot.ps1 install` installiert `Microsoft.VisualStudioCode` per winget und **kopiert** `settings.json`, `keybindings.json` und `tasks.json` nach `%APPDATA%\Code\User` |

Paketquellen: Auf Arch kommt VS Code bewusst aus dem AUR (`visual-studio-code-bin`, PKGBUILD lädt den
Microsoft-Build). Nur dieser Build hat den Microsoft-Marketplace und die proprietären Extensions aus der Liste
(`ms-dotnettools.csdevkit`, `ms-vscode-remote.remote-wsl`); `code` aus `extra` nutzt Open VSX, Flatpak sperrt
Terminal und Toolchains in die Sandbox (Entscheidung #19 in `docs/ROADMAP.md`). Auf Fedora importiert `apps` den Microsoft-Schlüssel nur, wenn sein
Fingerprint dem in `scripts/apps.sh` (`VSCODE_KEY_FPR`) hinterlegten Wert entspricht.

Fehlende Extensions aus `extensions.txt` ergänzen `dot install` und `dot update` (`code --list-extensions` gegen die Liste).
Sie laufen mit Benutzerrechten und werden unbeaufsichtigt installiert: neue IDs vor dem Eintragen prüfen
(Publisher, exakte Schreibweise im Marketplace).
Updates der Extensions macht VS Code selbst. `dot doctor` prüft die drei Links bzw. Dateien und fehlende Extensions.

`terminal.integrated.defaultProfile.linux` ist `zsh`, `.windows` ist `PowerShell`; deshalb sind die Dateien auf beiden
Systemen identisch.

## Wichtig

- **Settings Sync bleibt aus.** Das Repo ist die einzige Quelle.
- **UI-Änderungen landen im Repo (Linux).** `settings.json`, `keybindings.json` und `tasks.json` sind Symlinks;
  Änderungen über die Settings- oder Tastenkürzel-Oberfläche schreiben direkt in die Repo-Datei. Vor dem Commit mit
  `git diff vscode-config/` prüfen.
- **Windows:** Die Dateien sind Kopien. Änderungen in VS Code wirft `dot.ps1 install` bzw. `update` nur mit `-Backup`
  gesichert weg; gewünschte Änderungen vorher ins Repo übernehmen.
- Git-Blame inline kommt von VS Code selbst (`git.blame.editorDecoration.enabled`), kein GitLens.

## Tastenbelegung

Gleiche Taste, gleiche Aktion wie in Zed. Die Kürzel stehen mit Spalte „VS Code“ im [`CHEATSHEET.md`](../CHEATSHEET.md#zed);
nicht dort aufgeführt, aber ebenfalls gleich:

| Taste | Kontext | Aktion |
|---|---|---|
| `j k` | Insert | zurück in den Normal-Modus |
| `-` | Normal | aktuelle Datei im Explorer zeigen |
| `J` / `K` | Visual | Zeilen nach unten / oben verschieben |
| `Space d l` | Normal | Logpoint setzen |
| `Ctrl+Shift+h/j/k/l` / `Alt+z` | Terminal | Fokus zwischen Panes / Panel maximieren |
| `a` / `A` / `r` / `d` | Explorer | neue Datei / neuer Ordner / umbenennen / löschen |
| `x` / `y` / `p` / `/` / `q` | Explorer | ausschneiden / kopieren / einfügen / im Ordner suchen / Seitenleiste zu |
| `F4` | überall | Debug starten (VS-Code-Default „nächstes Suchergebnis“ entfällt) |

**Paritätstest:** `tests/test_vscode_keys.py` liest das Zed-Keymap und prüft jede Taste aller Zed-Kontexte gegen
`settings.json` (VSCodeVim) und `keybindings.json`: Zed-Aktion → VS-Code-Befehl (`ACTIONS`), schon gleich belegt
(`BUILTIN_KEYS`) oder Paritätslücke mit Grund (`GAPS`). Eine neue Zed-Taste ohne Gegenstück, ein neuer Zed-Kontext oder
ein Task-Label, das es in Zed nicht gibt, lässt den Test fehlschlagen. Neue Taste in Zed → dort eintragen, dann hier.

### Aufbau

Ergebnis des M20-Spikes. Kein VS Code lokal: Befehls-IDs und `when`-Klauseln stammen aus der Doku bzw. den
`package.json` der Extensions und sind bis zur manuellen Abnahme unbestätigt (siehe [Offen](#offen)).

| Zed-Kontext | Ziel in VS Code | `when` |
|---|---|---|
| `Workspace` (`ctrl-p`, `ctrl-shift-p/e/g`, `` ctrl-` ``, F5/F6/F10/F11 …) | `BUILTIN`; nur `f4` → `keybindings.json` (Debug starten) | – |
| `Pane` (`ctrl-1..9`) | `keybindings.json`, `workbench.action.openEditorAtIndexN`, `ctrl-9` → `lastEditorInGroup` | – |
| Leader `VimControl && !menu` (`<space> …`) | `settings.json`: `vim.leader = <space>`, `vim.normalModeKeyBindingsNonRecursive` + `vim.visualModeKeyBindingsNonRecursive`; Tasks über `workbench.action.tasks.runTask` mit Label als `args` | Vim-intern |
| Leader `EmptyPane`, `ProjectPanel`, `OutlinePanel`, `SharedScreen` | Paritätslücke (siehe Mehrfach-Akkorde) | – |
| `VimControl && !menu` (`ctrl-hjkl`, `f9`) | `keybindings.json`, `workbench.action.navigateLeft/Right/Up/Down`; `f9` = `BUILTIN` | `editorTextFocus && vim.active && vim.mode != 'Insert'` |
| `VimControl && !menu`, Akkorde (`g w`) | `settings.json`, `vim.normalModeKeyBindingsNonRecursive` + `vim.visualModeKeyBindingsNonRecursive`; `g w` → `jumpy2.toggle` (Extension jumpy2, ersetzt den Helix-Sprung) | Vim-intern |
| `vim_mode == normal` (`shift-h/l`, `-`) | `settings.json`, `vim.normalModeKeyBindingsNonRecursive` | Vim-intern |
| `vim_mode == visual` (`shift-j/k`, `shift-s`) | `settings.json`, `vim.visualModeKeyBindingsNonRecursive`; `shift-s` = `BUILTIN` (`vim.surround`) | Vim-intern |
| `vim_mode == insert` (`j k`) | `settings.json`, `vim.insertModeKeyBindings` → `<Esc>` | Vim-intern |
| `Terminal` (`ctrl-alt-hjkl`, `ctrl-shift-hjkl`, `alt-z`) | `keybindings.json`, `navigate*` bzw. `workbench.action.toggleMaximizedPanel`; die Befehle zusätzlich in `terminal.integrated.commandsToSkipShell` | `terminalFocus` |
| `ProjectPanel \|\| OutlinePanel \|\| GitPanel` (`ctrl-hjkl`) | `keybindings.json`, `navigate*` | `sideBarFocus && !inputFocus` |
| `ProjectPanel && not_editing` (`a`, `r`, `d`, `x`, `y`, `p`, `/`, `q` …) | `keybindings.json`, `explorer.*`/`filesExplorer.*`/`renameFile`/`deleteFile` | `filesExplorerFocus && !inputFocus` |
| `edit_prediction`, `alt-\`, `ctrl-shift-a`, Leader `a a/n/p/m/i/s/t` | Paritätslücke (Entscheidung #23) | – |

**Überschriebene VS-Code-Defaults (Linux):**

- `ctrl+h` (Ersetzen), `ctrl+l` (Zeile markieren) und das Akkord-Präfix `ctrl+k` – nur im Editor im Vim-Normal-/Visual-Modus
  und in der Seitenleiste. Dort sind `ctrl+k …`-Akkorde (z. B. `ctrl+k ctrl+s`) nicht mehr erreichbar; im Insert-Modus,
  im Terminal und über die Befehlspalette bleiben sie.
- `ctrl+1..3` (Editorgruppe fokussieren) → Tab per Nummer, wie in Zed.
- `f4` (nächstes Suchergebnis) → Debug starten.
- `alt+z` (Zeilenumbruch) – nur bei Terminal-Fokus.
- Terminal: `ctrl+shift+h/j/k/l` (Ersetzen in Dateien, Suchdetails, Zeile löschen, alle Vorkommen) – nur bei Terminal-Fokus.
- Explorer: Einzelbuchstaben ersetzen dort die Tippen-zum-Springen-Suche.
- VSCodeVim: `-` (Zeile hoch), visuelles `J` (Zeilen verbinden) und `K` – wie in Zed.
- `window.openFoldersInNewWindow: off` – `Space p r` und `code PFAD` öffnen Ordner im aktuellen Fenster statt in einem neuen,
  wie Zed (`create_new_window: false`).

User-`keybindings.json` hat Vorrang vor den Extension-Bindings von VSCodeVim; `vim.handleKeys` bleibt daher unverändert.

**Mehrfach-Akkorde:** Die VS-Code-Doku beschreibt nur Akkorde aus zwei Tastendrücken
([Keyboard shortcuts](https://code.visualstudio.com/docs/configure/keybindings)). `space f f` in `keybindings.json`
ist damit nicht belegt; Leader außerhalb des Editors (Explorer, leere Pane) bleibt Paritätslücke, bis ein manueller
Test mit „Developer: Toggle Keyboard Shortcuts Troubleshooting“ das Gegenteil zeigt.

**Claude Code (`<space> a c`):** `claude-vscode.sidebar.open` – einzige dokumentierte Befehls-ID zum Öffnen
([Claude Code in VS Code](https://code.claude.com/docs/en/vs-code), Abschnitt „VS Code commands and shortcuts“).
„Open in New Tab“ steht dort nur als Label (`ctrl+shift+esc`), ohne ID.

## Projektvorlagen

`dot editor-template angular|django|dotnet PFAD` (Alias `dot zed-template`, optional `--dry-run`/`--backup`) kopiert
`zed-config/projects/<typ>/.zed/` und `vscode-config/projects/<typ>/.vscode/` ins Projekt. Weicht eine Zieldatei in
einem der beiden Ordner ab, wird ohne `--backup` nichts geschrieben; ein zweiter Lauf meldet „bereits aktuell“.

| Datei | Inhalt |
|---|---|
| `tasks.json` | alle Tasks der Zed-Projektvorlage mit denselben Labels (`dev: run/build/test/lint/format` für `Space r r/b/t/l/f`) |
| `launch.json` | Debug-Konfigurationen mit den Namen aus Zeds `debug.json`; Zed `build: "dev: build"` → `preLaunchTask` |
| `settings.json` | Projekteinstellungen, soweit VS Code sie kennt (Ausschlüsse, ESLint-Fix, Django-Templates, basedpyright, C#) |

**Paritätstest:** `tests/test_vscode_projects.py` prüft je Vorlage Task-Labels und Befehle (nach Variablen-Mapping
`$ZED_WORKTREE_ROOT` → `${workspaceFolder}`, `$ZED_FILE` → `${file}` …), Debug-Namen, `request` und `preLaunchTask`
gegen die Zed-Projektvorlage. Ein neuer Zed-Task oder eine neue Debug-Konfiguration ohne Gegenstück lässt ihn fehlschlagen.

**Abweichungen zu Zed:**

- `${ZED_SELECTED_TEXT:default}` → `${selectedText}` ohne Default: ohne Auswahl ist das Argument leer
  (z. B. `dotnet test --filter ""`, `ng generate component ""`).
- `hide: "on_success"` hat kein Gegenstück und entfällt; das Task-Terminal bleibt offen.
- `dev: run` und `ng: Tests (watch)` laufen als `isBackground`-Tasks ohne Problem-Matcher.
- `.NET: Konsolen-App starten (Debug)` nutzt `console: integratedTerminal` (für stdin), Zed hat dafür keine Option.
- Platzhalter wie in Zed: in der .NET-Vorlage `ANPASSEN` (Startprojekt, Target-Framework) ersetzen.

## Paritätslücken gegenüber Zed

Eine Paritätslücke bleibt in VS Code frei, statt mit einer Ersatzaktion belegt zu werden. Die vollständigen Listen mit
Begründung stehen in den Tests: Settings in `tests/test_vscode.py` (`GAPS`), Tasten und Tasks in
`tests/test_vscode_keys.py` (`GAPS`, `TASK_GAPS`).

**Settings:**

- Kein Blur und keine Fenstertransparenz.
- Kein which-key-Popup.
- Inline-Diagnosetext bräuchte Error Lens; Wellenlinien und Hover bleiben.
- Panel-Positionen (Outline, Debugger) sind in VS Code keine Settings.

**Tasten:**

| Zed-Taste | Aktion | Grund |
|---|---|---|
| `Space a a/n/m/i/s/t`, `Ctrl-Shift-A`, `Alt-\`, `Ctrl+Alt+l/j`, `Alt-w` | Zed-Agent, Edit Predictions | bleiben Zed-only (Entscheidung #23) |
| `Space a p` | pi als Agent-Thread (ACP) | keine pi-Extension; `Space a P` startet pi im Terminal |
| `Space p d` | Debug-Tasks öffnen | VS Code hat keine User-`launch.json`; globale Launch-Konfigurationen liegen in `settings.json` |
| `Space c h` | Inlay-Hints umschalten | kein Befehl, nur das Setting `editor.inlayHints.enabled` |
| `Space c l` | LSP neu starten | kein generischer Befehl, jede Sprach-Extension hat einen eigenen |
| `Space g B` | Blame der ganzen Datei | eingebautes Git kann das nicht (Inline-Blame bleibt auf `Space g b`), kein GitLens |
| `Space g C` | Commit-Editor | VS Code committet aus dem Eingabefeld der Quellcodeverwaltung |
| `Space g s` | Stage umschalten | nur getrennt Stage/Unstage, kein Umschalten |
| `Space g h` | Hunks im Editor zeigen | Hunks nur als Peek über nächste/vorige Änderung |
| `Space d r` | Debug neu ausführen | kein eigener Befehl; Start nutzt die zuletzt gewählte Konfiguration |
| `Shift-D` (Explorer) | Datei duplizieren | der Explorer hat keinen Befehl dafür |
| Leader im Explorer, in leerer Pane, Outline | alle `Space …`-Tasten | VS-Code-Akkorde haben höchstens zwei Tastendrücke |

**Tasks:** `Ollama: Modelle anzeigen` fehlt in `tasks.json` (Ollama bleibt Zed-only, Entscheidung #23).

**Abweichungen ohne Lücke:** `Space a c` öffnet die Seitenleiste der Claude-Code-Extension statt eines ACP-Threads;
`Space r n` führt den Test am Cursor aus (Zed: nächster Task); `Space c v` wählt nur den Python-Interpreter.
`Ctrl-1..9` bei Terminal-Fokus geht an die Shell (nicht in `terminal.integrated.commandsToSkipShell`), in Zed wechselt es den Tab.

## Offen

Manuelle Abnahme in VS Code steht aus (kein VS Code lokal, Details in `.agent/notes.md`):

- Gleiches Verhalten wie in Zed: `Space f f`, `Space g g`, `Space a c`, `Ctrl-h/l`, `j k`.
- Einzelnes `Ctrl+k` im Editor bzw. in der Seitenleiste schlägt das Akkord-Präfix `Ctrl+k …`.
- Befehls-IDs ohne lokalen Check, z. B. `workbench.action.remote.showMenu`, `git.viewChanges`,
  `git.revertSelectedRanges`, `filesExplorer.findInFolder`, `claude-vscode.sidebar.open`.
- Explorer-Einzeltasten greifen nicht im Umbenennen- bzw. Filterfeld.
- User-Tasks laufen in Remote-WSL-Fenstern auf der WSL-Seite; `type: shell` findet `claude.cmd` unter Windows.
- Ob Extensions bei Remote-WSL automatisch auf die WSL-Seite kommen.
- `Space p r`, Projekt wählen, Enter: öffnet im aktuellen Fenster (kein neues Fenster).
- `g w` (Normal und Visual) zeigt jumpy2-Labels, Label tippen springt zum Wort; `jumpy2.toggle` ungeprüft.
- Projektvorlagen: jede Debug-Konfiguration aus `launch.json` startet (Chrome-Attach unter WSL, `debugpy` mit
  Django, `coreclr`); Django-Tasks finden das venv-`python`; Projekt-`files.exclude` ergänzt die globalen Ausschlüsse.
