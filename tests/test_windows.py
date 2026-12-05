"""Portable checks for the WSL wrapper and optional PowerShell behavior suite."""
from html.parser import HTMLParser
from urllib.parse import urlsplit
import re
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class WindowsSetupTests(unittest.TestCase):
    def test_wsl_wrapper_preserves_arguments_and_exit_status(self):
        with tempfile.TemporaryDirectory(prefix="windows wrapper ") as temporary:
            directory = Path(temporary)
            wrapper = directory / "repo with spaces" / "install.sh"
            wrapper.parent.mkdir()
            shutil.copy(ROOT / "windows/install.sh", wrapper)
            capture = directory / "args.json"
            programs = {
                "wslpath": '#!/usr/bin/env python3\nimport os\nprint(os.environ["WINDOWS_TEST_PATH"])\n',
                "powershell.exe": '#!/usr/bin/env python3\nimport json,os,sys\njson.dump(sys.argv[1:],open(os.environ["WINDOWS_TEST_CAPTURE"],"w"))\nsys.exit(17)\n',
            }
            for name, content in programs.items():
                path = directory / name
                path.write_text(content)
                path.chmod(0o755)
            for windows_path in (r"C:\repo with spaces\windows\install.ps1", r"\\wsl.localhost\Fedora\home\user\repo with spaces\windows\install.ps1"):
                env = dict(os.environ, PATH=f"{directory}:{os.environ['PATH']}", WINDOWS_TEST_PATH=windows_path, WINDOWS_TEST_CAPTURE=str(capture))
                result = subprocess.run(["bash", str(wrapper), "-DryRun", "-Distro", "Fedora Test", "-Backup", "-NoAutostart"], env=env, capture_output=True, text=True)
                self.assertEqual(result.returncode, 17, result.stderr)
                self.assertEqual(json.loads(capture.read_text()), ["-NoLogo", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", windows_path, "-DryRun", "-Distro", "Fedora Test", "-Backup", "-NoAutostart"])

    def test_winget_manifest_schema(self):
        rows = [line.split("\t") for line in (ROOT / "manifests/winget.tsv").read_text().splitlines() if line.strip() and not line.startswith("#")]
        self.assertTrue(all(len(row) == 3 and all(row) for row in rows), rows)
        names = [row[0] for row in rows]
        self.assertEqual(len(names), len(set(names)))
        self.assertLessEqual({row[1] for row in rows}, {"base", "vs"})
        base = {row[0] for row in rows if row[1] == "base"}
        self.assertEqual(base, {"wezterm", "zed", "vscode", "glazewm", "zebar", "flow", "powershell", "git", "dotnet-sdk", "ollama", "claude-code"})
        self.assertEqual([row[0] for row in rows if row[1] == "vs"], ["visualstudio"])

    @unittest.skipUnless(shutil.which("pwsh"), "PowerShell fehlt")
    def test_powershell_installer(self):
        pester = subprocess.run(
            ["pwsh", "-NoProfile", "-Command", 'if (Get-Module -ListAvailable Pester | Where-Object Version -ge ([version]"5.0")) { exit 0 } else { exit 1 }'],
            capture_output=True, text=True,
        )
        if pester.returncode != 0:
            self.skipTest("Pester 5 fehlt")
        result = subprocess.run(["pwsh", "-NoProfile", "-File", str(ROOT / "windows/check.ps1")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.skipUnless(shutil.which("nvim"), "Neovim für Lua-Verhaltenstest fehlt")
    def test_wezterm_windows_domains(self):
        result = subprocess.run(["nvim", "--headless", "-u", "NONE", "-i", "NONE", "-l", "windows/tests/wezterm.lua"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_zebar_json(self):
        for name in ("settings.json", "zpack.json"):
            json.loads((ROOT / "windows/zebar" / name).read_text())

    def test_zebar_local_resources_are_served(self):
        directory = ROOT / "windows/zebar"
        widget = json.loads((directory / "zpack.json").read_text())["widgets"][0]
        resources = {widget["htmlPath"]}

        class Resources(HTMLParser):
            def handle_starttag(self, tag, attrs):
                for name, value in attrs:
                    if name in ("src", "href") and value:
                        url = urlsplit(value)
                        if not url.scheme and not url.netloc and url.path:
                            resources.add(url.path)

        Resources().feed((directory / widget["htmlPath"]).read_text())
        for resource in resources:
            self.assertTrue((directory / resource).is_file(), resource)
            self.assertIn(resource, widget["includeFiles"])

    def test_close_binding(self):
        config = (ROOT / "windows/glazewm/config.yaml").read_text()
        self.assertIn("color: '#7aa2f7'", config)
        bindings = re.findall(r"- commands: \[(.*?)\]\s+bindings: \[(.*?)\]", config)
        close = [command for command, keys in bindings if "'lalt+q'" in keys]
        self.assertEqual(close, ["'close'"])

    def test_zebar_uses_tokyo_night_and_ioskeley(self):
        styles = (ROOT / "windows/zebar/style.css").read_text()
        self.assertIn("'IoskeleyMonoTerm Nerd Font Mono'", styles)
        self.assertIn("background: #1a1b26", styles)
        self.assertIn("background: #7aa2f7", styles)


if __name__ == "__main__":
    unittest.main()
