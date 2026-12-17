#!/usr/bin/env python3
"""Tests for the agent-config renderer and sync."""
import importlib.util
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / 'scripts/agents.py'
SRC = REPO / 'agent-config'


class AgentsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='dotfiles-agents-')
        self.home = Path(self.temp.name) / 'home with spaces'
        self.home.mkdir()
        self.claude = self.home / '.claude'
        self.pi = self.home / '.pi/agent'
        self.env = {k: v for k, v in os.environ.items()
                    if k not in ('CLAUDE_CONFIG_DIR', 'PI_CODING_AGENT_DIR', 'CODEX_HOME')}
        self.env['HOME'] = str(self.home)
        self.env['PATH'] = os.pathsep.join(d for d in os.environ.get('PATH', '').split(os.pathsep)
                                           if d and not (Path(d) / 'codex').exists())
        self.codex = self.home / '.codex'
        self.backups = self.home / '.local/state/dotfiles/backups'

    def tearDown(self):
        self.temp.cleanup()

    def run_agents(self, *args, env=None):
        return subprocess.run([sys.executable, '-B', str(SCRIPT), *args], env=env or self.env,
                              capture_output=True, text=True, check=False)

    def tree(self):
        return sorted(str(p.relative_to(self.home)) for p in self.home.rglob('*'))

    def backup_count(self):
        return len(list(self.backups.glob('*'))) if self.backups.exists() else 0

    def test_renders_both_targets(self):
        result = self.run_agents()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.claude / 'settings.json').read_bytes(), (SRC / 'claude/settings.json').read_bytes())
        self.assertEqual((self.pi / 'AGENTS.md').read_bytes(), (SRC / 'pi/AGENTS.md').read_bytes())
        self.assertTrue((self.pi / 'prompts/next.md').is_file())
        self.assertEqual((self.pi / 'themes/tokyo-night.json').read_bytes(),
                         (SRC / 'pi/themes/tokyo-night.json').read_bytes())
        self.assertTrue((self.claude / 'skills/explain/SKILL.md').is_file())
        for root in (self.claude, self.pi):
            self.assertEqual(list(root.rglob('claude-frontmatter.txt')), [])

    def test_frontmatter_only_injected_for_claude(self):
        self.run_agents()
        source = (SRC / 'skills/next/SKILL.md').read_text().split('\n', 1)
        extra = (SRC / 'skills/next/claude-frontmatter.txt').read_text()
        self.assertEqual((self.claude / 'skills/next/SKILL.md').read_text(), source[0] + '\n' + extra + source[1])
        self.assertEqual((self.pi / 'skills/next/SKILL.md').read_text(), '\n'.join(source))

    def test_agent_workspace_skill_rendered_for_both_tools(self):
        self.run_agents()
        source = (SRC / 'skills/agent-workspace/SKILL.md').read_text()
        self.assertIn('.agent/', source)
        self.assertEqual((self.pi / 'skills/agent-workspace/SKILL.md').read_text(), source)
        claude = (self.claude / 'skills/agent-workspace/SKILL.md').read_text()
        self.assertIn('user-invocable: false', claude)
        self.assertNotIn('user-invocable', (self.pi / 'skills/agent-workspace/SKILL.md').read_text())
        self.assertEqual(list(self.pi.rglob('claude-frontmatter.txt')), [])

    def test_grill_skill_rendered_for_both_tools(self):
        self.run_agents()
        source = SRC / 'skills/grill'
        self.assertLessEqual(len((source / 'SKILL.md').read_text().splitlines()), 80)
        self.assertIn('_Avoid_', (source / 'GLOSSARY-FORMAT.md').read_text())
        self.assertIn('MIT', (source / 'NOTICE.md').read_text())
        for root in (self.claude, self.pi):
            for name in ('SKILL.md', 'GLOSSARY-FORMAT.md', 'ADR-FORMAT.md', 'NOTICE.md'):
                self.assertTrue((root / 'skills/grill' / name).is_file(), name)
        self.assertIn('model: opus', (self.claude / 'skills/grill/SKILL.md').read_text())
        self.assertNotIn('model:', (self.pi / 'skills/grill/SKILL.md').read_text())
        self.assertTrue((self.pi / 'prompts/grill.md').is_file())

    def test_refine_skill_rendered_for_both_tools(self):
        self.run_agents()
        source = SRC / 'skills/refine'
        skill = (source / 'SKILL.md').read_text()
        self.assertLessEqual(len(skill.splitlines()), 80)
        self.assertIn('`grill`', skill)
        self.assertIn('.agent/prompts/', skill)
        fmt = (source / 'PROMPT-FORMAT.md').read_text()
        for phrase in ('Target:', 'Acceptance criteria', 'Boundaries'):
            self.assertIn(phrase, fmt)
        for root in (self.claude, self.pi):
            for name in ('SKILL.md', 'PROMPT-FORMAT.md'):
                self.assertTrue((root / 'skills/refine' / name).is_file(), name)
        self.assertIn('model: opus', (self.claude / 'skills/refine/SKILL.md').read_text())
        self.assertNotIn('model:', (self.pi / 'skills/refine/SKILL.md').read_text())
        self.assertTrue((self.pi / 'prompts/refine.md').is_file())

    def test_tdd_skill_rendered_for_both_tools(self):
        self.run_agents()
        text = (SRC / 'skills/tdd/SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('red', 'green', 'refactor', 'public interface', 'manual check'):
            self.assertIn(phrase, text)
        for phrase in ('scaffold test', 'keeper test', 'Gerüsttest', 'Bestandstest',
                       'regression of a fixed bug', 'Blast Radius', 'authorization',
                       'before the commit suggestion'):
            self.assertIn(phrase, text)
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/tdd/SKILL.md').is_file())
            self.assertTrue((root / 'skills/tdd/NOTICE.md').is_file())
        self.assertIn('user-invocable: false', (self.claude / 'skills/tdd/SKILL.md').read_text())
        self.assertNotIn('user-invocable', (self.pi / 'skills/tdd/SKILL.md').read_text())

    def test_prove_it_skill_rendered_for_all_tools(self):
        self.codex.mkdir()
        self.run_agents()
        text = (SRC / 'skills/prove-it/SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('real surface', 'observed', 'reported', 'inferred', 'untested', 'not provable',
                       '.agent/evidence/', 'Never invent', 'suspect the check first', '**Proof:**', 'Bug fix'):
            self.assertIn(phrase, text)
        self.assertIn('MIT', (SRC / 'skills/prove-it/NOTICE.md').read_text())
        for root in (self.claude, self.pi, self.codex):
            for name in ('SKILL.md', 'NOTICE.md'):
                self.assertTrue((root / 'skills/prove-it' / name).is_file(), f'{root}: {name}')
        self.assertIn('user-invocable: false', (self.claude / 'skills/prove-it/SKILL.md').read_text())
        for root in (self.pi, self.codex):
            self.assertEqual((root / 'skills/prove-it/SKILL.md').read_text(), text)
        self.assertIn('evidence/', (SRC / 'skills/agent-workspace/SKILL.md').read_text())

    def test_next_keeper_tests_wording_does_not_conflict_with_keep_criteria(self):
        self.run_agents()
        for root in (SRC, self.claude, self.pi):
            text = (root / 'skills/next/SKILL.md').read_text()
            self.assertNotIn('commit exactly those keeper tests', text)
            self.assertIn('commit at least those keeper tests', text)

    def test_blast_radius_skill_rendered_for_both_tools(self):
        self.run_agents()
        text = (SRC / 'skills/blast-radius/SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 60)
        for phrase in ('what happens if this is wrong', 'Auth', 'Migrations', 'Public API', 'rg', 'Config', 'Concurrency',
                       'Money', 'Swallowed errors', 'at most **3 places**', 'low', 'medium', 'high'):
            self.assertIn(phrase, text)
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/blast-radius/SKILL.md').is_file())
        self.assertIn('user-invocable: false', (self.claude / 'skills/blast-radius/SKILL.md').read_text())
        self.assertNotIn('user-invocable', (self.pi / 'skills/blast-radius/SKILL.md').read_text())

    def test_codebase_design_skill_rendered_for_both_tools(self):
        self.run_agents()
        text = (SRC / 'skills/codebase-design/SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('Module', 'Interface', 'Depth', 'Seam', 'Adapter', 'reuse'):
            self.assertIn(phrase, text)
        self.assertNotIn('Design It Twice', text)
        self.assertFalse((SRC / 'skills/codebase-design/DESIGN-IT-TWICE.md').exists())
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/codebase-design/SKILL.md').is_file())
            self.assertIn('MIT License', (root / 'skills/codebase-design/NOTICE.md').read_text())
        self.assertIn('user-invocable: false', (self.claude / 'skills/codebase-design/SKILL.md').read_text())
        self.assertNotIn('user-invocable', (self.pi / 'skills/codebase-design/SKILL.md').read_text())

    def test_craft_principles_skill_rendered_and_referenced(self):
        self.run_agents()
        text = (SRC / 'skills/craft-principles/SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('ETC', 'DRY', 'Orthogonality', 'Crash early', 'Tracer bullet', 'Learn'):
            self.assertIn(phrase, text)
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/craft-principles/SKILL.md').is_file())
        self.assertIn('user-invocable: false', (self.claude / 'skills/craft-principles/SKILL.md').read_text())
        self.assertNotIn('user-invocable', (self.pi / 'skills/craft-principles/SKILL.md').read_text())
        for name in ('next', 'plan-commits', 'plan-roadmap', 'explain', 'inspect'):
            self.assertTrue(any('craft-principles' in f.read_text() for f in (SRC / 'skills' / name).glob('*.md')), name)

    def test_jourfix_skill_rendered_and_registered(self):
        self.run_agents()
        text = (SRC / 'skills/jourfix/SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('.agent/jourfix/', 'Projekt-Jour-Fixe', 'Allgemein-Jour-Fixe', 'Ticket-Antwort', 'Never post'):
            self.assertIn(phrase, text)
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/jourfix/SKILL.md').is_file())
        self.assertIn('`jourfix` skill', (self.pi / 'prompts/jourfix.md').read_text())
        self.assertIn('`/jourfix`', (SRC / 'skills/flow/SKILL.md').read_text())
        self.assertIn('jourfix/', (SRC / 'skills/agent-workspace/SKILL.md').read_text())
        self.assertIn('`/jourfix`', (REPO / 'CHEATSHEET.md').read_text())

    def test_plan_commits_template_has_risk_and_blast_radius_pointer(self):
        text = (SRC / 'skills/plan-commits/SKILL.md').read_text()
        for phrase in ('- **Risk:** low|medium|high', '`blast-radius`', 'without a Risk field'):
            self.assertIn(phrase, text)

    def test_plan_commits_requires_design_section_pointing_to_codebase_design(self):
        text = (SRC / 'skills/plan-commits/SKILL.md').read_text()
        for phrase in ('## Design', '`codebase-design`', 'none – <reason>', 'without a Design section'):
            self.assertIn(phrase, text)

    def test_next_self_check_compares_diff_with_design_and_old_plans_stay_valid(self):
        text = (SRC / 'skills/next/SKILL.md').read_text()
        self.assertIn('## Design', text)
        self.assertIn('without a Design section', text)

    def test_review_standards_and_vet_point_to_codebase_design(self):
        for rel in ('skills/inspect/STANDARDS.md', 'skills/vet/CORRECTNESS.md'):
            self.assertIn('`codebase-design`', (SRC / rel).read_text(), rel)

    def test_inspect_standards_list_full_smell_baseline_with_severity_rule(self):
        text = (SRC / 'skills/inspect/STANDARDS.md').read_text()
        for smell in ('Data clumps', 'Repeated switches', 'Divergent change',
                      'Message chains', 'Middle man', 'Refused bequest'):
            self.assertIn(f'**{smell}**', text)
        self.assertEqual(text.count('→ fix'), 27)
        self.assertIn('judgement call', text)
        self.assertIn('at most `minor` unless', text)
        self.assertIn('Failure scenario', text)

    def test_ticket_key_is_tracked_in_prompt_plan_and_commit_footer(self):
        fmt = (SRC / 'skills/refine/PROMPT-FORMAT.md').read_text()
        self.assertIn('Ticket:', fmt)
        self.assertIn('key', (SRC / 'skills/refine/SKILL.md').read_text())
        plan = (SRC / 'skills/plan-commits/SKILL.md').read_text()
        self.assertIn('Ticket:', plan)
        for phrase in ('prompt', 'branch name', 'Refs: <KEY>'):
            self.assertIn(phrase, plan)
        for rel in ('skills/next/SKILL.md', 'skills/next/REPORT-FORMAT.md'):
            self.assertIn('-m "Refs: <KEY>"', (SRC / rel).read_text(), rel)
        nxt_all = (SRC / 'skills/next-all/SKILL.md').read_text()
        self.assertIn('Refs: <KEY>', nxt_all)
        self.assertLess(nxt_all.index('Refs: <KEY>'), nxt_all.index('attribution lines'))
        for rel in ('refine/PROMPT-FORMAT.md', 'refine/SKILL.md', 'plan-commits/SKILL.md',
                    'next/SKILL.md', 'next/REPORT-FORMAT.md', 'next-all/SKILL.md'):
            self.assertNotIn('atlassian', (SRC / 'skills' / rel).read_text().lower(), rel)

    def test_planners_ask_for_proof_on_the_real_surface(self):
        plan = (SRC / 'skills/plan-commits/SKILL.md').read_text()
        self.assertIn('- **Proof:**', plan)
        self.assertLess(plan.index('- **Verify:** `<command>`'), plan.index('- **Proof:** `<command'))
        self.assertIn('`prove-it`', plan)
        self.assertIn('`prove-it`', (SRC / 'skills/plan-roadmap/SKILL.md').read_text())
        self.assertIn('not only "tests pass"', (SRC / 'skills/refine/PROMPT-FORMAT.md').read_text())

    def test_executors_prove_on_the_real_surface(self):
        self.run_agents()
        for name in ('next', 'fix', 'diagnose'):
            for root in (SRC, self.claude, self.pi):
                self.assertIn('`prove-it`', (root / 'skills' / name / 'SKILL.md').read_text(), f'{root}: {name}')
        nxt = (SRC / 'skills/next/SKILL.md').read_text()
        self.assertIn('**Proof:**', nxt)
        self.assertIn('not provable: <reason>', nxt)
        self.assertIn('- **Proof:**', (SRC / 'skills/next/REPORT-FORMAT.md').read_text())
        for name in ('fix', 'diagnose'):
            text = (SRC / 'skills' / name / 'SKILL.md').read_text()
            self.assertIn('- **Proof:** before/after', text, name)
            self.assertIn('real surface', text, name)

    def test_next_all_vet_pr_and_jourfix_check_proof(self):
        nxt_all = (SRC / 'skills/next-all/SKILL.md').read_text()
        self.assertIn('rerun the step\'s **Proof:** yourself', nxt_all)
        self.assertIn('`reported`', nxt_all)
        self.assertIn('- **Proof:**', nxt_all)
        vet = (SRC / 'skills/vet/SKILL.md').read_text()
        self.assertIn('no `observed` proof', vet)
        self.assertIn('Log line per proof', (SRC / 'skills/next/SKILL.md').read_text())
        self.assertIn('- Proof:', (SRC / 'skills/pr/SKILL.md').read_text())
        self.assertIn('`observed` proof', (SRC / 'skills/jourfix/SKILL.md').read_text())

    def test_verify_setup_writes_local_recipe_and_is_rendered_everywhere(self):
        self.codex.mkdir()
        self.run_agents()
        text = (SRC / 'skills/verify-setup/SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('.agent/verify.md', '## Launch', '## Doctor', '## Drive', '## Evidence', '## Cleanup',
                       '## Features', 'Run it once', 'never by process name', 'Change no product code', '`prove-it`'):
            self.assertIn(phrase, text)
        self.assertIn('MIT', (SRC / 'skills/verify-setup/NOTICE.md').read_text())
        for root in (self.claude, self.pi, self.codex):
            self.assertTrue((root / 'skills/verify-setup/SKILL.md').is_file(), root)
        claude = (self.claude / 'skills/verify-setup/SKILL.md').read_text()
        self.assertIn('disable-model-invocation: true', claude)
        self.assertNotIn('disable-model-invocation', (self.pi / 'skills/verify-setup/SKILL.md').read_text())
        self.assertIn('`verify-setup` skill', (self.pi / 'prompts/verify-setup.md').read_text())
        self.assertIn('/verify-setup', (SRC / 'skills/prove-it/SKILL.md').read_text())
        self.assertIn('verify.md', (SRC / 'skills/agent-workspace/SKILL.md').read_text())

    def test_global_instructions_define_done_as_proven(self):
        for rel, verify in (('claude/CLAUDE.md', '/verify-setup'), ('pi/AGENTS.md', '/verify-setup'),
                            ('codex/AGENTS.md', '$verify-setup')):
            text = (SRC / rel).read_text()
            for phrase in ('echte Oberfläche', '`prove-it`', '`observed`', '.agent/verify.md', verify):
                self.assertIn(phrase, text, rel)
        for rel in ('claude/CLAUDE.md', 'codex/AGENTS.md'):
            self.assertIn('erfinde keine', (SRC / rel).read_text(), rel)

    def test_verify_setup_covers_multi_repo_stack_and_sandbox_login(self):
        text = (SRC / 'skills/verify-setup/SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('## Stack', '## Test login', 'Work it out with the user', 'no default stack or login',
                       'which mechanism', 'Never ask for credential values', 'E2E_USER', 'never `echo`',
                       'storageState', '.agent/verify/', 'never the filled form', 'only sign in', 'Production systems: never'):
            self.assertIn(phrase, text)
        self.assertEqual(text.count('Keycloak'), 1)  # an example, not the default
        prove = (SRC / 'skills/prove-it/SKILL.md').read_text()
        self.assertIn('never print them', prove)
        self.assertIn('verify/', (SRC / 'skills/agent-workspace/SKILL.md').read_text())
        for rel in ('claude/CLAUDE.md', 'codex/AGENTS.md', 'pi/AGENTS.md'):
            self.assertIn('Testsystem', (SRC / rel).read_text(), rel)
            self.assertNotIn('Keycloak', (SRC / rel).read_text(), rel)

    def test_verify_setup_has_generic_vm_target_for_installers(self):
        self.codex.mkdir()
        self.run_agents()
        skill = (SRC / 'skills/verify-setup/SKILL.md').read_text()
        self.assertLessEqual(len(skill.splitlines()), 80)
        self.assertIn('`VM.md`', skill)
        self.assertIn('never create or delete checkpoints', skill)
        vm = (SRC / 'skills/verify-setup/VM.md').read_text()
        for phrase in ('Restore-VMCheckpoint', 'Invoke-Command -VMName', '/qn', '/l*v', '3010', 'VM_USER',
                       'Never the values', 'does not click through', 'Touch only the VM named', 'libvirt'):
            self.assertIn(phrase, vm)
        for root in (self.claude, self.pi, self.codex):
            self.assertEqual((root / 'skills/verify-setup/VM.md').read_text(), vm, root)
        self.assertIn('`VM.md`', (SRC / 'skills/prove-it/SKILL.md').read_text())

    def test_next_report_lists_agent_decisions(self):
        report = (SRC / 'skills/next/REPORT-FORMAT.md').read_text()
        self.assertIn('**Decisions:**', report)
        self.assertLess(report.index('**Learn:**'), report.index('**Decisions:**'))
        self.assertLess(report.index('**Decisions:**'), report.index('**Red test:**'))
        for phrase in ('at most 2', 'alternative', 'omit'):
            self.assertIn(phrase, report)
        self.assertIn('Decisions', (SRC / 'skills/next/SKILL.md').read_text())
        nxt_all = (SRC / 'skills/next-all/SKILL.md').read_text()
        self.assertIn('Decisions', nxt_all)

    def test_planners_have_tests_field_pointing_to_tdd(self):
        commits = (SRC / 'skills/plan-commits/SKILL.md').read_text()
        roadmap = (SRC / 'skills/plan-roadmap/SKILL.md').read_text()
        for text in (commits, roadmap):
            self.assertIn('- **Tests:**', text)
            self.assertIn('`tdd`', text)
        self.assertIn('none – <manual check>', commits)
        self.assertIn('without a Tests field', commits)

    def test_executors_delete_scaffold_tests_and_report_them(self):
        self.run_agents()
        for name in ('next', 'fix', 'diagnose'):
            text = (SRC / 'skills' / name / 'SKILL.md').read_text()
            self.assertIn('scaffold tests', text)
            self.assertIn('`tdd`', text)
            self.assertIn('Removed scaffold tests', text)
            for root in (self.claude, self.pi):
                rendered = (root / 'skills' / name / 'SKILL.md').read_text()
                self.assertIn('scaffold tests', rendered)
                self.assertIn('Removed scaffold tests', rendered)
        self.assertIn('**Tests:**', (SRC / 'skills/next/SKILL.md').read_text())
        report = (SRC / 'skills/next/REPORT-FORMAT.md').read_text()
        self.assertIn('Removed scaffold tests', report)
        self.assertIn('`tdd`', report)

    def test_writing_for_agents_skill_rendered_for_both_tools(self):
        self.run_agents()
        text = (SRC / 'skills/writing-for-agents/SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('Context load', 'Cognitive load', 'Point, do not inline', 'Checkable completion', 'CLAUDE.md', 'AGENTS.md'):
            self.assertIn(phrase, text)
        self.assertIn('MIT', (SRC / 'skills/writing-for-agents/NOTICE.md').read_text())
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/writing-for-agents/SKILL.md').is_file())
            self.assertTrue((root / 'skills/writing-for-agents/NOTICE.md').is_file())
        self.assertIn('user-invocable: false', (self.claude / 'skills/writing-for-agents/SKILL.md').read_text())
        self.assertNotIn('user-invocable', (self.pi / 'skills/writing-for-agents/SKILL.md').read_text())

    def test_retro_skill_rendered_for_both_tools(self):
        self.run_agents()
        source = SRC / 'skills/retro'
        text = (source / 'SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('.agent/retro/', '.agent/notes.md', 'writing-for-agents', 'Navigation', 'Automatic checks',
                       'Standards', 'CLAUDE.md size', 'Tool economy', 'No-ops', 'Information access', 'never read whole'):
            self.assertIn(phrase, text)
        self.assertIn('MIT', (source / 'NOTICE.md').read_text())
        for name in ('SKILL.md', 'REPORT-FORMAT.md', 'NOTICE.md'):
            for root in (self.claude, self.pi):
                self.assertTrue((root / 'skills/retro' / name).is_file(), name)
        claude = (self.claude / 'skills/retro/SKILL.md').read_text()
        for line in ('context: fork', 'agent: general-purpose', 'model: sonnet', 'disable-model-invocation: true'):
            self.assertIn(line, claude)
        pi = (self.pi / 'skills/retro/SKILL.md').read_text()
        for key in ('context:', 'model:', 'disable-model-invocation'):
            self.assertNotIn(key, pi)
        self.assertIn('`retro` skill', (self.pi / 'prompts/retro.md').read_text())
        self.assertIn('retrospective reports', (SRC / 'skills/agent-workspace/SKILL.md').read_text())
        self.assertNotIn('reserved', (SRC / 'skills/agent-workspace/SKILL.md').read_text())

    def test_model_recommendation_in_next_fix_and_next_all(self):
        self.run_agents()
        workspace = (SRC / 'skills/agent-workspace/SKILL.md').read_text()
        for phrase in ('## Model recommendation', '**Model for next:**', 'Haiku', 'Sonnet', 'Opus', '/clear, /model'):
            self.assertIn(phrase, workspace)
        for rel in ('next/REPORT-FORMAT.md', 'fix/SKILL.md', 'next-all/SKILL.md'):
            self.assertIn('**Model for next:**', (SRC / 'skills' / rel).read_text(), rel)
        plan = (SRC / 'skills/plan-commits/SKILL.md').read_text()
        self.assertIn('- **Size:** S|M|L', plan)
        self.assertLess(plan.index('- **Size:** S|M|L'), plan.index('- **Risk:** low|medium|high'))
        for name in ('next', 'fix'):
            claude = (self.claude / 'skills' / name / 'SKILL.md').read_text()
            self.assertIn('model: inherit', claude, name)
            self.assertNotIn('model: sonnet', claude, name)
            self.assertNotIn('model:', (self.pi / 'skills' / name / 'SKILL.md').read_text(), name)

    def test_flow_skill_rendered_for_both_tools(self):
        self.run_agents()
        text = (SRC / 'skills/flow/SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 60)
        commands = []
        for skill in sorted((SRC / 'skills').iterdir()):
            frontmatter = skill / 'claude-frontmatter.txt'
            if 'user-invocable: false' not in (frontmatter.read_text() if frontmatter.is_file() else ''):
                commands.append(skill.name)
        self.assertIn('flow', commands)
        for name in commands:
            self.assertIn('`/' + name, text, name)
        self.assertIn('`/refine fix` -> `/fix`', text)
        self.assertIn('small bug', text)
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/flow/SKILL.md').is_file())
        claude = (self.claude / 'skills/flow/SKILL.md').read_text()
        for line in ('model: sonnet', 'effort: low'):
            self.assertIn(line, claude)
        for key in ('context:', 'disable-model-invocation'):
            self.assertNotIn(key, claude)
        pi = (self.pi / 'skills/flow/SKILL.md').read_text()
        for key in ('context:', 'model:', 'effort:'):
            self.assertNotIn(key, pi)
        self.assertIn('`flow` skill', (self.pi / 'prompts/flow.md').read_text())

    def test_readme_lists_every_skill_notice_and_prompt(self):
        readme = (SRC / 'README.md').read_text()
        for skill in sorted((SRC / 'skills').iterdir()):
            self.assertIn(skill.name + '/', readme, skill.name)
        licence = readme.split('## 8. Herkunft & Lizenz', 1)[1]
        for notice in sorted((SRC / 'skills').glob('*/NOTICE.md')):
            self.assertIn('`' + notice.parent.name + '`', licence, notice.parent.name)
        tree = readme.split('prompts/', 1)[1].split('\n', 1)[0]
        for prompt in sorted((SRC / 'pi/prompts').glob('*.md')):
            if prompt.stem != 'commit':
                self.assertIn('/' + prompt.stem, tree, prompt.stem)
        self.assertIn('`/flow`', (REPO / 'README.md').read_text())

    def test_cheatsheet_lists_every_skill(self):
        cheatsheet = (REPO / 'CHEATSHEET.md').read_text()
        for skill in sorted((SRC / 'skills').iterdir()):
            frontmatter = skill / 'claude-frontmatter.txt'
            if 'user-invocable: false' in (frontmatter.read_text() if frontmatter.is_file() else ''):
                self.assertIn('`' + skill.name + '`', cheatsheet, skill.name)
            else:
                self.assertIn('`/' + skill.name, cheatsheet, skill.name)

    def test_inspect_to_fix_loop_is_documented(self):
        readme = (SRC / 'README.md').read_text()
        cheatsheet = (REPO / 'CHEATSHEET.md').read_text()
        flow = (SRC / 'skills/flow/SKILL.md').read_text()
        self.assertIn('/fix <bericht>#<id>', readme)
        self.assertIn('Security', readme)
        self.assertIn('drei Achsen', readme)
        self.assertIn('Fix: small', readme)
        self.assertIn('Fix: plan', readme)
        self.assertIn('/fix <report>#<id>', cheatsheet)
        self.assertIn('Security', cheatsheet)
        self.assertIn('/fix <report>#<id>', flow)
        self.assertIn('/fix <report>#small', flow)
        self.assertIn('/fix <report>#small', cheatsheet)
        self.assertIn('--fixup', readme)
        self.assertIn('Anchor', readme)
        self.assertIn('Previous:', readme)
        for name, text in (('README', readme), ('CHEATSHEET', cheatsheet), ('flow', flow)):
            self.assertNotIn('/impact HEAD', text, name)
            self.assertNotIn('ein Befund, ein Commit', text, name)

    def test_statusline_renders_context_usage(self):
        self.run_agents()
        script = self.claude / 'statusline.sh'
        self.assertTrue(script.is_file())
        self.assertFalse(list(self.pi.rglob('statusline.sh')))
        settings = json.loads((self.claude / 'settings.json').read_text())
        self.assertEqual(settings['statusLine'], {'type': 'command', 'command': 'bash ~/.claude/statusline.sh'})

        def run(pct, usage):
            payload = ('{"model":{"display_name":"Opus"},"context_window":{"used_percentage":%s,"current_usage":%s}}'
                       % (pct, usage))
            result = subprocess.run(['bash', str(script)], input=payload, capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout

        normal = run('25', '{"input_tokens":10,"cache_creation_input_tokens":5000,"cache_read_input_tokens":30000}')
        self.assertIn('Opus', normal)
        self.assertIn('25%', normal)
        self.assertIn('35k/150k', normal)
        self.assertNotIn('\033[31m', normal)
        empty = run('null', 'null')
        self.assertIn('\u2013', empty)
        self.assertNotIn('%', empty)
        over = run('80.4', '{"input_tokens":1,"cache_creation_input_tokens":0,"cache_read_input_tokens":160000}')
        self.assertIn('\033[31m', over)
        self.assertIn('160k!', over)
        broken = subprocess.run(['bash', str(script)], input='not json', capture_output=True, text=True, check=False)
        self.assertEqual(broken.returncode, 0)

    def git_repo(self):
        repo = Path(self.temp.name) / 'project'
        repo.mkdir()
        for cmd in (['init', '-q'], ['config', 'user.email', 't@example.com'], ['config', 'user.name', 'T'],
                    ['commit', '-q', '--allow-empty', '-m', 'init']):
            subprocess.run(['git', '-C', str(repo), *cmd], check=True, capture_output=True)
        (repo / '.git/info/exclude').write_text('.agent/\n')
        (repo / '.agent').mkdir()
        return repo

    def run_hook(self, script, payload, cwd):
        env = dict(self.env, CLAUDE_PROJECT_DIR=str(cwd))
        return subprocess.run(['bash', str(script)], input=payload, cwd=cwd, env=env,
                              capture_output=True, text=True, check=False)

    def test_claude_hooks_wired_and_rendered_only_for_claude(self):
        self.run_agents()
        settings = json.loads((self.claude / 'settings.json').read_text())
        hooks = settings['hooks']
        post = hooks['PostToolUse'][0]
        self.assertEqual(post['matcher'], 'Edit|MultiEdit|Write')
        self.assertEqual(post['hooks'][0]['command'], 'bash ~/.claude/hooks/lint-file.sh')
        for event in ('Stop', 'SubagentStop'):
            self.assertEqual(hooks[event][0]['hooks'][0]['command'], 'bash ~/.claude/hooks/stop-check.sh', event)
        for name in ('lint-file.sh', 'stop-check.sh'):
            self.assertTrue((self.claude / 'hooks' / name).is_file(), name)
        self.assertFalse(list(self.pi.rglob('stop-check.sh')))
        for path in ('pi/AGENTS.md', 'codex/AGENTS.md', 'claude/CLAUDE.md'):
            self.assertIn('.agent/check.sh', (SRC / path).read_text(), path)
        self.assertIn('agent-config/claude/hooks/*.sh', (REPO / 'scripts/check.sh').read_text())

    def test_stop_check_blocks_once_on_red_and_remembers_green(self):
        repo = self.git_repo()
        script = SRC / 'claude/hooks/stop-check.sh'
        check = repo / '.agent/check.sh'
        self.assertEqual(self.run_hook(script, '{}', repo).returncode, 0)  # no check.sh, clean tree
        check.write_text('echo ran >> .agent/runs; test ! -f broken || { echo "lint: broken file"; exit 1; }\n')
        self.assertEqual(self.run_hook(script, '{}', repo).returncode, 0)
        self.assertFalse((repo / '.agent/runs').exists(), 'clean tree must not run the check')
        (repo / 'broken').write_text('x')
        red = self.run_hook(script, '{"stop_hook_active": false}', repo)
        self.assertEqual(red.returncode, 2)
        self.assertIn('lint: broken file', red.stderr)
        self.assertIn('never skip', red.stderr)
        self.assertEqual(self.run_hook(script, '{"stop_hook_active": true}', repo).returncode, 0)
        self.assertEqual(self.run_hook(script, '{"agent_type": "Explore"}', repo).returncode, 0)
        (repo / 'broken').unlink()
        (repo / 'fixed').write_text('y')
        self.assertEqual(self.run_hook(script, '{}', repo).returncode, 0)
        runs = (repo / '.agent/runs').read_text().count('ran')
        self.assertEqual(self.run_hook(script, '{}', repo).returncode, 0)
        self.assertEqual((repo / '.agent/runs').read_text().count('ran'), runs, 'unchanged green tree must not rerun')
        (repo / 'fixed').write_text('z')
        self.run_hook(script, '{}', repo)
        self.assertEqual((repo / '.agent/runs').read_text().count('ran'), runs + 1)

    def test_lint_file_reports_findings_and_never_edits(self):
        repo = self.git_repo()
        script = SRC / 'claude/hooks/lint-file.sh'
        bin_dir = repo / 'node_modules/.bin'
        bin_dir.mkdir(parents=True)
        eslint = bin_dir / 'eslint'
        eslint.write_text('#!/bin/sh\ngrep -q bad "$2" && { echo "no-bad: do not write bad"; exit 1; }\nexit 0\n')
        eslint.chmod(0o755)
        source = repo / 'app.ts'
        payload = json.dumps({'tool_input': {'file_path': str(source)}})
        source.write_text('const ok = 1;\n')
        self.assertEqual(self.run_hook(script, payload, repo).returncode, 0)
        source.write_text('const bad = 1;\n')
        result = self.run_hook(script, payload, repo)
        self.assertEqual(result.returncode, 2)
        self.assertIn('no-bad', result.stderr)
        self.assertEqual(source.read_text(), 'const bad = 1;\n')
        other = repo / 'notes.txt'
        other.write_text('bad')
        self.assertEqual(self.run_hook(script, json.dumps({'tool_input': {'file_path': str(other)}}), repo).returncode, 0)
        self.assertEqual(self.run_hook(script, 'not json', repo).returncode, 0)

    def test_pre_commit_template_runs_fast_check(self):
        repo = self.git_repo()
        hook = SRC / 'templates/pre-commit'
        self.assertTrue(os.access(hook, os.X_OK))
        self.assertIn('--no-verify', hook.read_text())
        run = lambda: subprocess.run(['bash', str(hook)], cwd=repo, capture_output=True, text=True, check=False)
        self.assertEqual(run().returncode, 0)
        (repo / '.agent/check.sh').write_text('exit 3\n')
        self.assertEqual(run().returncode, 1)
        self.assertIn('.agent/check.sh', (SRC / 'skills/verify-setup/SKILL.md').read_text())
        self.assertIn('templates/pre-commit', (SRC / 'skills/verify-setup/SKILL.md').read_text())
        self.assertIn('check.sh', (SRC / 'skills/agent-workspace/SKILL.md').read_text())

    def test_retro_prefers_lint_rule_then_check_then_text(self):
        text = (SRC / 'skills/retro/SKILL.md').read_text()
        lint, check, prose = (text.index('1. **Lint rule**'), text.index('2. **Test or check**'),
                              text.index('3. **Text in CLAUDE.md'))
        self.assertLess(lint, check)
        self.assertLess(check, prose)
        self.assertIn('Lint-Regel', (SRC / 'WORKFLOW.md').read_text())

    def test_fix_skill_rendered_for_both_tools(self):
        self.run_agents()
        text = (SRC / 'skills/fix/SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('.agent/prompts/', 'failing test', '/plan-commits', 'git commit'):
            self.assertIn(phrase, text)
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/fix/SKILL.md').is_file())
        self.assertIn('context: fork', (self.claude / 'skills/fix/SKILL.md').read_text())
        self.assertNotIn('context:', (self.pi / 'skills/fix/SKILL.md').read_text())
        self.assertTrue((self.pi / 'prompts/fix.md').is_file())

    def test_fix_takes_findings_from_inspect_report(self):
        self.run_agents()
        source = SRC / 'skills/fix'
        text = (source / 'SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        self.assertIn('<report>#<id>', text)
        self.assertIn('FROM-REPORT.md', text)
        self.assertIn('.agent/prompts/', text)
        detail = (source / 'FROM-REPORT.md').read_text()
        for phrase in ('<report>#<selector>', 'One id', 'HEAD', 'Fix: plan', '/plan-commits',
                       'critical', 'Security', 'confirm', 'acceptance criterion'):
            self.assertIn(phrase, detail)
        for phrase in ('Anchor', 'Stale finding', 'Status: fixed (uncommitted)', 'Status: fixed <hash>'):
            self.assertIn(phrase, detail)
        for phrase in ('#ST1,ST3,SE2', '`small`', '`minor`', 'at most 5', 'never part of a bundle',
                       'one red test per finding', 'lists every id'):
            self.assertIn(phrase, detail)
        self.assertNotIn('rev-list', detail)
        self.assertNotIn('Range:', detail)
        self.assertIn('Status', text)
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/fix/FROM-REPORT.md').is_file())
        prompt = (SRC / 'pi/prompts/fix.md').read_text()
        self.assertIn('<report>#<id>', prompt)
        self.assertIn('small|minor', prompt)
        self.assertNotIn('One fix only', prompt)

    def test_fix_suggests_fixup_before_push(self):
        text = (SRC / 'skills/fix/SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('git blame', 'git commit --fixup=<hash>', 'git rebase -i --autosquash <base>',
                       'exactly one', 'not pushed', '@{upstream}'):
            self.assertIn(phrase, text)

    def test_diagnose_skill_rendered_for_both_tools(self):
        self.run_agents()
        text = (SRC / 'skills/diagnose/SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('.agent/notes.md', 'failing test', 'regression test', 'git commit', '`tdd` skill'):
            self.assertIn(phrase, text)
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/diagnose/SKILL.md').is_file())
            self.assertTrue((root / 'skills/diagnose/NOTICE.md').is_file())
        claude_skill = (self.claude / 'skills/diagnose/SKILL.md').read_text()
        self.assertIn('context: fork', claude_skill)
        self.assertIn('effort: high', claude_skill)
        self.assertNotIn('context:', (self.pi / 'skills/diagnose/SKILL.md').read_text())
        self.assertTrue((self.pi / 'prompts/diagnose.md').is_file())

    def test_next_and_fix_follow_tdd_guideline(self):
        self.run_agents()
        for name in ('next', 'fix'):
            text = (SRC / 'skills' / name / 'SKILL.md').read_text()
            self.assertLessEqual(len(text.splitlines()), 80)
            for root in (self.claude, self.pi):
                self.assertIn('`tdd` skill', (root / 'skills' / name / 'SKILL.md').read_text())

    def test_next_and_fix_report_review_focus_learn_and_red_test(self):
        self.run_agents()
        next_text = (SRC / 'skills/next/SKILL.md').read_text()
        self.assertLessEqual(len(next_text.splitlines()), 80)
        self.assertNotIn('/impact HEAD', next_text)
        self.assertNotIn('/impact HEAD', (SRC / 'skills/next/REPORT-FORMAT.md').read_text())
        self.assertIn('/impact <base>', next_text)
        self.assertIn('`REPORT-FORMAT.md`', next_text)
        report = (SRC / 'skills/next/REPORT-FORMAT.md').read_text()
        fix_text = (SRC / 'skills/fix/SKILL.md').read_text()
        for text in (next_text, report, fix_text):
            self.assertIn('`blast-radius`', text)
        for text in (report, fix_text):
            for phrase in ('Review first', 'Learn', 'Red test', 'Self-check', 'file:line', '/explain'):
                self.assertIn(phrase, text)
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/next/REPORT-FORMAT.md').is_file())

    def test_next_coach_mode_and_marker(self):
        self.run_agents()
        next_text = (SRC / 'skills/next/SKILL.md').read_text()
        self.assertLessEqual(len(next_text.splitlines()), 80)
        for phrase in ('`COACH.md`', '`[c]`', 'coach', 'hint', 'solution'):
            self.assertIn(phrase, next_text)
        coach = (SRC / 'skills/next/COACH.md').read_text()
        for phrase in ('[c]', 'Must fix', 'Could improve', '/next hint', '/next solution',
                       'Never rewrite', 'red test', 'Log'):
            self.assertIn(phrase, coach)
        for rel in ('skills/plan-commits/SKILL.md', 'skills/agent-workspace/SKILL.md'):
            self.assertIn('`[c]`', (SRC / rel).read_text())
        self.assertIn('/next coach', (SRC / 'skills/flow/SKILL.md').read_text())
        self.assertIn('coach', (SRC / 'pi/prompts/next.md').read_text())
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/next/COACH.md').is_file())

    def test_inspect_skill_rendered_for_both_tools(self):
        self.run_agents()
        source = SRC / 'skills/inspect'
        text = (source / 'SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('.agent/reviews/', 'Standards', 'Spec', '.agent/plan.md', '.agent/prompts/',
                       'one after another', 'one message', 'git commit'):
            self.assertIn(phrase, text)
        for name in ('SKILL.md', 'STANDARDS.md', 'REPORT-FORMAT.md'):
            for root in (self.claude, self.pi):
                self.assertTrue((root / 'skills/inspect' / name).is_file(), name)
        claude = (self.claude / 'skills/inspect/SKILL.md').read_text()
        self.assertIn('model: sonnet', claude)
        self.assertNotIn('context:', claude)
        self.assertNotIn('model:', (self.pi / 'skills/inspect/SKILL.md').read_text())
        prompt = (self.pi / 'prompts/inspect.md').read_text()
        self.assertIn('`inspect` skill', prompt)
        self.assertFalse((self.pi / 'prompts/review.md').exists())

    def test_vet_skill_rendered_for_both_tools(self):
        self.run_agents()
        text = (SRC / 'skills/vet/SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for name in ('SKILL.md', 'CORRECTNESS.md'):
            for root in (self.claude, self.pi):
                self.assertTrue((root / 'skills/vet' / name).is_file(), name)
        claude = (self.claude / 'skills/vet/SKILL.md').read_text()
        self.assertIn('model: sonnet', claude)
        self.assertNotIn('context:', claude)
        self.assertNotIn('model:', (self.pi / 'skills/vet/SKILL.md').read_text())
        prompt = (self.pi / 'prompts/vet.md').read_text()
        self.assertIn('`vet` skill', prompt)

    def test_vet_reports_only_high_findings_with_failure_scenario(self):
        text = (SRC / 'skills/vet/SKILL.md').read_text()
        for phrase in ('`critical`', '`important`', 'Failure scenario', '`minor`', 'one message',
                       'one after another', 'SECURITY.md', 'REPORT-FORMAT.md', '.agent/reviews/',
                       'CO<n>', 'SP<n>', 'SE<n>'):
            self.assertIn(phrase, text)
        self.assertIn('Failure scenario', (SRC / 'skills/vet/CORRECTNESS.md').read_text())

    def test_vet_fix_rules_follow_decision_26(self):
        text = (SRC / 'skills/vet/SKILL.md').read_text()
        for phrase in ('more than 5', 'change nothing', 'Security (`SE`, any severity)',
                       'confirmation', '`Fix: plan`', '`/plan-commits`', '`Fix: small`',
                       'follow the `fix` skill', 'regression test', 'fixed (uncommitted)',
                       'one commit suggestion', 'Never run `git commit`'):
            self.assertIn(phrase, text)
        self.assertNotIn('Security-`critical`', text)
        self.assertNotIn('git add -A\n', text)
        self.assertIn('git add <touched files>', text)
        prompt = (SRC / 'pi/prompts/vet.md').read_text()
        self.assertIn('fix the `Fix: small` findings', prompt)
        self.assertNotIn('change no code', prompt)

    def test_inspect_has_security_axis(self):
        self.run_agents()
        source = SRC / 'skills/inspect'
        text = (source / 'SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('Security', 'SECURITY.md', 'three'):
            self.assertIn(phrase, text)
        self.assertNotIn('two axes', text)
        checklist = (source / 'SECURITY.md').read_text()
        for phrase in ('parametrized', 'authorization', 'Secrets', 'error messages', 'Blast Radius'):
            self.assertIn(phrase, checklist)
        report = (source / 'REPORT-FORMAT.md').read_text()
        self.assertIn('## Security', report)
        self.assertIn('security:', report)
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/inspect/SECURITY.md').is_file())
        self.assertIn('three axes', (SRC / 'pi/prompts/inspect.md').read_text())

    def test_inspect_findings_have_stable_ids(self):
        source = SRC / 'skills/inspect'
        text = (source / 'SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        report = (source / 'REPORT-FORMAT.md').read_text()
        for phrase in ('ST1', 'SP1', 'SE1', 'Fix: small|plan'):
            self.assertIn(phrase, report)
        for phrase in ('ST<n>', 'SP<n>', 'SE<n>', 'Fix: small', 'Fix: plan'):
            self.assertIn(phrase, text)
        self.assertEqual(report.count('Fix: small|plan'), 3)
        self.assertIn('/fix <report>#<id>', text)
        self.assertIn('/plan-commits', text)

    def test_inspect_findings_have_anchor_and_status(self):
        source = SRC / 'skills/inspect'
        report = (source / 'REPORT-FORMAT.md').read_text()
        text = (source / 'SKILL.md').read_text()
        self.assertEqual(report.count('Anchor: <'), 3)
        self.assertEqual(report.count('Status: open'), 3)
        self.assertIn('line-independent', report)
        self.assertIn('Anchor', text)

    def test_inspect_bundles_fixes_and_carries_status(self):
        source = SRC / 'skills/inspect'
        text = (source / 'SKILL.md').read_text()
        report = (source / 'REPORT-FORMAT.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('/fix <report>#small', '/fix <report>#minor', 'one call', 'critical security',
                       'Previous:', 'Resolved since'):
            self.assertIn(phrase, text)
        self.assertNotIn('resolved since', text)
        for phrase in ('Previous:', 'Resolved since <previous report>: <ids | none>', 'resolved since ='):
            self.assertIn(phrase, report)
        self.assertNotIn('one finding per call', text)

    def test_impact_skill_is_read_only_and_rendered_for_both_tools(self):
        self.run_agents()
        source = SRC / 'skills/impact'
        text = (source / 'SKILL.md').read_text()
        self.assertLessEqual(len(text.splitlines()), 80)
        for phrase in ('gh pr diff', 'gh pr view', '.agent/reviews/', 'impact-', '`blast-radius`',
                       'rg', 'read-only', 'Never run `git commit`'):
            self.assertIn(phrase, text)
        for write in ('gh pr comment', 'gh pr review', 'gh pr create', 'gh pr merge', 'gh api'):
            self.assertNotIn(write, text)
        for name in ('SKILL.md', 'REPORT-FORMAT.md'):
            for root in (self.claude, self.pi):
                self.assertTrue((root / 'skills/impact' / name).is_file(), name)
        claude = (self.claude / 'skills/impact/SKILL.md').read_text()
        for line in ('model: sonnet', 'context: fork'):
            self.assertIn(line, claude)
        for key in ('context:', 'model:'):
            self.assertNotIn(key, (self.pi / 'skills/impact/SKILL.md').read_text())
        self.assertIn('`impact` skill', (self.pi / 'prompts/impact.md').read_text())
        self.assertIn('`/impact', (SRC / 'skills/flow/SKILL.md').read_text())
        self.assertIn('/impact <base>', (SRC / 'skills/inspect/SKILL.md').read_text())
        self.assertIn('impact', (SRC / 'skills/agent-workspace/SKILL.md').read_text())
        perms = json.loads((SRC / 'claude/settings.json').read_text())['permissions']
        for rule in ('Bash(gh pr diff *)', 'Bash(gh pr view *)'):
            self.assertIn(rule, perms['allow'])

    def test_plan_roadmap_asks_in_grill_rounds(self):
        text = (SRC / 'skills/plan-roadmap/SKILL.md').read_text()
        self.assertIn('`grill`', text)
        self.assertNotIn('at most 6', text)
        self.assertLessEqual(len(text.splitlines()), 110)

    def test_planners_accept_refined_prompt_files(self):
        self.run_agents()
        for name in ('plan-commits', 'plan-roadmap'):
            for root in (self.claude, self.pi):
                text = (root / 'skills' / name / 'SKILL.md').read_text()
                self.assertIn('.agent/prompts/', text, name)
                self.assertIn('`Target:`', text, name)
        self.assertLessEqual(len((SRC / 'skills/plan-roadmap/SKILL.md').read_text().splitlines()), 110)

    def test_plan_commits_and_next_read_glossary(self):
        for name in ('plan-commits', 'next'):
            for root in (self.claude, self.pi):
                self.run_agents()
                self.assertIn('.agent/GLOSSARY.md', (root / 'skills' / name / 'SKILL.md').read_text())

    def test_skills_mention_context_budget(self):
        self.run_agents()
        self.assertLessEqual(len((SRC / 'skills/next/SKILL.md').read_text().splitlines()), 80)
        for root in (self.claude, self.pi):
            for name in ('plan-commits', 'next', 'agent-workspace'):
                self.assertIn('150k', (root / 'skills' / name / 'SKILL.md').read_text(), name)
            self.assertIn('statusline', (root / 'skills/agent-workspace/SKILL.md').read_text())

    def test_next_suggests_vet_after_last_step(self):
        self.run_agents()
        self.assertLessEqual(len((SRC / 'skills/next/SKILL.md').read_text().splitlines()), 80)
        for root in (self.claude, self.pi):
            text = (root / 'skills/next/SKILL.md').read_text()
            self.assertIn('/vet <base>', text)
            self.assertIn('/inspect <base>', text)
            self.assertLess(text.index('/vet <base>'), text.index('/inspect <base>'))

    def test_flow_recommends_vet_after_finished_plan(self):
        self.run_agents()
        for root in (self.claude, self.pi):
            text = (root / 'skills/flow/SKILL.md').read_text()
            row = next(l for l in text.splitlines() if l.startswith('| Finished plan'))
            self.assertIn('`/vet <base>`', row)
            self.assertIn('`/inspect <base>`', row)

    def test_plan_path_is_agent_dir_except_documented_fallback(self):
        self.run_agents()
        markers = ('legacy', 'fallback', 'else', 'old ')
        files = [f for root in (self.claude, self.pi) for sub in ('skills', 'prompts')
                 for f in (root / sub).rglob('*.md')]
        self.assertTrue(files)
        for f in files:
            for n, line in enumerate(f.read_text().splitlines(), 1):
                if 'agent-plan' in line:
                    self.assertTrue(any(m in line for m in markers), f'{f}:{n}: {line}')
        for tool in (self.claude, self.pi):
            self.assertIn('.agent/plan.md', (tool / 'skills/plan-commits/SKILL.md').read_text())
            self.assertIn('.agent/plan.md', (tool / 'skills/next/SKILL.md').read_text())

    @staticmethod
    def permissions():
        return json.loads((SRC / 'claude/settings.json').read_text())['permissions']

    @staticmethod
    def denied(perms, command):
        rules = [r[len('Bash('):-1] for r in perms['deny'] if r.startswith('Bash(')]
        return any(re.fullmatch('.*'.join(map(re.escape, r.split('*'))), command) for r in rules)

    def test_merge_rebase_and_tracker_commands_stay_denied(self):
        perms = self.permissions()
        guarded = ['Bash(git %s%s)' % (verb, tail) for verb in ('merge', 'rebase') for tail in ('', ' *')]
        guarded += ['Bash(git -C * %s%s)' % (verb, tail) for verb in ('merge', 'rebase') for tail in ('', ' *')]
        guarded += ['Bash(gh pr merge *)', 'Bash(gh issue create *)', 'Bash(glab *)']
        for rule in guarded:
            self.assertIn(rule, perms['deny'])
            self.assertNotIn(rule, perms['allow'])
            self.assertNotIn(rule, perms['ask'])

    def test_commit_push_and_pr_create_are_left_to_next_all(self):
        # Released from deny so next-all's allowed-tools can run them; outside the skill
        # defaultMode asks, so they must not be allowed globally either.
        perms = self.permissions()
        released = ['Bash(git %s%s)' % (verb, tail) for verb in ('commit', 'push') for tail in ('', ' *')]
        released += ['Bash(git -C * %s%s)' % (verb, tail) for verb in ('commit', 'push') for tail in ('', ' *')]
        released += ['Bash(gh pr create *)']
        for rule in released:
            for kind in ('allow', 'ask', 'deny'):
                self.assertNotIn(rule, perms[kind], (kind, rule))
        for rule in perms['allow'] + perms['ask']:
            for prefix in ('Bash(git commit', 'Bash(git push', 'Bash(git -C', 'Bash(gh pr create'):
                self.assertFalse(rule.startswith(prefix), rule)
        self.assertEqual(perms['defaultMode'], 'default')
        for command in ('git commit -m "feat: x"', 'git push -u origin feat/x', 'git -C repo commit -m x',
                        'gh pr create --draft --title x --body-file .agent/pr-body.md'):
            self.assertFalse(self.denied(perms, command), command)

    def test_force_push_is_denied_in_every_position(self):
        perms = self.permissions()
        for command in ('git push --force origin x', 'git push -f origin x', 'git push --force',
                        'git push --force-with-lease', 'git push -u origin feat/x --force',
                        'git push -u origin feat/x -f', 'git push -u origin feat/x --force-with-lease',
                        'git push origin +feat/x', 'git -C repo push --force', 'git -C repo push origin x -f',
                        'git -C repo push origin +x', 'git push -u origin feat/x -uf',
                        'git push -u origin feat/x --forc', 'git push -u origin feat/x --for',
                        'git -C repo push +x', 'git -C repo push -uf origin x', 'git push -uf origin x', 'git -C r push origin x -uf',
                        'git -C r push origin x --forc', 'git --git-dir=.git push --force',
                        'git -c a=b push --force', 'git -c a=b push origin x -f'):
            self.assertTrue(self.denied(perms, command), command)
        for command in ('git push -u origin HEAD', 'git -C repo push -u origin HEAD'):
            self.assertFalse(self.denied(perms, command), command)

    def test_remote_ref_deletion_and_mirror_push_are_denied(self):
        perms = self.permissions()
        for command in ('git push -u origin --delete main', 'git push origin --delete feat/x',
                        'git push origin -d feat/x', 'git push -d origin feat/x', 'git push -u origin :main',
                        'git push -u origin --mirror', 'git push --mirror origin', 'git push --prune origin',
                        'git push -u origin --prune', 'git -C repo push origin --delete main',
                        'git -C repo push origin -d x', 'git -C repo push origin :main',
                        'git -C repo push --mirror origin', 'git -C repo push --prune origin'):
            self.assertTrue(self.denied(perms, command), command)
        for command in ('git push -u origin HEAD', 'git push -u origin feat/x', 'git push --follow-tags'):
            self.assertFalse(self.denied(perms, command), command)

    def test_commit_bypass_and_rewrite_options_are_denied(self):
        perms = self.permissions()
        for command in ('git commit -m x --no-verify', 'git commit --no-verify -m x', 'git commit -m x --no-veri',
                        'git commit -n -m x', 'git commit -m x -n', 'git commit -nm x', 'git commit --amend -m x',
                        'git commit -m x --amend', 'git commit -m x --am', 'git commit -a -m x',
                        'git commit -am x', 'git commit -m x -a', 'git commit -m x --all'):
            self.assertTrue(self.denied(perms, command), command)
        for command in ('git commit -m "feat(agents): add next-all skill"',
                        'git commit -m "fix: x" -m "Co-Authored-By: Claude <noreply@anthropic.com>"',
                        'git commit -F .agent/commit-msg.txt'):
            self.assertFalse(self.denied(perms, command), command)

    def test_forced_and_bulk_add_are_denied(self):
        perms = self.permissions()
        for command in ('git add -f .env', 'git add --force .env', 'git add -- x -f', 'git add -A',
                        'git add -A .', 'git add --all', 'git add .', 'git add . x'):
            self.assertTrue(self.denied(perms, command), command)
        for command in ('git add -- scripts/agents.py tests/test_agents.py', 'git add -- feat-file.md'):
            self.assertFalse(self.denied(perms, command), command)

    def test_bulk_and_secret_paths_after_double_dash_are_denied(self):
        perms = self.permissions()
        for command in ('git add -- .', 'git add -- . x', 'git add -- ./', 'git add -- :/', 'git add -- x :!y',
                        'git add -- secrets/x', 'git add -- config/secrets/db.txt', 'git add -- certs/a.pem',
                        'git add -- a.key b.md', 'git add -- .env', 'git add -- app/.env x', 'git add -- .env.local',
                        'git add -- appsettings.Development.local.json'):
            self.assertTrue(self.denied(perms, command), command)
        for command in ('git add -- src/keyboard.ts', 'git add -- docs/env.md', 'git add -- a.keymap'):
            self.assertFalse(self.denied(perms, command), command)

    def test_destructive_switch_is_denied(self):
        perms = self.permissions()
        for command in ('git switch -c x --discard-changes', 'git switch -c x --discard-changes HEAD~1',
                        'git switch -c x -f', 'git switch -f -c x', 'git switch -c x --force', 'git switch -C main',
                        'git switch -c x -C main'):
            self.assertTrue(self.denied(perms, command), command)
        for command in ('git switch -c feat/next-all', 'git switch -c fix/foo-bar'):
            self.assertFalse(self.denied(perms, command), command)

    def test_pr_create_in_foreign_repo_is_denied(self):
        perms = self.permissions()
        for command in ('gh pr create --draft --repo o/r --title x', 'gh pr create --draft -R o/r --title x'):
            self.assertTrue(self.denied(perms, command), command)
        self.assertFalse(self.denied(perms, 'gh pr create --draft --title x --body-file .agent/pr-body.md'))

    def test_pr_body_only_from_agent_file(self):
        perms = self.permissions()
        # Not denied, but outside the skill's narrowed allow rule, so Claude Code asks.
        allow = (SRC / 'skills/next-all/claude-frontmatter.txt').read_text()
        rule = 'gh pr create --draft --title * --body-file .agent/pr-body.md'
        self.assertIn('Bash(%s)' % rule, allow)
        self.assertIsNone(re.fullmatch('.*'.join(map(re.escape, rule.split('*'))),
                                       'gh pr create --draft --title t --body-file .env'))
        for command in ("gh pr create --draft --title 'x' --body-file .env --body-file .agent/pr-body.md",
                        "gh pr create --draft --title 'x' --body-file=.env --body-file .agent/pr-body.md",
                        "gh pr create --draft --title 'x' -F ~/.ssh/id_rsa --body-file .agent/pr-body.md",
                        "gh pr create --draft --title 'x' --body s --body-file .agent/pr-body.md",
                        "gh pr create --draft --title 'x' --body=s --body-file .agent/pr-body.md",
                        "gh pr create --draft --title 'x' -b s --body-file .agent/pr-body.md"):
            self.assertTrue(self.denied(perms, command), command)
        self.assertFalse(self.denied(perms, "gh pr create --draft --title 'feat(agents): x' --body-file .agent/pr-body.md"))

    def test_env_overrides_targets(self):
        env = dict(self.env, CLAUDE_CONFIG_DIR=str(self.home / 'c'), PI_CODING_AGENT_DIR=str(self.home / 'p'))
        self.assertEqual(self.run_agents(env=env).returncode, 0)
        self.assertTrue((self.home / 'c/CLAUDE.md').is_file())
        self.assertTrue((self.home / 'p/AGENTS.md').is_file())
        self.assertFalse(self.claude.exists())

    def test_second_run_is_idempotent_without_backups(self):
        self.run_agents()
        before = self.tree()
        result = self.run_agents('--backup')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.backup_count(), 0)
        self.assertEqual(self.tree(), before)

    def test_conflict_stops_without_backup(self):
        self.run_agents()
        (self.claude / 'settings.json').write_text('local\n')
        result = self.run_agents()
        self.assertEqual(result.returncode, 1)
        self.assertIn('settings.json', result.stderr)
        self.assertEqual((self.claude / 'settings.json').read_text(), 'local\n')
        self.assertEqual(self.backup_count(), 0)
        self.assertEqual(self.run_agents('--check').returncode, 1)

    def test_backup_replaces_modified_file(self):
        self.run_agents()
        (self.pi / 'settings.json').write_text('local\n')
        result = self.run_agents('--backup')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.pi / 'settings.json').read_bytes(), (SRC / 'pi/settings.json').read_bytes())
        saved = list(self.backups.glob('*/pi/settings.json'))
        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0].read_text(), 'local\n')
        self.assertEqual(self.backups.stat().st_mode & 0o777, 0o700)
        self.assertEqual(list(self.pi.rglob('*.bak*')), [])

    def test_theme_file_backup_and_idempotency(self):
        self.run_agents()
        theme = self.pi / 'themes/tokyo-night.json'
        theme.write_text('local\n')
        self.assertEqual(self.run_agents().returncode, 1)
        self.assertEqual(theme.read_text(), 'local\n')
        self.assertEqual(self.run_agents('--backup').returncode, 0)
        self.assertEqual(theme.read_bytes(), (SRC / 'pi/themes/tokyo-night.json').read_bytes())
        self.assertEqual(len(list(self.backups.glob('*/pi/themes/tokyo-night.json'))), 1)
        self.assertEqual(self.run_agents('--backup').returncode, 0)
        self.assertEqual(self.backup_count(), 1)

    def test_dry_run_and_check_write_nothing(self):
        for flag in ('--dry-run', '--check', '--status'):
            result = self.run_agents(flag)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.tree(), [])
        self.run_agents()
        (self.claude / 'CLAUDE.md').write_text('local\n')
        before = self.tree()
        result = self.run_agents('--dry-run', '--backup')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.tree(), before)
        self.assertEqual((self.claude / 'CLAUDE.md').read_text(), 'local\n')

    def test_symlink_target_is_rejected(self):
        self.claude.mkdir()
        elsewhere = self.home / 'elsewhere'
        elsewhere.write_text('x')
        (self.claude / 'CLAUDE.md').symlink_to(elsewhere)
        result = self.run_agents('--backup')
        self.assertEqual(result.returncode, 1)
        self.assertIn('Symlink', result.stderr)
        self.assertEqual(elsewhere.read_text(), 'x')

    def test_symlinked_root_is_rejected(self):
        real = self.home / 'real'
        real.mkdir()
        self.pi.parent.mkdir(parents=True)
        self.pi.symlink_to(real)
        result = self.run_agents('--backup')
        self.assertEqual(result.returncode, 1)
        self.assertIn('Symlink', result.stderr)
        self.assertEqual(list(real.iterdir()), [])

    def test_legacy_paths_are_retired_with_backup(self):
        legacy = self.pi / 'skills/erklaeren'
        legacy.mkdir(parents=True)
        (legacy / 'SKILL.md').write_text('old\n')
        (self.pi / 'prompts').mkdir()
        (self.pi / 'prompts/plan.md').write_text('old\n')
        (self.pi / 'prompts/review.md').write_text('old\n')
        self.assertEqual(self.run_agents().returncode, 1)
        self.assertTrue(legacy.exists())
        result = self.run_agents('--backup')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(legacy.exists())
        self.assertFalse((self.pi / 'prompts/plan.md').exists())
        self.assertFalse((self.pi / 'prompts/review.md').exists())
        self.assertTrue(list(self.backups.glob('*/pi/skills/erklaeren/SKILL.md')))
        self.assertTrue(list(self.backups.glob('*/pi/prompts/plan.md')))
        self.assertTrue(list(self.backups.glob('*/pi/prompts/review.md')))
        self.assertEqual(self.run_agents('--backup').returncode, 0)
        self.assertEqual(self.backup_count(), 1)

    def test_local_next_all_is_backed_up_and_replaced_in_both_tools(self):
        for root in (self.claude, self.pi):
            (root / 'skills/next-all').mkdir(parents=True)
            (root / 'skills/next-all/SKILL.md').write_text('local\n')
        stopped = self.run_agents()
        self.assertNotEqual(stopped.returncode, 0)
        self.assertIn('Dateikonflikt: claude: skills/next-all/SKILL.md', stopped.stderr)
        self.assertIn('Dateikonflikt: pi: skills/next-all/SKILL.md', stopped.stderr)
        for root in (self.claude, self.pi):
            self.assertEqual((root / 'skills/next-all/SKILL.md').read_text(), 'local\n')
        preview = self.run_agents('--dry-run', '--backup')
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn('claude: skills/next-all/SKILL.md', preview.stderr)
        self.assertIn('pi: skills/next-all/SKILL.md', preview.stderr)
        result = self.run_agents('--backup')
        self.assertEqual(result.returncode, 0, result.stderr)
        for tool, root in (('claude', self.claude), ('pi', self.pi)):
            self.assertNotEqual((root / 'skills/next-all/SKILL.md').read_text(), 'local\n')
            saved = list(self.backups.glob(f'*/{tool}/skills/next-all/SKILL.md'))
            self.assertEqual([f.read_text() for f in saved], ['local\n'])

    def test_pr_skill_writes_only_the_pr_body_and_never_runs_gh(self):
        self.run_agents()
        text = (SRC / 'skills/pr/SKILL.md').read_text()
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/pr/SKILL.md').is_file())
            self.assertIn('MIT License', (root / 'skills/pr/NOTICE.md').read_text())
        notice = (SRC / 'skills/pr/NOTICE.md').read_text()
        for credit in ('Dex Horthy', 'show-me', 'humanlayer'):
            self.assertIn(credit, notice, credit)
        self.assertTrue((self.pi / 'prompts/pr.md').is_file())
        self.assertIn('`pr` skill', (self.pi / 'prompts/pr.md').read_text())
        for section in ('## Summary', '## Ticket', '## Implementation', '## Tests', '## Merge Danger', '## Open'):
            self.assertIn(section, text, section)
        for phrase in ('One-way Door', '.agent/pr-body.md', '`blast-radius`', 'Conventional Commit',
                       'gh pr create --draft --title', '--body-file .agent/pr-body.md', 'Never run'):
            self.assertIn(phrase, text, phrase)
        claude = (self.claude / 'skills/pr/SKILL.md').read_text().split('\n---\n', 1)[0]
        self.assertNotIn('allowed-tools', claude)
        self.assertNotIn('disable-model-invocation', claude)
        self.assertLessEqual(len(text.splitlines()), 100)

    def test_wait_what_is_user_invoked_only_and_documented(self):
        self.run_agents()
        for root in (self.claude, self.pi):
            self.assertTrue((root / 'skills/wait-what/SKILL.md').is_file())
            self.assertIn('MIT License', (root / 'skills/wait-what/NOTICE.md').read_text())
        claude = (self.claude / 'skills/wait-what/SKILL.md').read_text().split('\n---\n', 1)[0]
        pi = (self.pi / 'skills/wait-what/SKILL.md').read_text().split('\n---\n', 1)[0]
        self.assertIn('disable-model-invocation: true', claude)
        self.assertNotIn('disable-model-invocation', pi)
        self.assertIn('`wait-what` skill', (self.pi / 'prompts/wait-what.md').read_text())
        text = (SRC / 'skills/wait-what/SKILL.md').read_text()
        for phrase in ('.agent/GLOSSARY.md', "user's language", 'Do not write any file'):
            self.assertIn(phrase, text, phrase)
        self.assertLessEqual(len(text.splitlines()), 40)
        self.assertIn('mattpocock/skills', (SRC / 'skills/wait-what/NOTICE.md').read_text())
        self.assertIn('`/wait-what`', (SRC / 'skills/flow/SKILL.md').read_text())
        readme = (SRC / 'README.md').read_text()
        self.assertIn('`/wait-what`', (REPO / 'CHEATSHEET.md').read_text())
        self.assertIn('wait-what/', readme)
        for term in ('## Design', 'Ticket:', 'Decisions', '`/pr`'):
            self.assertIn(term, readme, term)

    def test_next_all_uses_pr_skill_and_pr_format_is_gone(self):
        self.assertFalse((SRC / 'skills/next-all/PR-FORMAT.md').exists())
        skill = (SRC / 'skills/next-all/SKILL.md').read_text()
        self.assertIn('`pr` skill', skill)
        self.assertNotIn('PR-FORMAT', skill)
        self.assertIn("gh pr create --draft --title '<title>' --body-file .agent/pr-body.md", skill)
        self.assertIn('`/pr`', (SRC / 'skills/next/SKILL.md').read_text())
        for rel in ('README.md',):
            self.assertNotIn('PR-FORMAT', (SRC / rel).read_text(), rel)

    def test_next_all_skill_rendered_for_both_tools_with_allowed_tools_only_in_claude(self):
        self.run_agents()
        self.assertTrue((self.claude / 'skills/next-all/SKILL.md').is_file())
        self.assertTrue((self.pi / 'skills/next-all/SKILL.md').is_file())
        self.assertFalse((SRC / 'skills/next-all/PR-FORMAT.md').exists())
        self.assertTrue((self.pi / 'prompts/next-all.md').is_file())
        pi_frontmatter = (self.pi / 'skills/next-all/SKILL.md').read_text().split('\n---\n', 1)[0]
        for field in ('allowed-tools:', 'disable-model-invocation:'):
            self.assertNotIn(field, pi_frontmatter, field)
        text = (self.claude / 'skills/next-all/SKILL.md').read_text()
        frontmatter = text.split('\n---\n', 1)[0]
        self.assertNotIn('context: fork', frontmatter)
        self.assertIn('disable-model-invocation: true', frontmatter)
        tools = [line for line in frontmatter.splitlines() if line.startswith('allowed-tools:')]
        self.assertEqual(len(tools), 1)
        for rule in ('Bash(git switch -c *)', 'Bash(git add -- *)', 'Bash(git commit -F .agent/commit-msg.txt)',
                     'Bash(git push -u origin HEAD)',
                     'Bash(gh pr create --draft --title * --body-file .agent/pr-body.md)', 'Bash(gh auth status)'):
            self.assertIn(rule, tools[0])
        # Commit only from the message file: no -m text in the shell, no options such as -qn.
        self.assertEqual([r for r in tools[0].split(', ') if 'git commit' in r],
                         ['Bash(git commit -F .agent/commit-msg.txt)'])
        # Push is granted without wildcards, so no option or refspec can slip in (force, delete, HEAD:main).
        self.assertEqual([r for r in tools[0].split(', ') if 'git push' in r], ['Bash(git push -u origin HEAD)'])
        # add only with `--`, so -f/-A/--all are pathspecs, never options.
        self.assertEqual([r for r in tools[0].split(', ') if 'git add' in r], ['Bash(git add -- *)'])
        for banned in ('force', '-f ', 'merge', 'rebase', 'reset', 'checkout', '--amend', '--no-verify',
                       'Bash(git commit *)', 'Bash(git push *)', 'Bash(gh pr create *)', 'Bash(*)'):
            self.assertNotIn(banned, tools[0], banned)
        self.assertNotIn('/inspect', text)
        for needle in ('.agent/plan.md', '/vet <Base>', 'scaffold tests', '`Fix: small`', 'no push',
                       'git switch -c', 'git push -u origin HEAD',
                       'gh pr create --draft', '`pr` skill',
                       'more than 5 findings', '`next` skill', 'Agent tool', 'git branch --show-current'):
            self.assertIn(needle, text, needle)
        self.assertLessEqual(len((SRC / 'skills/next-all/SKILL.md').read_text().splitlines()), 100)

    def test_next_all_git_exception_is_narrow_and_push_is_claude_only(self):
        pi = (SRC / 'pi/AGENTS.md').read_text()
        grenzen = pi.split('## Grenzen', 1)[1].split('\n## ', 1)[0]
        bullet = [b for b in grenzen.split('\n- ') if '/next-all' in b]
        self.assertEqual(len(bullet), 1)
        self.assertEqual(sorted(set(re.findall(r'`(git [^`]+)`', bullet[0].split('Weiterhin verboten')[0]))),
                         ['git add -- <explizite Dateien>', 'git commit -F .agent/commit-msg.txt', 'git switch -c'])
        for needle in ('Feature-Branch', 'kein Push', 'merge', 'rebase', '`gh`',
                       'endet mit dem Abschlussbericht oder dem Stopp', 'git add -A', 'git add .', 'commit -a'):
            self.assertIn(needle, bullet[0], needle)
        # git switch -c must work from the default branch; only the commit needs a feature branch
        self.assertNotIn('und der aktuelle Branch nicht', bullet[0])
        self.assertIn('`git switch -c` von jedem Branch', bullet[0])
        skill = (SRC / 'skills/next-all/SKILL.md').read_text()
        for needle in ('push and draft PR - Claude Code only', 'No subagent', 'one after another',
                       'other agents'):
            self.assertIn(needle, skill, needle)
        self.assertNotIn('Claude Code only; started', skill)
        # vet fix commit: stage guard (SE2) and push/PR gate at the top of the push step (SE3)
        for needle in ('git status --porcelain', 'git diff --cached --name-only', 'section 4'):
            self.assertIn(needle, skill.split('3. Fixed findings', 1)[1].split('\n4. ', 1)[0], needle)
        self.assertIn('\n6. Only on Claude Code, otherwise stop here', skill)
        self.assertLessEqual(len(skill.splitlines()), 100)
        workspace = (SRC / 'skills/agent-workspace/SKILL.md').read_text()
        # one source per fact: the per-agent split lives only in next-all/SKILL.md
        self.assertIn('lists exactly which commands it may run per agent', workspace)
        self.assertNotIn('commits in every agent', workspace)
        self.assertNotIn('push and PR only in Claude Code', workspace)

    def test_status_reports_foreign_skills_but_not_synced(self):
        self.run_agents()
        for name in ('inbox', 'synced'):
            (self.claude / 'skills' / name).mkdir()
        before = self.tree()
        result = self.run_agents('--status')
        self.assertIn('[foreign] claude: skills/inbox', result.stdout)
        self.assertNotIn('synced', result.stdout)
        self.assertNotIn('[foreign] claude: skills/next', result.stdout)
        self.assertEqual(self.tree(), before)
        self.assertEqual(self.run_agents().returncode, 0)

    def test_status_reports_ok_missing_modified(self):
        self.run_agents()
        (self.claude / 'settings.json').write_text('local\n')
        (self.pi / 'AGENTS.md').unlink()
        before = self.tree()
        result = self.run_agents('--status')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('[modified] claude: settings.json', result.stdout)
        self.assertIn('[missing] pi: AGENTS.md', result.stdout)
        self.assertIn('[ok] claude: CLAUDE.md', result.stdout)
        self.assertEqual(self.tree(), before)

    def codex_env(self):
        """Environment with a temp CODEX_HOME that already exists."""
        root = self.home / 'codex-home'
        root.mkdir()
        return root, dict(self.env, CODEX_HOME=str(root))

    def test_codex_renders_into_codex_home(self):
        root, env = self.codex_env()
        result = self.run_agents(env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((root / 'AGENTS.md').read_bytes(), (SRC / 'codex/AGENTS.md').read_bytes())
        self.assertEqual((root / 'rules/git.rules').read_bytes(), (SRC / 'codex/rules/git.rules').read_bytes())
        self.assertEqual((root / 'skills/next/SKILL.md').read_bytes(), (self.pi / 'skills/next/SKILL.md').read_bytes())
        self.assertEqual(list(root.rglob('claude-frontmatter.txt')), [])
        self.assertNotIn('context: fork', (root / 'skills/next/SKILL.md').read_text())
        self.assertIn('bereits aktuell', self.run_agents(env=env).stdout)

    def test_codex_skill_frontmatter_within_limits(self):
        root, env = self.codex_env()
        self.run_agents(env=env)
        skills = list((root / 'skills').glob('*/SKILL.md'))
        self.assertTrue(skills)
        for path in skills:
            head = path.read_text().split('---')[1]
            keys = {line.split(':')[0] for line in head.splitlines() if re.match(r'^[a-z-]+:', line)}
            self.assertEqual(keys, {'name', 'description'}, path)
            self.assertLessEqual(len(re.search(r'^name: (.*)$', head, re.M).group(1)), 64, path)
            self.assertLessEqual(len(re.search(r'^description: (.*)$', head, re.M).group(1)), 1024, path)

    def test_no_codex_target_without_codex_root_or_binary(self):
        result = self.run_agents()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.codex.exists())
        self.assertNotIn('codex', self.run_agents('--status').stdout)

    def test_codex_binary_in_path_activates_default_root(self):
        bindir = self.home / 'bin'
        bindir.mkdir()
        (bindir / 'codex').write_text('#!/bin/sh\n')
        (bindir / 'codex').chmod(0o755)
        env = dict(self.env, PATH=str(bindir) + os.pathsep + self.env['PATH'])
        self.assertEqual(self.run_agents(env=env).returncode, 0)
        self.assertTrue((self.codex / 'AGENTS.md').is_file())

    def test_codex_unmanaged_files_survive_backup(self):
        root, env = self.codex_env()
        unmanaged = {'config.toml': b'model = "x"\n', 'auth.json': b'{"k": 1}\n', 'rules/default.rules': b'allow\n'}
        for rel, data in unmanaged.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_bytes(data)
        (root / 'AGENTS.md').write_text('hand-maintained\n')
        result = self.run_agents('--backup', env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        for rel, data in unmanaged.items():
            self.assertEqual((root / rel).read_bytes(), data, rel)
        self.assertEqual((root / 'AGENTS.md').read_bytes(), (SRC / 'codex/AGENTS.md').read_bytes())

    def test_status_reports_codex_drift_and_foreign_skills_but_not_synced(self):
        root, env = self.codex_env()
        self.run_agents(env=env)
        (root / 'AGENTS.md').write_text('local\n')
        for name in ('inbox', 'synced'):
            (root / 'skills' / name).mkdir()
        before = self.tree()
        result = self.run_agents('--status', env=env)
        self.assertIn('[modified] codex: AGENTS.md', result.stdout)
        self.assertIn('[ok] codex: rules/git.rules', result.stdout)
        self.assertIn('[foreign] codex: skills/inbox', result.stdout)
        self.assertNotIn('synced', result.stdout)
        self.assertEqual(self.tree(), before)


class CodexSourceTests(unittest.TestCase):
    """Static checks of the Codex source files in agent-config/codex."""
    CODEX = SRC / 'codex'

    def decisions(self):
        rules = []

        def prefix_rule(pattern, decision=None, **_):
            rules.append((pattern, decision))

        exec((self.CODEX / 'rules/git.rules').read_text(), {'prefix_rule': prefix_rule})
        return rules

    def decision(self, command):
        order = {'allow': 0, 'prompt': 1, 'forbidden': 2}
        found = [d for pattern, d in self.decisions() if self.matches(pattern, command.split())]
        return max(found, key=order.__getitem__) if found else None

    @staticmethod
    def matches(pattern, tokens):
        if len(tokens) < len(pattern):
            return False
        return all(tok in (alt if isinstance(alt, list) else [alt]) for alt, tok in zip(pattern, tokens))

    def test_git_rules_forbid_push_merge_rebase_and_trackers(self):
        for command in ('git push origin main', 'git push --force', 'git push -u origin x', 'git merge x',
                        'git rebase main', 'gh pr create', 'gh pr merge 1', 'gh pr close 1', 'gh issue create', 'gh issue close 1',
                        'glab mr create', 'glab mr merge 1', 'glab issue create'):
            self.assertEqual(self.decision(command), 'forbidden', command)

    def test_git_rules_forbid_irreversible_git_writes(self):
        for command in ('git reset --hard', 'git reset HEAD~1', 'git clean -fd', 'git commit --amend',
                        'git commit --no-verify -m x'):
            self.assertEqual(self.decision(command), 'forbidden', command)

    def test_git_rules_leave_tracker_reads_alone(self):
        for command in ('gh pr view 1', 'gh pr list', 'gh pr diff 1', 'gh issue view 1', 'gh issue list',
                        'glab mr view 1', 'glab issue list', 'glab auth status'):
            self.assertIsNone(self.decision(command), command)

    def test_git_rules_prompt_for_commit_and_leave_the_rest(self):
        self.assertEqual(self.decision('git commit -m x'), 'prompt')
        for command in ('git status', 'git diff', 'git switch -c x', 'git log --oneline'):
            self.assertIsNone(self.decision(command), command)

    def test_agents_md_uses_dollar_names_and_agent_dir(self):
        text = (self.CODEX / 'AGENTS.md').read_text()
        self.assertIn('$next', text)
        self.assertIn('.agent/plan.md', text)
        self.assertIn('.agent/ROADMAP.md', text)
        self.assertIn('.agent/notes.md', text)
        self.assertNotIn('.agent-plan.md', text)
        self.assertNotIn('`/next`', text)

    def test_agents_md_follows_pi_path_and_bounds_next_all_exception(self):
        text = (self.CODEX / 'AGENTS.md').read_text()
        self.assertIn('pi', text)
        self.assertIn('Feature-Branch', text)
        self.assertIn('kein Push', text)
        self.assertIn('git commit', text)


if __name__ == '__main__':
    unittest.main()
