# VS Code-Setup (Basis)

VS Code als zweiter Editor neben Zed: Tokyo Night, Ioskeley Mono, VSCodeVim und dieselben Editor-Settings.
Zed (`zed-config/`) ist die Referenz. Tastenkürzel, Leader und Tasks folgen in M20/M21.

```
vscode-config/
├── .config/Code/User/settings.json   globale Settings (Stow, --no-folding)
├── extensions.txt                    Extension-IDs, sortiert; nur Ergänzen, nie Entfernen
├── .stow-local-ignore                README.md, extensions.txt und sich selbst nicht verlinken
└── README.md
```

## Installation

| System | Ablauf |
|---|---|
| Linux | `dot install` (Modul `apps`, Profil `desktop`) installiert VS Code (Arch AUR `visual-studio-code-bin`, Fedora `code` aus dem Microsoft-Repo; Debian und Profil `headless` ohne VS Code), Modul `dotfiles` verlinkt `~/.config/Code/User/settings.json` |
| Windows | `.\windows\dot.ps1 install` installiert `Microsoft.VisualStudioCode` per winget und **kopiert** `settings.json` nach `%APPDATA%\Code\User` |

Paketquellen: Auf Arch kommt VS Code bewusst aus dem AUR (`visual-studio-code-bin`, PKGBUILD lädt den
Microsoft-Build). Nur dieser Build hat den Microsoft-Marketplace und die proprietären Extensions aus der Liste
(`ms-dotnettools.csdevkit`, `ms-vscode-remote.remote-wsl`); `code` aus `extra` nutzt Open VSX, Flatpak sperrt
Terminal und Toolchains in die Sandbox (Entscheidung #19 in `docs/ROADMAP.md`). Auf Fedora importiert `apps` den Microsoft-Schlüssel nur, wenn sein
Fingerprint dem in `scripts/apps.sh` (`VSCODE_KEY_FPR`) hinterlegten Wert entspricht.

Fehlende Extensions aus `extensions.txt` ergänzen `dot install` und `dot update` (`code --list-extensions` gegen die Liste).
Sie laufen mit Benutzerrechten und werden unbeaufsichtigt installiert: neue IDs vor dem Eintragen prüfen
(Publisher, exakte Schreibweise im Marketplace).
Updates der Extensions macht VS Code selbst. `dot doctor` prüft Link bzw. Datei und fehlende Extensions.

`terminal.integrated.defaultProfile.linux` ist `zsh`, `.windows` ist `PowerShell`; deshalb ist die Datei auf beiden
Systemen identisch.

## Wichtig

- **Settings Sync bleibt aus.** Das Repo ist die einzige Quelle.
- **UI-Änderungen landen im Repo (Linux).** `settings.json` ist ein Symlink; Änderungen über die Settings-Oberfläche
  schreiben direkt in die Repo-Datei. Vor dem Commit mit `git diff vscode-config/` prüfen.
- **Windows:** Die Datei ist eine Kopie. Änderungen in VS Code wirft `dot.ps1 install` bzw. `update` nur mit `-Backup`
  gesichert weg; gewünschte Änderungen vorher ins Repo übernehmen.
- Git-Blame inline kommt von VS Code selbst (`git.blame.editorDecoration.enabled`), kein GitLens.

## Tastenbelegung: Aufbau

Ergebnis des M20-Spikes. Referenz ist `zed-config/.config/zed/keymap.json`; jede Zed-Taste wird entweder auf einen
VS-Code-Befehl gelegt, ist schon gleich belegt (`BUILTIN`) oder ist eine Paritätslücke mit Grund. Kein VS Code lokal:
Befehls-IDs und `when`-Klauseln stammen aus der Doku und sind bis zur manuellen Abnahme unbestätigt.

| Zed-Kontext | Ziel in VS Code | `when` |
|---|---|---|
| `Workspace` (`ctrl-p`, `ctrl-shift-p/e/g`, `` ctrl-` ``, F5/F6/F10/F11 …) | `BUILTIN`; nur `f4` → `keybindings.json` (Debug starten) | – |
| `Pane` (`ctrl-1..9`) | `keybindings.json`, `workbench.action.openEditorAtIndexN`, `ctrl-9` → `lastEditorInGroup` | – |
| Leader `VimControl && !menu` (`<space> …`) | `settings.json`: `vim.leader = <space>`, `vim.normalModeKeyBindingsNonRecursive` + `vim.visualModeKeyBindingsNonRecursive`; Tasks über `workbench.action.tasks.runTask` mit Label als `args` | Vim-intern |
| Leader `EmptyPane`, `ProjectPanel`, `OutlinePanel`, `SharedScreen` | Paritätslücke (siehe Mehrfach-Akkorde) | – |
| `VimControl && !menu` (`ctrl-hjkl`, `f9`, `g w`) | `keybindings.json`, `workbench.action.navigateLeft/Right/Up/Down`; `f9` = `BUILTIN`; `g w` (Helix-Sprung) offen, vorerst Paritätslücke | `editorTextFocus && vim.active && vim.mode != 'Insert'` |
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

User-`keybindings.json` hat Vorrang vor den Extension-Bindings von VSCodeVim; `vim.handleKeys` bleibt daher unverändert.

**Mehrfach-Akkorde:** Die VS-Code-Doku beschreibt nur Akkorde aus zwei Tastendrücken
([Keyboard shortcuts](https://code.visualstudio.com/docs/configure/keybindings)). `space f f` in `keybindings.json`
ist damit nicht belegt; Leader außerhalb des Editors (Explorer, leere Pane) bleibt Paritätslücke, bis ein manueller
Test mit „Developer: Toggle Keyboard Shortcuts Troubleshooting“ das Gegenteil zeigt.

**Claude Code (`<space> a c`):** `claude-vscode.sidebar.open` – einzige dokumentierte Befehls-ID zum Öffnen
([Claude Code in VS Code](https://code.claude.com/docs/en/vs-code), Abschnitt „VS Code commands and shortcuts“).
„Open in New Tab“ steht dort nur als Label (`ctrl+shift+esc`), ohne ID.

## Paritätslücken gegenüber Zed

Die vollständige Liste mit Begründung steht in `tests/test_vscode.py` (`GAPS`). Wichtigste Punkte:

- Kein Blur und keine Fenstertransparenz.
- Zed-Agent, Ollama und Edit Predictions bleiben Zed-only.
- Kein which-key-Popup; Leader-Tasten folgen in M20.
- Inline-Diagnosetext bräuchte Error Lens; Wellenlinien und Hover bleiben.
- Panel-Positionen (Outline, Debugger) sind in VS Code keine Settings.

## Offen

Ob Extensions bei Remote-WSL automatisch auf die WSL-Seite kommen, ist nicht verifiziert (`.agent/notes.md`).
Bis dahin in Windows/WSL manuell prüfen.
