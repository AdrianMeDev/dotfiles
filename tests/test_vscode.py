#!/usr/bin/env python3
"""Tests for vscode-config: settings parity with the Zed reference and the stow layout."""
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_theme import jsonc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
ZED = jsonc((REPO / 'zed-config/.config/zed/settings.json').read_text(encoding='utf-8'))
VSCODE_FILE = REPO / 'vscode-config/.config/Code/User/settings.json'
VSCODE = jsonc(VSCODE_FILE.read_text(encoding='utf-8'))

# Zed top-level setting -> VS Code settings that carry it (existence is tested, values below).
MAPPED = {
    'base_keymap': (), 'vim_mode': ('extensions.txt',), 'theme': ('workbench.colorTheme',),
    'buffer_font_size': ('editor.fontSize',), 'buffer_font_family': ('editor.fontFamily',),
    'relative_line_numbers': ('editor.lineNumbers',), 'cursor_blink': ('editor.cursorBlinking',),
    'vertical_scroll_margin': ('editor.cursorSurroundingLines',),
    'scroll_beyond_last_line': ('editor.scrollBeyondLastLine',),
    'show_whitespaces': ('editor.renderWhitespace',), 'preferred_line_length': ('editor.rulers',),
    'soft_wrap': ('editor.wordWrap',), 'restore_on_startup': ('window.restoreWindows',),
    'confirm_quit': ('window.confirmBeforeClose',), 'autosave': ('files.autoSave',),
    'format_on_save': ('editor.formatOnSave',),
    'ensure_final_newline_on_save': ('files.insertFinalNewline',),
    'remove_trailing_whitespace_on_save': ('files.trimTrailingWhitespace',),
    'vim': ('vim.useSystemClipboard', 'vim.smartcase', 'vim.highlightedyank.enable'),
    'tabs': ('workbench.editor.showIcons',), 'toolbar': ('breadcrumbs.enabled',),
    'inlay_hints': ('editor.inlayHints.enabled',),
    'project_panel': ('explorer.autoReveal', 'explorer.compactFolders'),
    'terminal': ('terminal.integrated.fontFamily', 'terminal.integrated.defaultProfile.linux'),
    'git': ('git.blame.editorDecoration.enabled',), 'file_scan_exclusions': ('files.exclude', 'search.exclude'),
    'telemetry': ('telemetry.telemetryLevel',), 'languages': ('[python]',),
    'lsp': ('basedpyright.analysis.typeCheckingMode', 'eslint.workingDirectories'),
}
# Parity gaps (Paritaetsluecke): Zed settings without a VS Code counterpart in this milestone.
GAPS = {
    'which_key': 'VS Code has no which-key popup (decision 19); leader keys: tests/test_vscode_keys.py.',
    'ui_font_size': 'VS Code has no UI font size setting.',
    'experimental.theme_overrides': 'VS Code cannot blur or make its window transparent.',
    'session': 'VS Code restores unsaved buffers through hot exit; no separate setting.',
    'tab_bar': 'No equivalent; tabs are always shown (workbench.editor.showTabs only).',
    'scrollbar': 'Scrollbar markers are fixed in VS Code.',
    'diagnostics': 'Inline diagnostic text needs an extension (Error Lens); squiggles and hover stay.',
    'outline_panel': 'VS Code outline lives in the explorer sidebar.',
    'auto_install_extensions': 'Replaced by vscode-config/extensions.txt (step 2).',
    'debugger': 'VS Code debug panel position is not a user setting.',
    'language_models': 'Ollama stays Zed-only (decision 23).',
    'agent': 'Zed agent and Ollama stay Zed-only (decision 23).',
    'agent_servers': 'Claude Code runs as VS Code extension; pi has no extension (decision 23).',
    'show_edit_predictions': 'Ghost text via Ollama stays Zed-only (decision 23).',
    'edit_predictions': 'Ghost text via Ollama stays Zed-only (decision 23).',
}
LANGUAGE_IDS = {
    'Python': 'python', 'TypeScript': 'typescript', 'TSX': 'typescriptreact', 'JavaScript': 'javascript',
    'HTML': 'html', 'CSS': 'css', 'SCSS': 'scss', 'JSON': 'json', 'JSONC': 'jsonc', 'YAML': 'yaml',
    'CSharp': 'csharp', 'Markdown': 'markdown',
}
PRETTIER = 'esbenp.prettier-vscode'


class VSCodeSettingsTests(unittest.TestCase):
    def test_every_zed_setting_is_mapped_or_a_documented_gap(self):
        unknown = set(ZED) - set(MAPPED) - set(GAPS)
        self.assertEqual(unknown, set(), 'new Zed setting without VS Code counterpart or gap entry')
        self.assertEqual(set(MAPPED) & set(GAPS), set())
        for reason in GAPS.values():
            self.assertTrue(reason.strip())

    def test_mapped_settings_exist(self):
        for zed_key, targets in MAPPED.items():
            for target in targets:
                if target.endswith('.txt'):
                    continue
                self.assertIn(target, VSCODE, f'{zed_key} -> {target}')

    def test_editor_basics(self):
        v = VSCODE
        self.assertEqual(v['editor.lineNumbers'], 'relative')
        self.assertEqual(v['editor.cursorBlinking'], 'solid')
        self.assertEqual(v['editor.cursorSurroundingLines'], ZED['vertical_scroll_margin'])
        self.assertEqual(v['editor.renderWhitespace'], 'selection')
        self.assertEqual(v['editor.rulers'], [ZED['preferred_line_length']])
        self.assertEqual(v['editor.wordWrap'], 'off')
        self.assertEqual(ZED['soft_wrap'], 'none')

    def test_saving(self):
        v = VSCODE
        self.assertEqual(ZED['autosave'], 'on_focus_change')
        self.assertEqual(v['files.autoSave'], 'onFocusChange')
        self.assertEqual(ZED['format_on_save'], 'on')
        self.assertIs(v['editor.formatOnSave'], True)
        self.assertIs(v['files.insertFinalNewline'], ZED['ensure_final_newline_on_save'])
        self.assertIs(v['files.trimTrailingWhitespace'], ZED['remove_trailing_whitespace_on_save'])

    def test_vim_basics(self):
        zed, v = ZED['vim'], VSCODE
        self.assertEqual(zed['use_system_clipboard'], 'always')
        self.assertIs(v['vim.useSystemClipboard'], True)
        self.assertIs(v['vim.smartcase'], zed['use_smartcase_find'])
        self.assertIs(v['vim.highlightedyank.enable'], zed['highlight_on_yank_duration'] > 0)
        self.assertEqual(v['vim.highlightedyank.duration'], zed['highlight_on_yank_duration'])
        self.assertIn('vim.leader', v, 'value: tests/test_vscode_keys.py')

    def test_excludes_match_zed_scan_exclusions(self):
        expected = {glob: True for glob in ZED['file_scan_exclusions']}
        self.assertEqual(VSCODE['files.exclude'], expected)
        self.assertEqual(VSCODE['search.exclude'], expected)

    def test_languages(self):
        for zed_name, language in ZED['languages'].items():
            block = VSCODE.get(f'[{LANGUAGE_IDS[zed_name]}]')
            self.assertIsNotNone(block, zed_name)
            if 'tab_size' in language:
                self.assertEqual(block['editor.tabSize'], language['tab_size'], zed_name)
            if language.get('prettier', {}).get('allowed'):
                self.assertEqual(block['editor.defaultFormatter'], PRETTIER, zed_name)
        for zed_name in ('HTML', 'CSS', 'SCSS', 'JavaScript', 'TypeScript', 'TSX'):
            self.assertEqual(VSCODE[f'[{LANGUAGE_IDS[zed_name]}]']['editor.defaultFormatter'], PRETTIER)
        python = VSCODE['[python]']
        self.assertEqual(python['editor.defaultFormatter'], 'charliermarsh.ruff')
        self.assertEqual(python['editor.codeActionsOnSave']['source.organizeImports.ruff'], 'explicit')
        self.assertEqual(VSCODE['[typescript]']['editor.codeActionsOnSave']['source.fixAll.eslint'], 'explicit')
        markdown = VSCODE['[markdown]']
        self.assertEqual(markdown['editor.wordWrap'], 'on')
        self.assertIs(markdown['editor.formatOnSave'], False)
        self.assertIs(markdown['files.trimTrailingWhitespace'], False)
        self.assertEqual(ZED['languages']['Markdown']['soft_wrap'], 'editor_width')

    def test_language_servers(self):
        self.assertEqual(VSCODE['basedpyright.analysis.typeCheckingMode'],
                         ZED['lsp']['basedpyright']['settings']['basedpyright.analysis']['typeCheckingMode'])
        self.assertEqual(VSCODE['python.languageServer'], 'None')
        self.assertEqual(VSCODE['eslint.workingDirectories'], [{'mode': 'auto'}])
        self.assertEqual(VSCODE['typescript.inlayHints.parameterNames.enabled'], 'literals')
        self.assertIs(VSCODE['typescript.inlayHints.functionLikeReturnTypes.enabled'], True)

    def test_terminal_and_git(self):
        self.assertEqual(ZED['terminal']['shell'], {'program': 'zsh'})
        self.assertEqual(VSCODE['terminal.integrated.defaultProfile.linux'], 'zsh')
        self.assertEqual(VSCODE['terminal.integrated.defaultProfile.windows'], 'PowerShell')
        self.assertIs(VSCODE['terminal.integrated.copyOnSelection'], ZED['terminal']['copy_on_select'])
        self.assertIs(VSCODE['git.blame.editorDecoration.enabled'], ZED['git']['inline_blame']['enabled'])
        self.assertEqual(VSCODE['telemetry.telemetryLevel'], 'off')

    def test_settings_sync_is_not_configured(self):
        self.assertFalse([k for k in VSCODE if k.startswith('settingsSync')])


class VSCodeLayoutTests(unittest.TestCase):
    def test_package_is_stowed_without_docs(self):
        self.assertIn('vscode-config', (REPO / 'manifests/stow.txt').read_text().split())
        ignore = (REPO / 'vscode-config/.stow-local-ignore').read_text().splitlines()
        for name in ('README.md', 'extensions.txt'):
            self.assertIn(rf'^/{name.replace(".", r"\.")}$', ignore)
        self.assertIn('^/projects(/|$)', ignore, 'project templates must not land in ~/projects')

    def test_extensions_are_sorted_unique_and_valid(self):
        ids = (REPO / 'vscode-config/extensions.txt').read_text(encoding='utf-8').splitlines()
        self.assertEqual(ids, sorted(ids))
        self.assertEqual(len(ids), len(set(ids)))
        for ext in ids:
            self.assertRegex(ext, r'^[a-z0-9][a-z0-9-]*\.[a-z0-9][a-z0-9.-]*$')
        for required in ('vscodevim.vim', 'enkia.tokyo-night'):
            self.assertIn(required, ids)

    def test_only_user_settings_are_linked(self):
        package = REPO / 'vscode-config'
        linked = sorted(p.relative_to(package) for p in package.rglob('*')
                        if p.is_file() and p.name not in ('.stow-local-ignore', 'README.md', 'extensions.txt')
                        and p.relative_to(package).parts[0] != 'projects')
        self.assertEqual(linked, [Path('.config/Code/User/keybindings.json'), Path('.config/Code/User/settings.json'),
                                  Path('.config/Code/User/tasks.json')])

    def test_user_file_lists_match_repo(self):
        # doctor, container check, Windows installer and tests each list the linked files; catch drift.
        expected = {p.name for p in (REPO / 'vscode-config/.config/Code/User').iterdir() if p.is_file()}
        sources = ('scripts/doctor.sh', 'scripts/container-entry.sh', 'windows/installer-core.ps1',
                   'windows/tests/dot.Tests.ps1', 'windows/tests/installer.Tests.ps1', 'tests/test_dot.py')
        for source in sources:
            lists = [set(re.findall(r'[\w.]+\.json', line))
                     for line in (REPO / source).read_text(encoding='utf-8').splitlines()
                     if 'settings.json' in line and 'keybindings.json' in line]
            with self.subTest(source=source):
                self.assertTrue(lists, 'no VS Code file list found')
                for found in lists:
                    self.assertEqual(found, expected)


if __name__ == '__main__':
    unittest.main()
