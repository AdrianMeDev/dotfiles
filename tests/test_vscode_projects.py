#!/usr/bin/env python3
"""Project template parity: Zed project tasks and debug configs (.zed/) have VS Code counterparts (.vscode/)."""
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_theme import jsonc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
ZED_PROJECTS = REPO / 'zed-config/projects'
VSCODE_PROJECTS = REPO / 'vscode-config/projects'
TEMPLATES = ('angular', 'django', 'dotnet')

# Zed project tasks without a VS Code task, per template, with the reason (Paritaetsluecke).
TASK_GAPS = {name: {} for name in TEMPLATES}
# Zed debug configurations without a VS Code launch configuration, per template, with the reason.
DEBUG_GAPS = {name: {} for name in TEMPLATES}
# Zed debug adapter -> VS Code debug type (None: Zed's own "type" field is the VS Code type).
ADAPTERS = {'JavaScript': None, 'Debugpy': 'debugpy', 'netcoredbg': 'coreclr'}
# Long-running tasks: VS Code must not wait for them to finish.
BACKGROUND = {'dev: run', 'ng: Tests (watch)'}
# VS Code variables with untrusted content (selection, file name): shell task args holding them need strong quoting.
UNTRUSTED_VARIABLES = ('${selectedText}', '${relativeFile}', '${file}')
# Zed task variable -> VS Code variable. ${ZED_SELECTED_TEXT:default} loses its default:
# VS Code has none, an empty selection passes an empty argument (documented in vscode-config/README.md).
VARIABLES = (
    (re.compile(r'\$ZED_WORKTREE_ROOT'), '${workspaceFolder}'),
    (re.compile(r'\$ZED_RELATIVE_FILE'), '${relativeFile}'),
    (re.compile(r'\$ZED_FILE'), '${file}'),
    (re.compile(r'\$\{ZED_SELECTED_TEXT(?::[^}]*)?\}'), '${selectedText}'),
)


def to_vscode(value):
    """Translate the Zed task variables in a command or argument to VS Code variables."""
    for pattern, replacement in VARIABLES:
        value = pattern.sub(lambda _: replacement, value)
    return value


def arg_text(arg):
    """Return the plain value of a VS Code task argument (string or {value, quoting})."""
    return arg['value'] if isinstance(arg, dict) else arg


def unquoted_untrusted_args(task):
    """Return the args of a shell task that hold an untrusted variable without strong quoting."""
    if task.get('type') != 'shell':
        return []
    return [arg_text(a) for a in task.get('args', [])
            if any(v in arg_text(a) for v in UNTRUSTED_VARIABLES)
            and not (isinstance(a, dict) and a.get('quoting') == 'strong')]


def zed_tasks(name):
    return {t['label']: t for t in jsonc((ZED_PROJECTS / name / '.zed/tasks.json').read_text(encoding='utf-8'))}


def zed_debug(name):
    return {c['label']: c for c in jsonc((ZED_PROJECTS / name / '.zed/debug.json').read_text(encoding='utf-8'))}


def zed_settings(name):
    return jsonc((ZED_PROJECTS / name / '.zed/settings.json').read_text(encoding='utf-8'))


def vscode_file(name, file):
    return jsonc((VSCODE_PROJECTS / name / '.vscode' / file).read_text(encoding='utf-8'))


def label_drift(zed, vscode, gaps):
    """Return the labels that differ between Zed and VS Code tasks, gaps excluded."""
    missing = sorted(set(zed) - set(vscode) - set(gaps))
    extra = sorted(set(vscode) - set(zed))
    stale = sorted(set(gaps) - set(zed))
    return ([f'missing in VS Code: {label}' for label in missing] + [f'not in Zed: {label}' for label in extra]
            + [f'gap without Zed task: {label}' for label in stale])


class ProjectTaskParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.zed = {name: zed_tasks(name) for name in TEMPLATES}
        cls.files = {name: vscode_file(name, 'tasks.json') for name in TEMPLATES}
        cls.vscode = {name: {t['label']: t for t in cls.files[name]['tasks']} for name in TEMPLATES}

    def each_task(self):
        for name in TEMPLATES:
            for label, task in self.vscode[name].items():
                with self.subTest(template=name, label=label):
                    yield task, self.zed[name][label]

    def test_templates_exist_for_both_editors(self):
        zed = sorted(p.parent.name for p in ZED_PROJECTS.glob('*/.zed'))
        vscode = sorted(p.parent.name for p in VSCODE_PROJECTS.glob('*/.vscode'))
        self.assertEqual(zed, list(TEMPLATES))
        self.assertEqual(vscode, list(TEMPLATES))

    def test_version(self):
        for name in TEMPLATES:
            self.assertEqual(self.files[name]['version'], '2.0.0', name)

    def test_labels_match_zed(self):
        for name in TEMPLATES:
            with self.subTest(template=name):
                self.assertEqual(label_drift(self.zed[name], self.vscode[name], TASK_GAPS[name]), [])
                labels = [t['label'] for t in self.files[name]['tasks']]
                self.assertEqual(len(labels), len(set(labels)), 'duplicate label')
                for label, reason in TASK_GAPS[name].items():
                    self.assertTrue(reason.strip(), label)

    def test_new_zed_task_without_counterpart_is_reported(self):
        zed = {**self.zed['dotnet'], 'dotnet: neu': {'label': 'dotnet: neu', 'command': 'dotnet'}}
        self.assertEqual(label_drift(zed, self.vscode['dotnet'], {}), ['missing in VS Code: dotnet: neu'])
        self.assertEqual(label_drift(self.zed['dotnet'], self.vscode['dotnet'], {'weg': 'x'}),
                         ['gap without Zed task: weg'])

    def test_dev_tasks_exist_for_run_keys(self):
        for name in TEMPLATES:
            for verb in ('run', 'build', 'test', 'lint', 'format'):
                self.assertIn(f'dev: {verb}', self.vscode[name], name)

    def test_variables_are_translated(self):
        self.assertEqual(to_vscode('--include=$ZED_RELATIVE_FILE'), '--include=${relativeFile}')
        self.assertEqual(to_vscode('$ZED_FILE'), '${file}')
        self.assertEqual(to_vscode('${ZED_SELECTED_TEXT:NeueMigration}'), '${selectedText}')
        self.assertEqual(to_vscode('${ZED_SELECTED_TEXT}'), '${selectedText}')

    def test_commands_match_zed(self):
        for task, zed in self.each_task():
            self.assertEqual(task['type'], 'shell')
            self.assertEqual(task['command'], to_vscode(zed['command']))
            self.assertEqual([arg_text(a) for a in task.get('args', [])],
                             [to_vscode(a) for a in zed.get('args', [])])
            self.assertNotIn('ZED_', str(task))

    def test_untrusted_variables_are_strongly_quoted(self):
        for task, _ in self.each_task():
            self.assertEqual(unquoted_untrusted_args(task), [])
        bare = {'type': 'shell', 'args': ['test', '${selectedText}', {'value': '${relativeFile}'}]}
        self.assertEqual(unquoted_untrusted_args(bare), ['${selectedText}', '${relativeFile}'])
        quoted = {'type': 'shell', 'args': [{'value': '${selectedText}', 'quoting': 'strong'}]}
        self.assertEqual(unquoted_untrusted_args(quoted), [])

    def test_tasks_run_in_workspace_folder(self):
        for task, zed in self.each_task():
            self.assertEqual(task['options']['cwd'], to_vscode(zed['cwd']))
            self.assertEqual(task['options']['cwd'], '${workspaceFolder}')

    def test_presentation_like_zed(self):
        for task, zed in self.each_task():
            presentation = task.get('presentation', {})
            self.assertEqual(presentation.get('panel', 'shared') == 'new', zed.get('use_new_terminal', False))
            self.assertEqual(presentation.get('reveal', 'always'), 'always')
            self.assertEqual(presentation.get('focus', False), zed.get('reveal', 'always') == 'always')

    def test_long_running_tasks_are_background(self):
        for task, zed in self.each_task():
            self.assertEqual(task.get('isBackground', False), zed['label'] in BACKGROUND)
        for label in BACKGROUND:
            self.assertTrue(any(label in self.zed[name] for name in TEMPLATES), f'stale BACKGROUND: {label}')

    def test_no_problem_matchers(self):
        for task, _ in self.each_task():
            self.assertEqual(task['problemMatcher'], [])


class ProjectDebugParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.zed = {name: zed_debug(name) for name in TEMPLATES}
        cls.files = {name: vscode_file(name, 'launch.json') for name in TEMPLATES}
        cls.vscode = {name: {c['name']: c for c in cls.files[name]['configurations']} for name in TEMPLATES}
        cls.tasks = {name: {t['label']: t for t in vscode_file(name, 'tasks.json')['tasks']} for name in TEMPLATES}

    def each_config(self):
        for name in TEMPLATES:
            for label, config in self.vscode[name].items():
                with self.subTest(template=name, name=label):
                    yield name, config, self.zed[name][label]

    def test_every_template_has_all_files(self):
        for name in TEMPLATES:
            for file in ('tasks.json', 'launch.json', 'settings.json'):
                with self.subTest(template=name, file=file):
                    self.assertIsInstance(vscode_file(name, file), dict)

    def test_version(self):
        for name in TEMPLATES:
            self.assertEqual(self.files[name]['version'], '0.2.0', name)

    def test_names_match_zed(self):
        for name in TEMPLATES:
            with self.subTest(template=name):
                self.assertEqual(label_drift(self.zed[name], self.vscode[name], DEBUG_GAPS[name]), [])
                names = [c['name'] for c in self.files[name]['configurations']]
                self.assertEqual(len(names), len(set(names)), 'duplicate name')
                for label, reason in DEBUG_GAPS[name].items():
                    self.assertTrue(reason.strip(), label)

    def test_new_zed_debug_config_without_counterpart_is_reported(self):
        zed = {**self.zed['django'], 'Django: neu': {'label': 'Django: neu', 'adapter': 'Debugpy'}}
        self.assertEqual(label_drift(zed, self.vscode['django'], {}), ['missing in VS Code: Django: neu'])

    def test_request_and_type_like_zed(self):
        for _, config, zed in self.each_config():
            self.assertEqual(config['request'], zed['request'])
            self.assertEqual(config['type'], ADAPTERS[zed['adapter']] or zed['type'])
            self.assertNotIn('ZED_', str(config))

    def test_build_runs_existing_finite_task(self):
        for name, config, zed in self.each_config():
            self.assertEqual(config.get('preLaunchTask'), zed.get('build'))
            if 'preLaunchTask' in config:
                task = self.tasks[name].get(config['preLaunchTask'])
                self.assertIsNotNone(task, config['preLaunchTask'])
                self.assertFalse(task.get('isBackground', False), 'background task never finishes')


class ProjectSettingsParityTests(unittest.TestCase):
    def test_scan_exclusions_are_excluded(self):
        for name in TEMPLATES:
            exclusions = [g for g in zed_settings(name).get('file_scan_exclusions', []) if g != '...']
            settings = vscode_file(name, 'settings.json')
            for key in ('files.exclude', 'search.exclude'):
                with self.subTest(template=name, key=key):
                    self.assertEqual({g for g in exclusions if settings.get(key, {}).get(g) is not True}, set())


if __name__ == '__main__':
    unittest.main()
