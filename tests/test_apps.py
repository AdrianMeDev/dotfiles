#!/usr/bin/env python3
"""Tests for scripts/apps.sh with mocked installers, package manager, mise and ollama; nothing is installed."""
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_tools import CONFIG, ModuleTestCase  # noqa: E402

CLAUDE = 'upstream claude https://claude.ai/install.sh bash'
PI_INSTALL = f'mise[{CONFIG}] exec -- npm install -g @earendil-works/pi-coding-agent'
PI_RESHIM = f'mise[{CONFIG}] reshim'
OLLAMA = 'upstream ollama https://ollama.com/install.sh sh'
PULL = 'ollama pull qwen2.5-coder:7b-base'
REPO = Path(__file__).resolve().parents[1]
EXTENSIONS = (REPO / 'vscode-config/extensions.txt').read_text(encoding='utf-8').split()
KEY_URL = 'https://packages.microsoft.com/keys/microsoft.asc'
KEY_FPR = 'BC528686B50D79E339D3721CEB3E94ADBE1229CF'
INSTALL_ALL = [f'code install {ext}' for ext in EXTENSIONS]
MOCKS = '''
# Installing ollama (package or upstream script) makes the binary available, like the real thing.
upstream_installer() { printf "upstream %s %s %s\\n" "$1" "$2" "$3" >> "$CMD_LOG"; [[ $1 != ollama ]] || ollama() { printf "ollama %s\\n" "$*" >> "$CMD_LOG"; }; }
pkg_install() { printf "pkg_install %s\\n" "$*" >> "$CMD_LOG"; code() { _code "$@"; }; ollama() { printf "ollama %s\\n" "$*" >> "$CMD_LOG"; }; }
mise() { printf "mise[%s] %s\\n" "${MISE_GLOBAL_CONFIG_FILE:-}" "$*" >> "$CMD_LOG"; }
install_wezterm() { printf "wezterm\\n" >> "$CMD_LOG"; }
sudo() { printf "sudo %s\\n" "$*" >> "$CMD_LOG"; if [[ $1 == tee ]]; then "$@" >/dev/null; fi; }
# `code` fake: lists $CODE_INSTALLED, logs installs; it exists once pkg_install ran.
# Key download and gpg fake: the key's primary fingerprint comes from $KEY_FPR.
WORK_DIR=$HOME/work; mkdir -p "$WORK_DIR"
download() { printf "download %s\\n" "$1" >> "$CMD_LOG"; : > "$2"; }
gpg() { printf "pub:-:4096:1:EB3E94ADBE1229CF:::::\\nfpr:::::::::%s:\\n" "$KEY_FPR"; }
_code() { case "$1" in --list-extensions) printf "%s\\n" ${CODE_INSTALLED:-} ;; --install-extension) printf "code install %s\\n" "$2" >> "$CMD_LOG" ;; esac; }
'''


class AppsTests(ModuleTestCase):
    def setUp(self):
        super().setUp()
        self.repo_file = self.base / 'vscode.repo'
        self.env.update(DOT_TEST='1', VSCODE_REPO_FILE=str(self.repo_file), KEY_FPR=KEY_FPR)
        self.key = [f'download {KEY_URL}', f'sudo rpm --import {self.base}/work/microsoft.asc']

    def fedora_vscode(self):
        return [*self.key, f'sudo tee {self.repo_file}', 'pkg_install code']

    def apps(self, mocks='', **kwargs):
        # Only functions defined here count as installed binaries, never host ones.
        isolated = 'have() { declare -F "$1" >/dev/null 2>&1; }\n' + MOCKS + mocks
        return self.call('install_apps', isolated, **kwargs)

    def ok(self, *args, **kwargs):
        result, commands = self.apps(*args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result, commands

    def test_desktop_installs_agents_and_gui_apps(self):
        _, commands = self.ok()
        self.assertEqual(commands, [CLAUDE, PI_INSTALL, PI_RESHIM, 'wezterm',
                                    'upstream zed https://zed.dev/install.sh sh',
                                    *self.fedora_vscode(), *INSTALL_ALL])

    def test_headless_installs_cli_agents_only(self):
        result, commands = self.ok(profile='headless')
        self.assertEqual(commands, [CLAUDE, PI_INSTALL, PI_RESHIM])
        self.assertIn('headless', result.stdout)

    def test_vscode_repo_file_points_to_microsoft(self):
        self.ok()
        repo = self.repo_file.read_text()
        self.assertIn('[code]', repo)
        self.assertIn('baseurl=https://packages.microsoft.com/yumrepos/vscode', repo)
        self.assertIn('gpgcheck=1', repo)

    def test_vscode_repo_file_uses_pinned_key(self):
        self.ok()
        self.assertIn(f'gpgkey={KEY_URL}', self.repo_file.read_text())

    def test_wrong_key_fingerprint_aborts_before_import(self):
        self.env['KEY_FPR'] = '0' * 40
        result, commands = self.apps()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('unerwarteten Fingerprint', result.stderr)
        self.assertNotIn(self.key[1], commands)
        self.assertFalse(self.repo_file.exists())
        self.assertNotIn('pkg_install code', commands)

    def test_repo_path_override_needs_dot_test(self):
        mocks = '_vscode_repo_path >> "$CMD_LOG"; exit 0'
        _, commands = self.ok(mocks=mocks)
        self.assertEqual(commands, [str(self.repo_file)])
        self.log.unlink()
        del self.env['DOT_TEST']
        _, commands = self.ok(mocks=mocks)
        self.assertEqual(commands, ['/etc/yum.repos.d/vscode.repo'])

    def test_vscode_uses_aur_on_arch(self):
        _, commands = self.ok(family='arch', mocks='zeditor() { :; }')
        self.assertEqual(commands[4:], ['pkg_install aur:visual-studio-code-bin', *INSTALL_ALL])

    def test_vscode_is_skipped_on_debian(self):
        result, commands = self.ok(family='debian')
        self.assertFalse([c for c in commands if 'code' in c], commands)
        self.assertIn('kein Paket', result.stdout)

    def test_existing_vscode_and_repo_are_kept(self):
        self.repo_file.write_text('x')
        _, commands = self.ok(mocks='code() { _code "$@"; }')
        self.assertEqual(commands[5:], INSTALL_ALL)
        self.assertNotIn('pkg_install code', commands)
        self.assertFalse([c for c in commands if c in self.key], commands)

    def test_existing_repo_skips_key_and_repo_write(self):
        self.repo_file.write_text('x')
        _, commands = self.ok()
        self.assertEqual(commands[5:], ['pkg_install code', *INSTALL_ALL])

    def test_only_missing_extensions_are_installed_case_insensitively(self):
        installed = ' '.join(ext.upper() for ext in EXTENSIONS[:-1])
        _, commands = self.ok(mocks=f'code() {{ _code "$@"; }}\nCODE_INSTALLED="{installed}"')
        self.assertEqual(commands[-1], f'code install {EXTENSIONS[-1]}')
        self.assertEqual(len([c for c in commands if c.startswith('code install')]), 1)

    def test_complete_extensions_install_nothing(self):
        result, commands = self.ok(mocks=f'code() {{ _code "$@"; }}\nCODE_INSTALLED="{" ".join(EXTENSIONS)}"')
        self.assertFalse([c for c in commands if c.startswith('code install')])
        self.assertIn('vollständig', result.stdout)

    def test_headless_skips_vscode(self):
        _, commands = self.ok(profile='headless')
        self.assertFalse([c for c in commands if 'code' in c or c in self.key])

    def test_failing_extension_install_propagates_after_trying_all(self):
        mocks = '_code() { [[ $1 != --install-extension ]] || { printf "code install %s\\n" "$2" >> "$CMD_LOG"; return 6; }; }'
        result, commands = self.apps(mocks=mocks)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual([c for c in commands if c.startswith('code install')], INSTALL_ALL)

    def test_failing_vscode_install_propagates(self):
        result, commands = self.apps(mocks='pkg_install() { [[ $1 != code ]] || return 8; }')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse([c for c in commands if c.startswith('code install')])

    def test_claude_installer_can_use_mise_shims_before_stow(self):
        self.env.pop('MISE_GLOBAL_CONFIG_FILE', None)
        self.assertFalse((self.base / '.config/mise/config.toml').exists())
        jq = self.base / 'jq'
        jq.write_text(
            '#!/usr/bin/env bash\n'
            '[[ ${MISE_GLOBAL_CONFIG_FILE:-} == "$REPO_DIR/mise/.config/mise/config.toml" ]] || exit 1\n'
            'printf "jq configured\\n" >> "$CMD_LOG"\n'
        )
        jq.chmod(0o755)
        mocks = '''
source "$REPO_DIR/scripts/common.sh"
have() { declare -F "$1" >/dev/null 2>&1; }
WORK_DIR=$HOME
download() { printf 'jq --version\\n' > "$2"; }
pi() { :; }
'''
        _, commands = self.ok(mocks=mocks, profile='headless')
        self.assertEqual(commands, ['jq configured'])

    def test_installed_agents_are_kept(self):
        _, commands = self.ok(mocks='claude() { :; }\npi() { :; }', profile='headless')
        self.assertEqual(commands, [])

    def test_installed_claude_does_not_skip_pi(self):
        _, commands = self.ok(mocks='claude() { :; }', profile='headless')
        self.assertEqual(commands, [PI_INSTALL, PI_RESHIM])

    def test_no_ollama_without_extra(self):
        for family in ('arch', 'fedora', 'debian'):
            with self.subTest(family=family):
                self.log.unlink(missing_ok=True)
                _, commands = self.ok(profile='headless', family=family)
                self.assertFalse([c for c in commands if 'ollama' in c], commands)

    def test_ollama_extra_uses_package_on_arch(self):
        _, commands = self.ok(profile='headless', extras='ollama', family='arch')
        self.assertEqual(commands[3:], ['pkg_install ollama'])

    def test_ollama_extra_uses_upstream_installer_elsewhere(self):
        for family in ('fedora', 'debian'):
            with self.subTest(family=family):
                self.log.unlink(missing_ok=True)
                _, commands = self.ok(profile='headless', extras='ollama', family=family)
                self.assertEqual(commands[3:], [OLLAMA])

    def test_ollama_extra_does_not_pull_models(self):
        _, commands = self.ok(profile='headless', extras='ollama')
        self.assertNotIn(PULL, commands)

    def test_ollama_models_extra_installs_and_pulls(self):
        _, commands = self.ok(profile='headless', extras='ollama,ollama-models')
        self.assertEqual(commands[3:], [OLLAMA, PULL])

    def test_ollama_models_extra_alone_installs_ollama(self):
        _, commands = self.ok(profile='headless', extras='ollama-models', family='arch')
        self.assertEqual(commands[3:], ['pkg_install ollama', PULL])

    def test_installed_ollama_is_kept_but_models_are_pulled(self):
        mocks = 'ollama() { printf "ollama %s\\n" "$*" >> "$CMD_LOG"; }'
        _, commands = self.ok(mocks=mocks, profile='headless', extras='ollama-models')
        self.assertEqual(commands[3:], [PULL])

    def test_models_come_from_environment_override(self):
        _, commands = self.ok(mocks='OLLAMA_MODELS="a:1 b:2"', profile='headless', extras='ollama-models')
        self.assertEqual(commands[-2:], ['ollama pull a:1', 'ollama pull b:2'])

    def test_extras_apply_to_desktop_too(self):
        _, commands = self.ok(mocks='zeditor() { :; }', extras='ollama-models', family='arch')
        self.assertIn('pkg_install ollama', commands)
        self.assertIn(PULL, commands)
        self.assertIn('wezterm', commands)

    def test_dry_run_executes_nothing(self):
        result, commands = self.ok(dry_run=1, extras='ollama-models', family='arch')
        # Installers are mocked and still logged; mise and ollama must never run.
        self.assertFalse([c for c in commands if c.startswith(('mise', 'ollama '))], commands)
        self.assertIn('mise exec -- npm install -g @earendil-works/pi-coding-agent', result.stdout)
        self.assertIn('ollama pull qwen2.5-coder:7b-base', result.stdout)
        self.assertFalse([c for c in commands if c.startswith('code install')], commands)
        self.assertIn('code --install-extension vscodevim.vim', result.stdout)
        self.assertFalse(list(self.base.glob('dotfiles.*')))

    def test_dry_run_on_fedora_writes_no_repo(self):
        result, commands = self.ok(dry_run=1)
        self.assertFalse(self.repo_file.exists())
        self.assertIn('_vscode_import_key', result.stdout)
        self.assertIn('_vscode_repo_file', result.stdout)
        self.assertFalse([c for c in commands if c in self.key], commands)

    def test_failing_pi_install_propagates(self):
        result, commands = self.apps(mocks='mise() { return 7; }', profile='headless')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(commands, [CLAUDE])

    def test_failing_claude_installer_propagates(self):
        result, commands = self.apps(mocks='upstream_installer() { return 5; }', profile='headless')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(commands, [])

    def test_failing_model_pull_propagates(self):
        result, _ = self.apps(mocks='ollama() { return 9; }', profile='headless', extras='ollama-models')
        self.assertNotEqual(result.returncode, 0)

    def test_failing_ollama_installer_propagates(self):
        mocks = 'upstream_installer() { [[ $1 != ollama ]] || return 4; }'
        result, _ = self.apps(mocks=mocks, profile='headless', extras='ollama')
        self.assertNotEqual(result.returncode, 0)


class GithubAssetTests(ModuleTestCase):
    def run_github_asset(self, release_data, asset_bytes=b'payload', pattern=r'app-.*\.AppImage'):
        (self.base / 'release.json').write_text(json.dumps(release_data))
        (self.base / 'asset.bin').write_bytes(asset_bytes)
        script = f'''
set -Eeuo pipefail
source "$REPO_DIR/scripts/common.sh"
WORK_DIR="$HOME/work"
mkdir -p "$WORK_DIR"
download() {{
    printf 'download %s %s\\n' "$1" "$2" >> "$CMD_LOG"
    if [[ $1 == https://api.github.com/repos/* ]]; then
        cp "$HOME/release.json" "$2"
    else
        cp "$HOME/asset.bin" "$2"
    fi
}}
github_asset owner/repo {shlex.quote(pattern)} "$WORK_DIR/out.bin"
'''
        result = subprocess.run(['bash', '-c', script], cwd=self.base, env=self.env,
                                stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
        commands = self.log.read_text().splitlines() if self.log.exists() else []
        return result, commands

    def test_valid_sha256_digest_succeeds(self):
        payload = b'valid-appimage-binary'
        digest = 'sha256:' + hashlib.sha256(payload).hexdigest()
        release = {
            'prerelease': False,
            'draft': False,
            'assets': [{
                'name': 'app-1.0.AppImage',
                'browser_download_url': 'https://example.com/app-1.0.AppImage',
                'digest': digest,
            }],
        }
        result, commands = self.run_github_asset(release, asset_bytes=payload)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((self.base / 'work/out.bin').read_bytes(), payload)
        self.assertNotIn('Hinweis:', result.stdout)
        self.assertEqual(commands[0], f'download https://api.github.com/repos/owner/repo/releases/latest {self.base}/work/release.json')
        self.assertEqual(commands[1], f'download https://example.com/app-1.0.AppImage {self.base}/work/out.bin')

    def test_digest_mismatch_is_rejected(self):
        release = {
            'prerelease': False,
            'draft': False,
            'assets': [{
                'name': 'app-1.0.AppImage',
                'browser_download_url': 'https://example.com/app-1.0.AppImage',
                'digest': 'sha256:' + '0' * 64,
            }],
        }
        result, _ = self.run_github_asset(release, asset_bytes=b'tampered-binary')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('SHA-256-Prüfung fehlgeschlagen.', result.stderr)

    def test_prerelease_and_draft_are_rejected(self):
        base_asset = {'name': 'app-1.0.AppImage', 'browser_download_url': 'https://example.com/app-1.0.AppImage'}
        for flags in ({'prerelease': True, 'draft': False}, {'prerelease': False, 'draft': True}):
            with self.subTest(flags=flags):
                result, _ = self.run_github_asset({**flags, 'assets': [base_asset]})
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('Kein stabiles Release.', result.stderr)

    def test_ambiguous_or_missing_asset_is_rejected(self):
        assets_cases = [
            [],
            [
                {'name': 'app-1.0.AppImage', 'browser_download_url': 'https://example.com/1'},
                {'name': 'app-2.0.AppImage', 'browser_download_url': 'https://example.com/2'},
            ],
        ]
        for assets in assets_cases:
            with self.subTest(count=len(assets)):
                result, _ = self.run_github_asset({'prerelease': False, 'draft': False, 'assets': assets})
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('Kein eindeutiges stabiles Release', result.stderr)

    def test_missing_digest_prints_notice_and_succeeds(self):
        payload = b'unsigned-binary'
        release = {
            'prerelease': False,
            'draft': False,
            'assets': [{
                'name': 'app-1.0.AppImage',
                'browser_download_url': 'https://example.com/app-1.0.AppImage',
            }],
        }
        result, _ = self.run_github_asset(release, asset_bytes=payload)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('Hinweis: Upstream liefert keinen SHA-256-Digest; Download ist HTTPS-gesichert.', result.stdout)
        self.assertEqual((self.base / 'work/out.bin').read_bytes(), payload)


if __name__ == '__main__':
    unittest.main()
