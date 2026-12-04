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

Fehlende Extensions aus `extensions.txt` ergänzen `dot install` und `dot update` (`code --list-extensions` gegen die Liste).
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
