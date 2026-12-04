#!/usr/bin/env python3
"""Tests for the unified theme contract (theme/tokens.toml) and tool parity."""
from pathlib import Path
import configparser
import json
import plistlib
import re
import shlex
import subprocess
import tomllib
import unittest
from xml.etree import ElementTree

REPO = Path(__file__).resolve().parents[1]
HEX = re.compile(r'^#[0-9a-f]{6}$')
HEX_IN_TEXT = re.compile(r'#[0-9a-fA-F]{6}\b')

PALETTE_KEYS = {
    'bg', 'bg_dark', 'bg_highlight', 'fg', 'fg_dark', 'comment', 'border', 'border_active',
    'red', 'orange', 'yellow', 'green', 'teal', 'cyan', 'blue', 'blue_bright', 'magenta',
}
DIFF_KEYS = {'add', 'change', 'delete', 'text'}

# Documented deviations from the contract. Every entry says why the tool does
# not (or cannot) carry the token itself. Tests must not silently skip a token.
EXCEPTIONS = {
    'window.opacity': 'Owned by the terminal emulator (WezTerm/Windows Terminal); tmux, Starship, '
                      'fzf and zsh draw on the terminal background and inherit its opacity.',
    'window.blur': 'Compositor/terminal feature; CLI tools cannot configure blur.',
    'window.blur.wezterm': 'Blur radius/passes are compositor-owned on Linux; WezTerm only gets '
                           'opacity here and is not given blur settings.',
    'window.blur.neovim': 'Neovim runs inside the terminal and inherits its blur and opacity.',
    'font.neovim': 'Neovim runs inside the terminal and inherits its font and size.',
    'font.size.ui_bar': 'ui (15) applies to Zed UI only.',
    'vscode.font.size.ui': 'VS Code has no UI font size setting (only window.zoomLevel, which scales '
                           'everything); ui (15) applies to Zed UI only.',
    'vscode.window.blur': 'VS Code cannot blur or make its window transparent; the Tokyo Night '
                          'theme stays opaque, so window.opacity and window.blur have no VS Code carrier.',
    'font': 'Fonts and sizes are set by the terminal; CLI/TUI tools inherit them.',
    'border': 'Rounded borders only apply where the tool supports them (fzf --border=rounded); '
              'tmux draws plain pane borders and Starship has none.',
    'lazygit.background': 'lazygit sets no background colors except selection; the terminal '
                          'background and opacity show through.',
    'btop.background': 'btop runs with theme_background = False so the terminal background shows '
                       'through; main_bg only documents bg.',
    'yazi.background': 'yazi only paints highlight/mode backgrounds; the terminal background and '
                       'opacity show through.',
    'claude.theme': 'Claude Code only offers built-in themes; "dark-ansi" uses the terminal ANSI '
                    'palette, so Tokyo Night comes from the terminal (WezTerm) and no hex values '
                    'can be set in Claude Code itself.',
    'glazewm.border_width': 'Windows (DWM) draws a fixed 1px window border; GlazeWM cannot set '
                            'border.width, so only the colors carry the token.',
    'glazewm.corner_radius': 'DWM only knows rounded/square/small_rounded corners, no radius in px; '
                             'style "rounded" stands in for border.radius.',
    'glazewm.blur': 'GlazeWM has no blur; Acrylic is enabled in WezTerm (win32_system_backdrop) only.',
    'glazewm.opacity': 'GlazeWM transparency is off: it applies to every window and stacks with the '
                       'own window.opacity of WezTerm and Zed (0.75 * 0.75 = 0.56).',
    'zebar.opacity': 'The bar mirrors Waybar and stays opaque (bg), so no alpha_hex is applied.',
    'starship.foreground': 'Starship palette foreground uses fg_dark, matching the tmux/fzf text color.',
}


def load_tokens():
    with open(REPO / 'theme/tokens.toml', 'rb') as handle:
        return tomllib.load(handle)


def read(path):
    return (REPO / path).read_text(encoding='utf-8')


def jsonc(text):
    text = re.sub(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*[\s\S]*?\*/',
                  lambda m: m[0] if m[0].startswith('"') else '', text)
    text = re.sub(r'"(?:\\.|[^"\\])*"|,\s*(?=[}\]])',
                  lambda m: m[0] if m[0].startswith('"') else '', text)
    return json.loads(text)


def hexes(text):
    return {h.lower() for h in HEX_IN_TEXT.findall(text)}


def parse_lua_config(text):
    """Return {'general.border_size': 2, ...} from the hl.config({...}) Lua table (line based)."""
    text = re.sub(r'--[^\n]*', '', text)
    start = re.search(r'hl\.config\(\{', text)
    if not start:
        raise ValueError('no hl.config table')
    values, path = {}, []
    for line in text[start.end():].splitlines():
        line = line.strip().rstrip(',')
        if opened := re.fullmatch(r'(\w+)\s*=\s*\{', line):
            path.append(opened[1])
        elif re.fullmatch(r'\}\)?', line):
            if not path:
                break
            path.pop()
        elif pair := re.fullmatch(r'(\w+)\s*=\s*(.+)', line):
            raw = pair[2].strip()
            if raw in ('true', 'false'):
                value = raw == 'true'
            elif raw.startswith('"'):
                value = raw.strip('"')
            else:
                value = raw
                if re.fullmatch(r'0x[0-9a-fA-F]{8}', raw) or re.fullmatch(r'-?\d+', raw):
                    value = int(raw, 0)
                elif re.fullmatch(r'-?\d*\.\d+', raw):
                    value = float(raw)
            values['.'.join(path + [pair[1]])] = value
    return values


def lua_color(value):
    """Normalise 0xAARRGGBB or rgba(RRGGBBAA) to '#rrggbb' (alpha must be opaque)."""
    if isinstance(value, int):
        argb = f'{value:08x}'
        alpha, rgb = argb[:2], argb[2:]
    else:
        match = re.fullmatch(r'rgba\(([0-9a-fA-F]{6})([0-9a-fA-F]{2})\)', value)
        rgb, alpha = match[1].lower(), match[2].lower()
    assert alpha == 'ff', alpha
    return f'#{rgb}'


class TokenContractTests(unittest.TestCase):
    def setUp(self):
        self.tokens = load_tokens()

    def test_palette_schema(self):
        palette = self.tokens['palette']
        self.assertEqual(set(palette), PALETTE_KEYS)
        for key, value in palette.items():
            self.assertRegex(value, HEX, key)

    def test_diff_schema(self):
        diff = self.tokens['diff']
        self.assertEqual(set(diff), DIFF_KEYS)
        for key, value in diff.items():
            self.assertRegex(value, HEX, key)

    def test_fonts_and_sizes(self):
        font = self.tokens['font']
        self.assertEqual(font['editor_family'], 'Ioskeley Mono')
        self.assertEqual(font['terminal_family'], 'IoskeleyMonoTerm Nerd Font Mono')
        sizes = font['size']
        self.assertEqual(set(sizes), {'editor', 'terminal', 'ui', 'bar'})
        for key, value in sizes.items():
            self.assertIsInstance(value, int, key)
            self.assertGreater(value, 0, key)

    def test_opacity_matches_alpha_hex(self):
        window = self.tokens['window']
        self.assertEqual(window['opacity'], 0.75)
        self.assertEqual(window['alpha_hex'], f"{round(window['opacity'] * 255):02x}")
        self.assertEqual(window['alpha_hex'], 'bf')

    def test_blur_and_border(self):
        blur = self.tokens['window']['blur']
        self.assertIs(blur['enabled'], True)
        self.assertGreater(blur['radius'], 0)
        self.assertGreater(blur['passes'], 0)
        border = self.tokens['border']
        self.assertGreater(border['width'], 0)
        self.assertGreater(border['radius'], 0)
        self.assertEqual(border['style'], 'rounded')

    def test_exceptions_are_documented(self):
        for key, reason in EXCEPTIONS.items():
            self.assertTrue(reason.strip(), key)


class ParityTests(unittest.TestCase):
    def setUp(self):
        self.palette = load_tokens()['palette']
        self.allowed = {v.lower() for v in self.palette.values()}

    def assert_colors_in_contract(self, path):
        unknown = hexes(read(path)) - self.allowed
        self.assertEqual(unknown, set(), f'{path}: colors outside theme/tokens.toml')

    def test_bat(self):
        self.assertEqual(shlex.split(read('bat/.config/bat/config')),
                         ['--theme=tokyonight_night'])
        path = 'bat/.config/bat/themes/tokyonight_night.tmTheme'
        theme = plistlib.loads(read(path).encode())
        self.assertEqual(theme['name'], 'tokyonight_night')
        self.assert_colors_in_contract(path)
        p = self.palette
        self.assertEqual(theme['settings'][0]['settings'], {
            'background': p['bg'], 'foreground': p['fg'], 'caret': p['fg'],
            'invisibles': p['border'], 'lineHighlight': p['bg_highlight'],
            'selection': p['bg_highlight'], 'gutter': p['bg'],
            'gutterForeground': p['comment'],
        })
        scopes = {scope.strip(): rule['settings']['foreground']
                  for rule in theme['settings'][1:] for scope in rule['scope'].split(',')}
        expected = {
            'comment': 'comment', 'string': 'green', 'constant.numeric': 'orange',
            'keyword': 'magenta', 'keyword.operator': 'cyan', 'entity.name.function': 'blue',
            'entity.name.type': 'cyan', 'variable': 'fg', 'variable.parameter': 'yellow',
            'entity.name.tag': 'red', 'entity.other.attribute-name': 'yellow',
            'punctuation': 'fg_dark', 'invalid': 'red', 'markup.heading': 'blue',
            'markup.inserted': 'green', 'markup.deleted': 'red', 'markup.changed': 'yellow',
        }
        for scope, token in expected.items():
            self.assertEqual(scopes[scope], p[token], scope)

    def test_delta(self):
        # Let Git parse quoting: unquoted hex colors would become comments.
        result = subprocess.run(['git', 'config', '--file', str(REPO / 'git/.gitconfig'),
                                 '--null', '--list'], check=True, capture_output=True, text=True)
        config = dict(entry.split('\n', 1) for entry in result.stdout.split('\0') if entry)
        self.assertEqual(config['core.pager'], 'delta')
        self.assertEqual(config['interactive.difffilter'], 'delta --color-only')
        p, d = self.palette, load_tokens()['diff']
        expected = {
            'dark': 'true', 'navigate': 'true', 'syntax-theme': 'tokyonight_night',
            'minus-style': f"syntax {d['delete']}",
            'minus-emph-style': f"syntax {d['text']}",
            'plus-style': f"syntax {d['add']}",
            'plus-emph-style': f"syntax {d['text']}",
            'zero-style': f"syntax {p['bg']}",
            'hunk-header-style': f"{p['blue']} {d['change']}",
            'hunk-header-decoration-style': f"{p['border']} box",
            'line-numbers': 'true',
            'line-numbers-minus-style': f"{p['red']} {d['delete']}",
            'line-numbers-plus-style': f"{p['green']} {d['add']}",
            'line-numbers-zero-style': f"{p['comment']} {p['bg']}",
            'line-numbers-left-style': p['comment'],
            'line-numbers-right-style': p['comment'],
        }
        self.assertEqual({key.removeprefix('delta.'): value for key, value in config.items()
                          if key.startswith('delta.')}, expected)
        self.assertEqual(hexes(read('git/.gitconfig')) - self.allowed - set(d.values()), set())

    def test_tmux(self):
        text = read('tmux/.config/tmux/tmux.conf')
        self.assert_colors_in_contract('tmux/.config/tmux/tmux.conf')
        p = self.palette
        expected = {
            'status-style': f"fg={p['fg_dark']},bg={p['bg']}",
            'status-left-style': f"fg={p['bg']},bg={p['blue']}",
            'window-status-style': f"fg={p['comment']},bg={p['bg']}",
            'window-status-current-style': f"fg={p['bg']},bg={p['magenta']}",
            'pane-border-style': f"fg={p['border']}",
            'pane-active-border-style': f"fg={p['border_active']}",
            'message-style': f"fg={p['bg']},bg={p['yellow']}",
            'mode-style': f"fg={p['bg']},bg={p['cyan']}",
        }
        for option, value in expected.items():
            self.assertRegex(text, rf"set -g {option} '{re.escape(value)}(,bold)?'")

    def test_starship(self):
        path = 'starship/.config/starship.toml'
        config = tomllib.loads(read(path))
        self.assertEqual(config['palette'], 'tokyo_night')
        starship = config['palettes']['tokyo_night']
        p = self.palette
        expected = {
            'background': p['bg'], 'foreground': p['fg_dark'], 'comment': p['comment'],
            'red': p['red'], 'orange': p['orange'], 'yellow': p['yellow'], 'green': p['green'],
            'cyan': p['cyan'], 'blue': p['blue'], 'magenta': p['magenta'],
        }
        self.assertEqual(starship, expected)

    def test_fzf(self):
        text = read('zsh/.config/zsh/fzf.zsh')
        self.assert_colors_in_contract('zsh/.config/zsh/fzf.zsh')
        p = self.palette
        expected = {
            'fg': p['fg_dark'], 'bg': p['bg'], 'hl': p['blue'], 'fg+': p['fg'],
            'bg+': p['bg_highlight'], 'hl+': p['cyan'], 'info': p['comment'],
            'prompt': p['cyan'], 'pointer': p['magenta'], 'marker': p['green'],
            'spinner': p['magenta'], 'header': p['teal'], 'border': p['border'],
        }
        opts = re.search(r"FZF_DEFAULT_OPTS='([^']*)'", text).group(1)
        actual = dict(pair.split(':', 1) for chunk in re.findall(r'--color=(\S+)', opts)
                      for pair in chunk.split(','))
        self.assertEqual(actual, expected)
        self.assertIn('--border=rounded', opts)

    def test_lazygit(self):
        path = 'lazygit/.config/lazygit/config.yml'
        text = read(path)
        self.assert_colors_in_contract(path)
        p = self.palette
        self.assertRegex(text, r'(?m)^  border: rounded$')
        self.assertRegex(text, r'(?m)^  nerdFontsVersion: "3"$')
        self.assertRegex(text, r'(?m)^  diffRenderers:\n    - command: delta --dark --paging=never$')
        self.assertNotIn('paging:', text)
        theme = {m[1]: re.findall(r'"(#[0-9a-f]{6})"', m[2]) for m in
                 re.finditer(r'(?m)^    (\w+):\n((?:      - .*\n)+)', text)}
        expected = {
            'activeBorderColor': p['border_active'], 'inactiveBorderColor': p['border'],
            'optionsTextColor': p['blue'], 'selectedLineBgColor': p['bg_highlight'],
            'inactiveViewSelectedLineBgColor': p['bg_highlight'],
            'unstagedChangesColor': p['red'], 'defaultFgColor': p['fg'],
        }
        for key, color in expected.items():
            self.assertEqual(theme[key], [color], key)
        self.assertNotIn(p['bg'], hexes(text))

    def test_btop(self):
        conf = dict(re.findall(r'(?m)^(\w+) = (.+)$', read('btop/.config/btop/btop.conf')))
        self.assertEqual(conf, {'color_theme': '"tokyo-night"', 'theme_background': 'False',
                                'truecolor': 'True', 'rounded_corners': 'True'})
        path = 'btop/.config/btop/themes/tokyo-night.theme'
        self.assert_colors_in_contract(path)
        p = self.palette
        theme = dict(re.findall(r'(?m)^theme\[(\w+)\]="(#[0-9a-f]{6})"$', read(path)))
        expected = {
            'main_bg': p['bg'], 'main_fg': p['fg'], 'title': p['fg'], 'hi_fg': p['blue'],
            'selected_bg': p['bg_highlight'], 'inactive_fg': p['comment'],
            'cpu_box': p['border'], 'mem_box': p['border'], 'net_box': p['border'],
            'proc_box': p['border'], 'div_line': p['border'],
        }
        for key, color in expected.items():
            self.assertEqual(theme[key], color, key)
        self.assertEqual(len(theme), len(re.findall(r'(?m)^theme\[', read(path))))

    def test_yazi(self):
        path = 'yazi/.config/yazi/theme.toml'
        config = tomllib.loads(read(path))
        self.assert_colors_in_contract(path)
        p = self.palette
        self.assertEqual(config['mgr']['cwd']['fg'], p['cyan'])
        self.assertEqual(config['mgr']['hovered'], {'fg': p['fg'], 'bg': p['bg_highlight']})
        self.assertEqual(config['mgr']['border_style']['fg'], p['border'])
        self.assertEqual(config['tabs']['active']['bg'], p['blue'])
        self.assertEqual(config['mode']['normal_main']['bg'], p['blue'])
        self.assertEqual(config['status']['progress_error']['fg'], p['red'])
        for section in ('confirm', 'input', 'pick', 'completion', 'tasks'):
            self.assertEqual(config[section]['border']['fg'], p['border_active'], section)
        # Terminal background must show through: never paint bg/bg_dark on the main view.
        self.assertNotIn(p['bg'], [v.get('bg') for s in config.values() if isinstance(s, dict)
                                   for v in s.values() if isinstance(v, dict)])

    def test_zsh_plugins(self):
        text = read('zsh/.config/zsh/plugins.zsh')
        self.assert_colors_in_contract('zsh/.config/zsh/plugins.zsh')
        self.assertIn(f"ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg={self.palette['comment']}'", text)

    def test_zed(self):
        tokens = load_tokens()
        p, font, window = tokens['palette'], tokens['font'], tokens['window']
        settings = jsonc(read('zed-config/.config/zed/settings.json'))
        self.assertEqual(settings['theme'], tokens['meta']['name'])
        self.assertEqual(settings['buffer_font_family'], font['editor_family'])
        self.assertEqual(settings['buffer_font_size'], font['size']['editor'])
        self.assertEqual(settings['ui_font_size'], font['size']['ui'])
        self.assertEqual(settings['terminal']['font_family'], font['terminal_family'])
        self.assertEqual(settings['terminal']['font_size'], font['size']['terminal'])
        overrides = settings['experimental.theme_overrides']
        self.assertEqual(overrides['background.appearance'], 'blurred')
        self.assertEqual(overrides['background'], p['bg'] + window['alpha_hex'])
        surfaces = [k for k, v in overrides.items() if k.endswith('.background') and k != 'background']
        self.assertTrue(surfaces)
        for key in surfaces:
            self.assertEqual(overrides[key], p['bg'] + window['alpha_hex'], key)

    def test_vscode(self):
        tokens = load_tokens()
        font = tokens['font']
        settings = jsonc(read('vscode-config/.config/Code/User/settings.json'))
        self.assertEqual(settings['workbench.colorTheme'], tokens['meta']['name'])
        self.assertEqual(settings['editor.fontFamily'], font['editor_family'])
        self.assertEqual(settings['editor.fontSize'], font['size']['editor'])
        self.assertEqual(settings['terminal.integrated.fontFamily'], font['terminal_family'])
        self.assertEqual(settings['terminal.integrated.fontSize'], font['size']['terminal'])
        for key in ('vscode.font.size.ui', 'vscode.window.blur'):
            self.assertIn(key, EXCEPTIONS)
        self.assertNotIn('window.zoomLevel', settings)
        self.assertEqual(hexes(read('vscode-config/.config/Code/User/settings.json')), set())

    def test_wezterm(self):
        tokens = load_tokens()
        text = read('wezterm/.config/wezterm/wezterm.lua')
        self.assertIn(f"config.color_scheme = '{tokens['meta']['name']}'", text)
        self.assertIn(f"config.window_background_opacity = {tokens['window']['opacity']}", text)
        self.assertIn(f"config.font_size = {tokens['font']['size']['terminal']}\n", text)
        self.assertRegex(text, rf"font_with_fallback \{{\s*'{re.escape(tokens['font']['terminal_family'])}',"
                               rf"\s*'{re.escape(tokens['font']['editor_family'])}'")

    def test_glazewm(self):
        tokens = load_tokens()
        p = tokens['palette']
        text = read('windows/glazewm/config.yaml')
        effects = re.search(r'(?ms)^window_effects:\n(.*?)^\S', text).group(1)
        for group in ('focused_window', 'other_windows'):
            body = re.search(rf'(?ms)^  {group}:\n(.*?)(?=^  \w|\Z)', effects).group(1)
            color = p['border_active'] if group == 'focused_window' else p['border']
            self.assertIn(f"border: {{ enabled: true, color: '{color}' }}", body, group)
            self.assertIn("corner_style: { enabled: true, style: rounded }", body, group)
            self.assertIn("transparency: { enabled: false, opacity: '100%' }", body, group)
        for key in ('glazewm.border_width', 'glazewm.corner_radius', 'glazewm.blur', 'glazewm.opacity'):
            self.assertIn(key, EXCEPTIONS)
        self.assert_colors_in_contract('windows/glazewm/config.yaml')

    def test_zebar(self):
        font = load_tokens()['font']
        css = read('windows/zebar/style.css')
        self.assert_colors_in_contract('windows/zebar/style.css')
        self.assertIn(f"font: {font['size']['bar']}px '{font['terminal_family']}'", css)
        self.assertIn(f"background: {self.palette['bg']}", css)
        self.assertIn('zebar.opacity', EXCEPTIONS)

    def test_flow(self):
        tokens = load_tokens()
        p, font, border = tokens['palette'], tokens['font'], tokens['border']
        path = 'windows/flow/TokyoNight.xaml'
        root = ElementTree.fromstring(read(path))
        self.assert_colors_in_contract(path)

        def setters(key):
            style = next(e for e in root if e.get('{http://schemas.microsoft.com/winfx/2006/xaml}Key') == key)
            return {s.get('Property'): s.get('Value') for s in style}

        window = setters('WindowBorderStyle')
        self.assertEqual(window['Background'], p['bg'])
        self.assertEqual(window['BorderBrush'], p['border_active'])
        self.assertEqual(window['BorderThickness'], str(border['width']))
        self.assertEqual(window['CornerRadius'], str(border['radius']))
        self.assertEqual(setters('QueryBoxStyle')['Foreground'], p['fg'])
        self.assertEqual(setters('ItemTitleStyle')['Foreground'], p['fg'])
        self.assertEqual(setters('ItemSubTitleStyle')['Foreground'], p['comment'])
        self.assertEqual(setters('SeparatorStyle')['Fill'], p['border'])
        for key in ('QueryBoxStyle', 'ItemTitleStyle', 'ItemSubTitleStyle'):
            self.assertEqual(setters(key)['FontFamily'], font['editor_family'], key)
        selected = [e.get('Color') for e in root if e.get('{http://schemas.microsoft.com/winfx/2006/xaml}Key')
                    == 'ItemSelectedBackgroundColor']
        self.assertEqual(selected, [p['bg_highlight']])
        self.assertIn("Theme = 'TokyoNight'", read('windows/installer-core.ps1'))

    def test_wezterm_windows(self):
        text = read('wezterm/.config/wezterm/wezterm.lua')
        block = re.search(r"(?s)if wezterm\.target_triple:find 'windows' then(.*?)\nend", text).group(1)
        self.assertIn("config.win32_system_backdrop = 'Acrylic'", block)
        # Opacity is the shared, platform-independent setting (checked in test_wezterm).
        self.assertNotIn('window_background_opacity', block)
        self.assertIn(f"config.window_background_opacity = {load_tokens()['window']['opacity']}",
                      text.split("find 'windows'")[0])

    def test_gtk_and_qt(self):
        root = REPO / 'hypr/.config'
        env = dict(re.findall(r'hl\.env\("(\w+)", "([^"]+)"\)', read('hypr/.config/hypr/hyprland.lua')))
        font = load_tokens()['font']
        for version in (3, 4):
            folder = REPO / f'theme/gtk-{version}.0'
            config = configparser.ConfigParser()
            config.read(folder / 'settings.ini')
            settings = config['Settings']
            self.assertEqual(settings['gtk-theme-name'], 'adw-gtk3-dark')
            self.assertEqual(settings['gtk-icon-theme-name'], 'Papirus-Dark')
            self.assertEqual(settings['gtk-application-prefer-dark-theme'], '1')
            self.assertEqual(settings['gtk-font-name'], f"{font['editor_family']} {font['size']['ui']}")
            for prefix in ('XCURSOR', 'HYPRCURSOR'):
                self.assertEqual(env[f'{prefix}_THEME'], settings['gtk-cursor-theme-name'])
                self.assertEqual(env[f'{prefix}_SIZE'], settings['gtk-cursor-theme-size'])
            css = (folder / 'gtk.css').read_text()
            colors = re.findall(r'@define-color \w+ (#[\w]+)', css)
            self.assertTrue(colors)
            self.assertLessEqual(set(colors), self.allowed)
            self.assert_colors_in_contract(folder / 'gtk.css')

        self.assertEqual(env['QT_QPA_PLATFORMTHEME'], 'qt5ct')
        for version in (5, 6):
            name = f'qt{version}ct'
            config = configparser.ConfigParser()
            config.read(root / name / f'{name}.conf')
            appearance = config['Appearance']
            self.assertEqual(appearance['icon_theme'], 'Papirus-Dark')
            self.assertEqual(appearance['style'], 'kvantum-dark')
            self.assertEqual(appearance['custom_palette'], 'true')
            scheme = f'{name}/colors/tokyo-night.conf'
            self.assertEqual(appearance['color_scheme_path'], f'~/.config/{scheme}')
            config.read(root / scheme)
            for state in ('active', 'inactive', 'disabled'):
                colors = config['ColorScheme'][f'{state}_colors'].split(', ')
                self.assertEqual(len(colors), 21 if version == 5 else 22)
                self.assertLessEqual(set(colors), self.allowed)

    def test_hyprland(self):
        tokens = load_tokens()
        self.assertTrue((REPO / 'hypr/.config/hypr/hyprland.lua').is_file())
        self.assertFalse((REPO / 'hypr/.config/hypr/hyprland.conf').exists())
        cfg = parse_lua_config(read('hypr/.config/hypr/hyprland.lua'))
        self.assertEqual(cfg['general.border_size'], tokens['border']['width'])
        self.assertEqual(cfg['decoration.rounding'], tokens['border']['radius'])
        self.assertIs(cfg['decoration.blur.enabled'], tokens['window']['blur']['enabled'])
        self.assertEqual(cfg['decoration.blur.size'], tokens['window']['blur']['radius'])
        self.assertEqual(cfg['decoration.blur.passes'], tokens['window']['blur']['passes'])
        self.assertEqual(cfg['decoration.active_opacity'], tokens['window']['opacity'])
        self.assertEqual(cfg['decoration.inactive_opacity'], tokens['window']['opacity'])
        self.assertEqual(lua_color(cfg['general.col.active_border']), tokens['palette']['border_active'])
        self.assertEqual(lua_color(cfg['general.col.inactive_border']), tokens['palette']['border'])

    def test_waybar(self):
        tokens = load_tokens()
        config = jsonc(read('hypr/.config/waybar/config.jsonc'))
        css = read('hypr/.config/waybar/style.css')
        self.assertEqual(config['height'], 32)
        self.assertEqual(config['modules-left'], ['hyprland/workspaces'])
        self.assertEqual(config['modules-center'], ['clock'])
        self.assertNotIn('persistent-workspaces', config['hyprland/workspaces'])
        self.assertIn('persistent = true', read('hypr/.config/hypr/hyprland.lua'))
        # Zebar's #status is an error slot without Waybar counterpart.
        zebar = re.search(r'<aside>(.*)</aside>', read('windows/zebar/index.html')).group(1)
        zebar_modules = [m for m in re.findall(r'id="(\w+)"', zebar) if m != 'status']
        # Linux-only modules have no Zebar counterpart.
        linux_only = {'wireplumber', 'bluetooth'}
        self.assertEqual([m for m in config['modules-right'] if m not in linux_only], zebar_modules)
        self.assertEqual(config['wireplumber']['on-click'], 'pavucontrol')
        self.assertEqual(config['network']['on-click'], 'wezterm start --class nmtui -- nmtui')
        self.assertEqual(config['bluetooth']['on-click'], 'blueman-manager')
        lua = read('hypr/.config/hypr/hyprland.lua')
        for rule in ('float-blueman', 'float-nmtui', 'float-pavucontrol'):
            self.assertIn(f'name = "{rule}"', lua)
        for module in ('wireplumber', 'network', 'bluetooth'):
            self.assertIn(f'#{module}', css)
        self.assertEqual(hexes(css) - self.allowed, set())
        self.assertIn(f"font-family: '{tokens['font']['terminal_family']}'", css)
        self.assertEqual(set(re.findall(r'font-size: (\d+)px', css)), {str(tokens['font']['size']['bar'])})
        for state in ('active', 'urgent'):
            self.assertIn(f'#workspaces button.{state}', css)
        self.assertIn('#workspaces button:not(.empty)', css)  # Zebar "occupied"

    def test_fuzzel(self):
        tokens = load_tokens()
        p, font, window, border = tokens['palette'], tokens['font'], tokens['window'], tokens['border']
        text = read('hypr/.config/fuzzel/fuzzel.ini')
        self.assertIn(f"font={font['terminal_family']}:size={font['size']['ui']}\n", text)
        colors = dict(re.findall(r'(?m)^([\w-]+)=([0-9a-f]{8})$', text))
        self.assertEqual(colors, {
            'background': p['bg'][1:] + window['alpha_hex'], 'text': p['fg'][1:] + 'ff',
            'match': p['cyan'][1:] + 'ff', 'selection': p['bg_highlight'][1:] + 'ff',
            'selection-text': p['fg'][1:] + 'ff', 'selection-match': p['cyan'][1:] + 'ff',
            'border': p['border_active'][1:] + 'ff',
        })
        self.assertRegex(text, rf"(?m)^width={border['width']}$")
        self.assertRegex(text, rf"(?m)^radius={border['radius']}$")

    def test_mako(self):
        tokens = load_tokens()
        p, font, window, border = tokens['palette'], tokens['font'], tokens['window'], tokens['border']
        text = read('hypr/.config/mako/config')
        self.assert_colors_in_contract('hypr/.config/mako/config')
        conf = dict(re.findall(r'(?m)^([\w-]+)=(.+)$', text.split('[urgency=high]')[0]))
        self.assertEqual(conf, {
            'font': f"{font['terminal_family']} {font['size']['ui']}",
            'background-color': p['bg'] + window['alpha_hex'], 'text-color': p['fg'],
            'border-color': p['border_active'], 'progress-color': f"over {p['bg_highlight']}",
            'border-size': str(border['width']), 'border-radius': str(border['radius']),
        })
        self.assertIn(f"[urgency=high]\nborder-color={p['red']}", text)

    def test_hyprlock(self):
        tokens = load_tokens()
        p, font, window, border = tokens['palette'], tokens['font'], tokens['window'], tokens['border']
        path = 'hypr/.config/hypr/hyprlock.conf'
        text = read(path)
        self.assert_colors_in_contract(path)
        colors = dict(re.findall(r'(?m)^\s*(\w+) = rgba\(([0-9a-f]{8})\)$', text))
        self.assertEqual(colors, {
            'color': p['fg'][1:] + 'ff', 'outer_color': p['border_active'][1:] + 'ff',
            'inner_color': p['bg'][1:] + window['alpha_hex'], 'font_color': p['fg'][1:] + 'ff',
            'check_color': p['yellow'][1:] + 'ff', 'fail_color': p['red'][1:] + 'ff',
        })  # 'color' is the label's: it overwrites the background's (bg, opaque) in the dict
        self.assertIn(f"outline_thickness = {border['width']}", text)
        self.assertIn(f"rounding = {border['radius']}", text)
        self.assertIn(f"blur_size = {window['blur']['radius']}", text)
        self.assertIn(f"blur_passes = {window['blur']['passes']}", text)
        self.assertEqual(set(re.findall(r'font_family = (.+)', text)), {font['terminal_family']})
        self.assertIn(f"font_size = {font['size']['ui']}", text)
        self.assertIn('path = ~/.local/share/dotfiles/wallpaper.png', text)

    def test_neovim(self):
        tokens = load_tokens()
        text = read('nvim/.config/nvim/init.lua')
        self.assertIn(f"style = '{tokens['meta']['variant']}'", text)
        self.assertIn('transparent = true', text)
        self.assertIn("styles = { sidebars = 'transparent', floats = 'transparent' }", text)
        self.assertIn(f"colorscheme 'tokyonight-{tokens['meta']['variant']}'", text)

    def test_claude_code(self):
        settings = json.loads(read('agent-config/claude/settings.json'))
        self.assertEqual(settings['theme'], 'dark-ansi')
        self.assertIn('claude.theme', EXCEPTIONS)
        self.assert_colors_in_contract('agent-config/claude/settings.json')

    def test_pi(self):
        settings = json.loads(read('agent-config/pi/settings.json'))
        theme = json.loads(read('agent-config/pi/themes/tokyo-night.json'))
        self.assertEqual(settings['theme'], theme['name'])
        self.assertEqual(theme['name'], 'tokyo-night')
        self.assertEqual(theme['appearance'], 'dark')
        tokens = load_tokens()
        unknown = hexes(read('agent-config/pi/themes/tokyo-night.json')) - self.allowed - set(tokens['diff'].values())
        self.assertEqual(unknown, set())
        for key, value in tokens['palette'].items():
            self.assertEqual(theme['vars'][key], value, key)
        for key in ('add', 'delete', 'text'):  # diff.change has no pi counterpart
            self.assertEqual(theme['vars'][f'diff_{key}'], tokens['diff'][key], key)
        for key, ref in theme['colors'].items():
            self.assertIn(ref, theme['vars'], f'{key} -> {ref}')


if __name__ == '__main__':
    unittest.main()
