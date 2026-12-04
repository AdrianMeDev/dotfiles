#!/usr/bin/env python3
"""Key parity: every key of the Zed keymap (reference) does the same in VS Code or is a documented gap."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_keybindings import REPO, VSCODE_KEYBINDINGS, ZED_KEYMAP, jsonc, normalize_zed_combo  # noqa: E402

VSCODE_SETTINGS = REPO / 'vscode-config/.config/Code/User/settings.json'
VSCODE_TASKS = REPO / 'vscode-config/.config/Code/User/tasks.json'
ZED_TASKS = REPO / 'zed-config/.config/zed/tasks.json'
VSCODE_PROJECT_TASKS = sorted((REPO / 'vscode-config/projects').glob('*/.vscode/tasks.json'))

# Zed context -> VSCodeVim modes that carry its keys. Leader keys in panels and empty panes are gaps
# (VS Code chords have at most two key presses, see vscode-config/README.md); they follow in keybindings.json.
LEADER_CONTEXT = ('(VimControl && !menu) || EmptyPane || SharedScreen || (ProjectPanel && not_editing) '
                  '|| (OutlinePanel && not_editing)')
VIM_CONTEXTS = {
    LEADER_CONTEXT: ('normal', 'visual'),
    'Editor && vim_mode == normal && !menu': ('normal',),
    'Editor && vim_mode == visual && !menu': ('visual',),
    'Editor && vim_mode == insert && !menu': ('insert',),
}
# Zed context -> VSCodeVim modes for its multi-key chords (`g w`); keybindings.json cannot hold them.
VIM_CHORD_CONTEXTS = {
    'VimControl && !menu': ('normal', 'visual'),
}
# Zed context -> `when` clause of its keys in keybindings.json (None = global). Single key presses only;
# chords of a context in VIM_CHORD_CONTEXTS go to VSCodeVim instead.
VIM_NORMAL_VISUAL = "editorTextFocus && vim.active && vim.mode != 'Insert'"
KEY_CONTEXTS = {
    'Workspace': None,
    'Pane': None,
    'VimControl && !menu': VIM_NORMAL_VISUAL,
    'Terminal': 'terminalFocus',
    'ProjectPanel || OutlinePanel || GitPanel': 'sideBarFocus && !inputFocus',
    'ProjectPanel && not_editing': 'filesExplorerFocus && !inputFocus',
    # Ghost-text keys are all gaps (decision 23).
    'Editor && (edit_prediction || (edit_prediction && (showing_completions || in_leading_whitespace)))': None,
}
VIM_SETTINGS = {
    'normal': 'vim.normalModeKeyBindingsNonRecursive',
    'visual': 'vim.visualModeKeyBindingsNonRecursive',
    'insert': 'vim.insertModeKeyBindings',
}
TASK_SPAWN = 'task::Spawn'
RUN_TASK = 'workbench.action.tasks.runTask'
# VS Code or VSCodeVim already binds the key to the same action; nothing to configure.
BUILTIN = 'BUILTIN'

# (Zed context, key) that VS Code already binds to the same action by default (Linux).
BUILTIN_KEYS = {
    ('Workspace', 'ctrl-p'), ('Workspace', 'ctrl-shift-p'), ('Workspace', 'ctrl-`'),
    ('Workspace', 'ctrl-shift-e'), ('Workspace', 'ctrl-shift-g'),
    ('Workspace', 'f5'), ('Workspace', 'shift-f5'), ('Workspace', 'ctrl-shift-f5'), ('Workspace', 'f6'),
    ('Workspace', 'f10'), ('Workspace', 'f11'), ('Workspace', 'shift-f11'),
    ('VimControl && !menu', 'f9'),
}

# Zed action -> VS Code commands (or VSCodeVim `after` keys) in order. `task::Spawn <label>` maps to
# `workbench.action.tasks.runTask <label>` automatically, so labels stay identical to Zed.
ACTIONS = {
    # f – find
    'file_finder::Toggle': ('workbench.action.quickOpen',),
    'pane::DeploySearch': ('workbench.action.findInFiles',),
    'tab_switcher::Toggle': ('workbench.action.showEditorsInActiveGroup',),
    'outline::Toggle': ('workbench.action.gotoSymbol',),
    'project_symbols::Toggle': ('workbench.action.showAllSymbols',),
    'command_palette::Toggle': ('workbench.action.showCommands',),
    'theme_selector::Toggle': ('workbench.action.selectTheme',),
    # p – projects and configuration
    'projects::OpenRecent {"create_new_window":false}': ('workbench.action.openRecent',),
    'projects::OpenRemote': ('workbench.action.remote.showMenu',),
    'zed::OpenSettings': ('workbench.action.openSettingsJson',),
    'zed::OpenKeymap': ('workbench.action.openGlobalKeybindingsFile',),
    'zed::OpenTasks': ('workbench.action.tasks.openUserTasks',),
    # panels
    'project_panel::ToggleFocus': ('workbench.view.explorer',),
    'pane::RevealInProjectPanel': ('workbench.files.action.showActiveFileInExplorer',),
    'outline_panel::ToggleFocus': ('outline.focus',),
    'pane::CloseActiveItem': ('workbench.action.closeActiveEditor',),
    'pane::CloseOtherItems': ('workbench.action.closeOtherEditors',),
    # w – windows, splits, docks
    'pane::SplitRight': ('workbench.action.splitEditorRight',),
    'pane::SplitDown': ('workbench.action.splitEditorDown',),
    'workspace::ToggleZoom': ('workbench.action.toggleMaximizeEditorGroup',),
    'workspace::ToggleCenteredLayout': ('workbench.action.toggleCenteredLayout',),
    'workspace::CloseAllDocks': ('workbench.action.closeSidebar', 'workbench.action.closePanel',
                                 'workbench.action.closeAuxiliaryBar'),
    'workspace::ToggleLeftDock': ('workbench.action.toggleSidebarVisibility',),
    'workspace::ToggleRightDock': ('workbench.action.toggleAuxiliaryBar',),
    'workspace::ToggleBottomDock': ('workbench.action.togglePanel',),
    'zed::ToggleFullScreen': ('workbench.action.toggleFullScreen',),
    # c – code / LSP
    'editor::ToggleCodeActions': ('editor.action.quickFix',),
    'editor::Rename': ('editor.action.rename',),
    'editor::Format': ('editor.action.formatDocument',),
    'diagnostics::Deploy': ('workbench.actions.view.problems',),
    'editor::GoToImplementation': ('editor.action.goToImplementation',),
    'editor::GoToTypeDefinition': ('editor.action.goToTypeDefinition',),
    'editor::FindAllReferences': ('references-view.findReferences',),
    'toolchain::Select': ('python.setInterpreter',),
    # g – git
    'git_panel::ToggleFocus': ('workbench.view.scm',),
    'editor::ToggleGitBlameInline': ('git.blame.toggleEditorDecoration',),
    'git::Diff': ('git.viewChanges',),
    'git::Commit': ('git.commit',),
    'git::Push': ('git.push',),
    'git::Pull': ('git.pull',),
    'git::Fetch': ('git.fetch',),
    'git::Restore': ('git.revertSelectedRanges',),
    'git::Branch': ('git.checkout',),
    # r – run / tasks
    TASK_SPAWN: (RUN_TASK,),
    'task::Rerun {"reevaluate_context":true}': ('workbench.action.tasks.reRunTask',),
    'editor::SpawnNearestTask': ('testing.runAtCursor',),
    # t – terminal
    'terminal_panel::ToggleFocus': ('workbench.action.terminal.toggleTerminal',),
    'workspace::NewTerminal': ('workbench.action.terminal.new',),
    # d – debug
    'debugger::Start': ('workbench.action.debug.start',),
    'editor::ToggleBreakpoint': ('editor.debug.action.toggleBreakpoint',),
    'editor::EditLogBreakpoint': ('editor.debug.action.addLogPoint',),
    'debugger::Continue': ('workbench.action.debug.continue',),
    'debugger::StepOver': ('workbench.action.debug.stepOver',),
    'debugger::StepInto': ('workbench.action.debug.stepInto',),
    'debugger::StepOut': ('workbench.action.debug.stepOut',),
    'debugger::Pause': ('workbench.action.debug.pause',),
    'debugger::Stop': ('workbench.action.debug.stop',),
    'debugger::Restart': ('workbench.action.debug.restart',),
    'debugger::FocusVariables': ('workbench.debug.variablesView.focus',),
    'debugger::FocusConsole': ('workbench.debug.action.focusRepl',),
    'debug_panel::ToggleFocus': ('workbench.view.debug',),
    # a – AI (decision 23)
    'agent::NewExternalAgentThread {"agent":{"custom":{"name":"claude-acp"}}}': ('claude-vscode.sidebar.open',),
    # m – markdown
    'markdown::OpenPreviewToTheSide': ('markdown.showPreviewToSide',),
    # Jump to a visible word (jumpy2 extension)
    'vim::HelixJumpToWord': ('jumpy2.toggle',),
    # Vim normal / visual / insert
    'pane::ActivatePreviousItem': ('workbench.action.previousEditorInGroup',),
    'pane::ActivateNextItem': ('workbench.action.nextEditorInGroup',),
    'editor::MoveLineDown': ('editor.action.moveLinesDownAction',),
    'editor::MoveLineUp': ('editor.action.moveLinesUpAction',),
    'vim::PushAddSurrounds': BUILTIN,
    'vim::NormalBefore': ('<Esc>',),
    # Tabs, panes, panels
    **{f'pane::ActivateItem {n}': (f'workbench.action.openEditorAtIndex{n + 1}',) for n in range(8)},
    'pane::ActivateLastItem': ('workbench.action.lastEditorInGroup',),
    'workspace::ActivatePaneLeft': ('workbench.action.navigateLeft',),
    'workspace::ActivatePaneRight': ('workbench.action.navigateRight',),
    'workspace::ActivatePaneUp': ('workbench.action.navigateUp',),
    'workspace::ActivatePaneDown': ('workbench.action.navigateDown',),
    # Explorer (netrw-like)
    'project_panel::NewFile': ('explorer.newFile',),
    'project_panel::NewDirectory': ('explorer.newFolder',),
    'project_panel::Rename': ('renameFile',),
    'project_panel::Delete {"skip_prompt":false}': ('deleteFile',),
    'project_panel::Cut': ('filesExplorer.cut',),
    'project_panel::Copy': ('filesExplorer.copy',),
    'project_panel::Paste': ('filesExplorer.paste',),
    'project_panel::NewSearchInDirectory': ('filesExplorer.findInFolder',),
}
# The same Zed action needs another command in this context.
CONTEXT_ACTIONS = {
    ('Terminal', 'workspace::ToggleZoom'): ('workbench.action.toggleMaximizedPanel',),
}

# Parity gaps (Paritaetsluecke): Zed actions whose key stays free in VS Code, with the reason.
ZED_ONLY_AI = 'Zed agent, Ollama and edit predictions stay Zed-only (decision 23).'
GAPS = {
    'zed::OpenDebugTasks': 'VS Code has no user-level launch.json; global launch configs live in settings.json.',
    'editor::ToggleInlayHints': 'VS Code has no command to toggle inlay hints, only editor.inlayHints.enabled.',
    'editor::RestartLanguageServer': 'VS Code has no generic restart; each language extension has its own.',
    'git::Blame': 'Built-in Git has no full-file blame view (inline blame stays on `space g b`), no GitLens.',
    'git::ExpandCommitEditor': 'VS Code commits from the SCM input box; no separate commit editor command.',
    'git::ToggleStaged': 'Built-in Git can stage or unstage, but has no toggle.',
    'editor::ToggleSelectedDiffHunks': 'VS Code shows hunks only as peek via next/previous change, not in place.',
    'debugger::Rerun': 'VS Code has no separate rerun; Start runs the last selected configuration.',
    'agent::ToggleFocus': ZED_ONLY_AI,
    'agent::NewThread': ZED_ONLY_AI,
    'agent::ToggleModelSelector': ZED_ONLY_AI,
    'assistant::InlineAssist': ZED_ONLY_AI,
    'agent::AddSelectionToThread': ZED_ONLY_AI,
    'editor::ToggleEditPrediction': ZED_ONLY_AI,
    'editor::ShowEditPrediction': ZED_ONLY_AI,
    'agent::NewExternalAgentThread {"agent":{"custom":{"name":"pi-acp"}}}':
        'pi has no VS Code extension; `space a P` starts it in the terminal (decision 23).',
    'editor::AcceptEditPrediction': ZED_ONLY_AI,
    'editor::AcceptNextWordEditPrediction': ZED_ONLY_AI,
    'editor::AcceptNextLineEditPrediction': ZED_ONLY_AI,
    'project_panel::Duplicate': 'The VS Code explorer has no duplicate command.',
}

# Global Zed tasks without a VS Code user task, with the reason.
TASK_GAPS = {
    'Ollama: Modelle anzeigen': 'Ollama features stay Zed-only (decision 23).',
}


def action_id(action):
    """Return a stable text id for a Zed action (`name` or `name <args as compact JSON>`)."""
    if isinstance(action, str):
        return action
    name, args = action
    if name == TASK_SPAWN:
        return f'{TASK_SPAWN} {args["task_name"]}'
    return f'{name} {json.dumps(args, sort_keys=True, separators=(",", ":"))}'


def expected(action, context=None):
    """Return the VS Code target tuple, BUILTIN, None for a gap, or raise KeyError when unmapped."""
    ident = action_id(action)
    if (context, ident) in CONTEXT_ACTIONS:
        return CONTEXT_ACTIONS[context, ident]
    if ident in GAPS:
        return None
    if ident.startswith(f'{TASK_SPAWN} '):
        return (f'{RUN_TASK} {ident.removeprefix(f"{TASK_SPAWN} ")}',)
    return ACTIONS[ident]


def vim_keys(chord):
    """Translate a Zed key sequence to a VSCodeVim `before` tuple (leader = space)."""
    keys = []
    for part in chord.split(' '):
        if part == 'space':
            keys.append('<leader>')
        elif part.startswith('shift-') and len(part) == len('shift-') + 1:
            keys.append(part[-1].upper())
        elif len(part) == 1:
            keys.append(part)
        else:
            raise ValueError(f'no VSCodeVim notation for {part!r} in {chord!r}')
    return tuple(keys)


def zed_bindings(keymap, contexts):
    """Yield (context, chord, action) for the given contexts; `null` removes a Zed default and is skipped."""
    for entry in keymap:
        if entry.get('context') in contexts:
            for chord, action in entry['bindings'].items():
                if action is not None:
                    yield entry['context'], chord, action


def zed_vim_bindings(keymap):
    return zed_bindings(keymap, VIM_CONTEXTS)


def vim_chord(context, chord):
    """Return True when a multi-key chord of a VimControl context belongs to VSCodeVim, not keybindings.json."""
    return context in VIM_CHORD_CONTEXTS and ' ' in chord


def vim_modes(context, chord):
    """Return the VSCodeVim modes that carry a Zed binding (empty = not a VSCodeVim key)."""
    if context in VIM_CONTEXTS:
        return VIM_CONTEXTS[context]
    return VIM_CHORD_CONTEXTS[context] if vim_chord(context, chord) else ()


def unmapped(keymap):
    """Return Zed bindings of all known contexts that are neither mapped, BUILTIN nor a gap."""
    missing = []
    for context, chord, action in zed_bindings(keymap, {**VIM_CONTEXTS, **KEY_CONTEXTS}):
        if (context, chord) in BUILTIN_KEYS:
            continue
        try:
            expected(action, context)
        except KeyError:
            missing.append(f'{chord}: {action_id(action)}')
    return missing


def vscode_key(chord):
    """Translate a single Zed key press to VS Code notation (`ctrl-shift-h` -> `ctrl+shift+h`)."""
    if ' ' in chord:
        raise ValueError(f'VS Code chords have at most two presses; {chord!r} must be a gap')
    return normalize_zed_combo(chord)


def expected_keybindings(keymap):
    """Return sorted (key, when, target) that keybindings.json must define."""
    found = []
    for context, chord, action in zed_bindings(keymap, KEY_CONTEXTS):
        if vim_chord(context, chord):
            continue
        target = None if (context, chord) in BUILTIN_KEYS else expected(action, context)
        if target not in (None, BUILTIN):
            found.append((vscode_key(chord), KEY_CONTEXTS[context] or '', target))
    return sorted(found)


def vscode_keybindings(bindings):
    """Return sorted (key, when, target) from keybindings.json; keys are normalized like the WM contract."""
    return sorted((normalize_zed_combo(b['key'].replace('+', '-')), b.get('when', ''), (command_text(b),))
                  for b in bindings)


def expected_vim_bindings(keymap, mode):
    """Return {before: target} that VSCodeVim must define for one mode."""
    found = {}
    for context, chord, action in zed_bindings(keymap, {**VIM_CONTEXTS, **VIM_CHORD_CONTEXTS}):
        target = expected(action)
        if mode in vim_modes(context, chord) and target not in (None, BUILTIN):
            found[vim_keys(chord)] = target
    return found


def command_text(command):
    if isinstance(command, str):
        return command
    return f'{command["command"]} {command["args"]}' if 'args' in command else command['command']


def vscode_vim_bindings(settings, mode):
    """Return {before: target} from a VSCodeVim key binding list; duplicates raise."""
    found = {}
    for binding in settings.get(VIM_SETTINGS[mode], []):
        before = tuple(binding['before'])
        if before in found:
            raise ValueError(f'duplicate VSCodeVim binding {before} in {mode}')
        found[before] = tuple(binding.get('after', ())) + tuple(command_text(c) for c in binding.get('commands', ()))
    return found


def run_task_labels(settings, keybindings):
    """Return the task labels that VSCodeVim bindings and keybindings.json start via runTask."""
    targets = [t for mode in VIM_SETTINGS for ts in vscode_vim_bindings(settings, mode).values() for t in ts]
    targets += [command_text(b) for b in keybindings]
    return {t.removeprefix(f'{RUN_TASK} ') for t in targets if t.startswith(f'{RUN_TASK} ')}


def arg_text(arg):
    """Return the plain value of a VS Code task argument (string or {value, quoting})."""
    return arg['value'] if isinstance(arg, dict) else arg


class VSCodeTaskParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.zed = {t['label']: t for t in jsonc(ZED_TASKS.read_text(encoding='utf-8'))}
        tasks = jsonc(VSCODE_TASKS.read_text(encoding='utf-8'))
        cls.version = tasks['version']
        cls.vscode = {t['label']: t for t in tasks['tasks']}

    def test_version(self):
        self.assertEqual(self.version, '2.0.0')

    def test_labels_match_zed(self):
        self.assertEqual(set(TASK_GAPS) - set(self.zed), set(), 'task gap without Zed task')
        self.assertEqual(set(self.vscode), set(self.zed) - set(TASK_GAPS))
        for label, reason in TASK_GAPS.items():
            self.assertTrue(reason.strip(), label)

    def test_commands_match_zed(self):
        for label, task in self.vscode.items():
            with self.subTest(label=label):
                self.assertEqual(task['command'], self.zed[label]['command'])
                self.assertEqual([arg_text(a) for a in task.get('args', [])], self.zed[label].get('args', []))

    def test_tasks_run_in_workspace_folder(self):
        for label, task in self.vscode.items():
            with self.subTest(label=label):
                self.assertEqual(task['options']['cwd'], '${workspaceFolder}')

    def test_new_terminal_like_zed(self):
        for label, task in self.vscode.items():
            with self.subTest(label=label):
                panel = task.get('presentation', {}).get('panel', 'shared')
                self.assertEqual(panel == 'new', self.zed[label].get('use_new_terminal', False))

    def test_run_task_keys_point_to_existing_labels(self):
        settings = jsonc(VSCODE_SETTINGS.read_text(encoding='utf-8'))
        keybindings = jsonc(VSCODE_KEYBINDINGS.read_text(encoding='utf-8'))
        project = {t['label'] for path in VSCODE_PROJECT_TASKS
                   for t in jsonc(path.read_text(encoding='utf-8'))['tasks']}
        self.assertTrue(project, 'no project template tasks found')
        labels = run_task_labels(settings, keybindings)
        self.assertTrue(labels)
        self.assertEqual(labels - set(self.vscode) - {p for p in project if p.startswith('dev: ')}, set())


class VSCodeKeyParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.keymap = jsonc(ZED_KEYMAP.read_text(encoding='utf-8'))
        cls.settings = jsonc(VSCODE_SETTINGS.read_text(encoding='utf-8'))

    def test_vim_contexts_exist_in_zed(self):
        contexts = {entry.get('context') for entry in self.keymap}
        self.assertEqual(set(VIM_CONTEXTS) - contexts, set(), 'Zed context renamed? update VIM_CONTEXTS')
        self.assertEqual(set(KEY_CONTEXTS) - contexts, set(), 'Zed context renamed? update KEY_CONTEXTS')
        self.assertEqual(set(VIM_CHORD_CONTEXTS) - set(KEY_CONTEXTS), set())

    def test_every_zed_context_is_covered(self):
        contexts = {entry.get('context') for entry in self.keymap}
        self.assertEqual(contexts - set(VIM_CONTEXTS) - set(KEY_CONTEXTS), set())

    def test_every_zed_vim_key_is_mapped_builtin_or_a_gap(self):
        self.assertEqual(unmapped(self.keymap), [])

    def test_new_zed_key_without_counterpart_is_reported(self):
        keymap = [{'context': LEADER_CONTEXT, 'bindings': {'space z z': 'zed::Unknown'}}]
        self.assertEqual(unmapped(keymap), ['space z z: zed::Unknown'])
        keymap = [{'context': 'Terminal', 'bindings': {'ctrl-alt-u': 'zed::Unknown'}}]
        self.assertEqual(unmapped(keymap), ['ctrl-alt-u: zed::Unknown'])

    def test_gaps_have_reasons_and_no_stale_entries(self):
        bindings = list(zed_bindings(self.keymap, {**VIM_CONTEXTS, **KEY_CONTEXTS}))
        used = {action_id(action) for _, _, action in bindings}
        self.assertEqual(BUILTIN_KEYS - {(c, k) for c, k, _ in bindings}, set(), 'BUILTIN key without Zed binding')
        self.assertEqual({c for c, _ in CONTEXT_ACTIONS} - set(KEY_CONTEXTS), set())
        for ident, reason in GAPS.items():
            self.assertTrue(reason.strip(), ident)
        self.assertEqual(set(GAPS) - used, set(), 'gap without Zed binding')
        self.assertEqual(set(ACTIONS) - used, set(), 'mapping without Zed binding')
        self.assertEqual(set(ACTIONS) & set(GAPS), set(), 'action is both mapped and a gap')

    def test_vim_control_chords_go_to_vscodevim_not_keybindings(self):
        keymap = [{'context': 'VimControl && !menu', 'bindings': {'g w': 'vim::HelixJumpToWord'}}]
        for mode in ('normal', 'visual'):
            self.assertEqual(expected_vim_bindings(keymap, mode), {('g', 'w'): ('jumpy2.toggle',)})
        self.assertEqual(expected_vim_bindings(keymap, 'insert'), {})
        self.assertEqual(expected_keybindings(keymap), [])

    def test_leader_is_space(self):
        self.assertEqual(self.settings['vim.leader'], '<space>')

    def test_vscodevim_bindings_match_zed(self):
        for mode in VIM_SETTINGS:
            with self.subTest(mode=mode):
                self.assertEqual(vscode_vim_bindings(self.settings, mode), expected_vim_bindings(self.keymap, mode))

    def test_keybindings_match_zed(self):
        bindings = jsonc(VSCODE_KEYBINDINGS.read_text(encoding='utf-8'))
        self.assertEqual(vscode_keybindings(bindings), expected_keybindings(self.keymap))

    def test_ctrl_hjkl_only_outside_text_input(self):
        bindings = jsonc(VSCODE_KEYBINDINGS.read_text(encoding='utf-8'))
        for b in bindings:
            if b['key'] in ('ctrl+h', 'ctrl+j', 'ctrl+k', 'ctrl+l'):
                with self.subTest(key=b['key'], when=b.get('when')):
                    self.assertIn(b.get('when'), (VIM_NORMAL_VISUAL, KEY_CONTEXTS['ProjectPanel || OutlinePanel || GitPanel']))

    def test_terminal_keys_skip_the_shell(self):
        bindings = jsonc(VSCODE_KEYBINDINGS.read_text(encoding='utf-8'))
        terminal = {b['command'] for b in bindings if b.get('when') == KEY_CONTEXTS['Terminal']}
        self.assertTrue(terminal)
        self.assertEqual(terminal - set(self.settings.get('terminal.integrated.commandsToSkipShell', [])), set())

    def test_task_keys_use_zed_labels(self):
        labels = {action[1]['task_name'] for _, _, action in zed_vim_bindings(self.keymap)
                  if isinstance(action, list) and action[0] == TASK_SPAWN}
        targets = vscode_vim_bindings(self.settings, 'normal').values()
        bound = {t[0].removeprefix(f'{RUN_TASK} ') for t in targets if t[0].startswith(f'{RUN_TASK} ')}
        self.assertEqual(bound, labels)

    def test_open_recent_reuses_window_like_zed(self):
        reuse = [action for _, _, action in zed_vim_bindings(self.keymap)
                 if isinstance(action, list) and action[0] == 'projects::OpenRecent'
                 and action[1].get('create_new_window') is False]
        self.assertTrue(reuse, 'Zed opens recent projects in a new window? update this test')
        self.assertEqual(self.settings.get('window.openFoldersInNewWindow'), 'off')

    def test_jumpy2_extras_are_off_like_zed_plain_labels(self):
        for key in ('jumpy2.achievements.active', 'jumpy2.jumperEmojis.active', 'jumpy2.checkered.active'):
            with self.subTest(key=key):
                self.assertIs(self.settings.get(key), False)

    def test_surround_stays_enabled_for_builtin_visual_s(self):
        self.assertIsNot(self.settings.get('vim.surround', True), False)


if __name__ == '__main__':
    unittest.main()
