#!/usr/bin/env bash

install_wezterm() {
    if command -v wezterm >/dev/null 2>&1; then log 'WezTerm ist vorhanden.'; return; fi
    if ((DRY_RUN)); then log 'WezTerm: Fedora-Paket, sonst stabiles Upstream-AppImage (x86_64), entpackt ohne FUSE.'; return; fi
    if pkg_available wezterm; then
        pkg_install wezterm
        command -v wezterm >/dev/null 2>&1 || die 'WezTerm-Paket enthält kein ausführbares wezterm.'
        return
    fi
    [[ $(uname -m) == x86_64 ]] || die 'Kein stabiles WezTerm-Paket für aarch64 verfügbar. WezTerm manuell installieren und Modul wiederholen.'
    workspace
    github_asset wezterm/wezterm 'WezTerm-.*-Ubuntu20\.04\.AppImage' "$WORK_DIR/wezterm.AppImage"
    chmod +x "$WORK_DIR/wezterm.AppImage"
    (cd "$WORK_DIR" && ./wezterm.AppImage --appimage-extract >/dev/null)
    mkdir -p "$HOME/.local/opt/wezterm" "$HOME/.local/bin" "$HOME/.local/share/applications"
    cp -a "$WORK_DIR/squashfs-root/." "$HOME/.local/opt/wezterm/"
    cat > "$HOME/.local/bin/wezterm" <<'EOF'
#!/usr/bin/env bash
exec "$HOME/.local/opt/wezterm/AppRun" "$@"
EOF
    chmod +x "$HOME/.local/bin/wezterm"
    # Desktop Exec quoting must also work when HOME contains spaces.
    python3 - <<'PY'
from pathlib import Path
home = Path.home()
exe = str(home / '.local/bin/wezterm')
exe = exe.replace('\\', '\\\\').replace('"', '\\"').replace('`', '\\`').replace('$', '\\$').replace('%', '%%')
desktop = '[Desktop Entry]\nType=Application\nName=WezTerm\nExec="' + exe + '" start\nIcon=org.wezfurlong.wezterm\nTerminal=false\nCategories=System;TerminalEmulator;\n'
(home / '.local/share/applications/org.wezfurlong.wezterm.desktop').write_text(desktop)
PY
}

install_zed() {
    if have zed || have zeditor; then
        log 'Zed ist vorhanden.'
        return
    fi
    local resolved pkgs=()
    resolved=$(pkg_names zed)
    if [[ -n $resolved ]]; then
        mapfile -t pkgs <<< "$resolved"
        pkg_install "${pkgs[@]}"
        if ((!DRY_RUN)); then
            have zed || have zeditor ||
                die 'Zed-Paket enthält kein ausführbares zed oder zeditor.'
        fi
        return
    fi
    upstream_installer zed https://zed.dev/install.sh sh
}

# Fedora has no VS Code in its repos: Microsoft repo plus signing key (the repo file path is overridable for tests).
_vscode_repo_file() {
    printf '%s\n' '[code]' 'name=Visual Studio Code' 'baseurl=https://packages.microsoft.com/yumrepos/vscode' \
        'enabled=1' 'gpgcheck=1' 'gpgkey=https://packages.microsoft.com/keys/microsoft.asc' |
        sudo tee "${VSCODE_REPO_FILE:-/etc/yum.repos.d/vscode.repo}" >/dev/null
}

install_vscode() {
    if have code; then log 'VS Code ist vorhanden.'; return 0; fi
    local resolved pkgs=() pkg
    resolved=$(pkg_names vscode)
    if [[ -z $resolved ]]; then log "VS Code: kein Paket für ${DISTRO_FAMILY:-?}; übersprungen."; return 0; fi
    while IFS= read -r pkg; do
        if [[ $DISTRO_FAMILY == arch ]]; then pkgs+=("aur:$pkg"); else pkgs+=("$pkg"); fi
    done <<< "$resolved"
    if [[ $DISTRO_FAMILY == fedora && ! -e ${VSCODE_REPO_FILE:-/etc/yum.repos.d/vscode.repo} ]]; then
        run sudo rpm --import https://packages.microsoft.com/keys/microsoft.asc || return $?
        run _vscode_repo_file || return $?
    fi
    pkg_install "${pkgs[@]}" || return $?
    if ((!DRY_RUN)); then have code || die 'VS Code-Paket enthält kein ausführbares code.'; fi
}

install_vscode_extensions() {
    if ! have code; then
        # Dry run: preview the plan only where a package exists.
        if ((DRY_RUN)) && [[ -n $(pkg_names vscode) ]]; then vscode_sync_extensions; return; fi
        log 'VS Code fehlt: Extensions werden übersprungen.'
        return 0
    fi
    vscode_sync_extensions
}

install_claude() {
    if have claude; then log 'Claude Code ist vorhanden.'; return; fi
    upstream_installer claude https://claude.ai/install.sh bash
}

install_pi() {
    if have pi; then log 'pi ist vorhanden.'; return; fi
    # Node comes from mise; the repo config is read before the Stow links exist.
    local -x MISE_GLOBAL_CONFIG_FILE="$REPO_DIR/mise/.config/mise/config.toml"
    run mise exec -- npm install -g @earendil-works/pi-coding-agent
    run mise reshim
}

install_ollama() {
    has_extra ollama || has_extra ollama-models || return 0
    if have ollama; then log 'Ollama ist vorhanden.'; return; fi
    if [[ ${DISTRO_FAMILY:-} == arch ]]; then
        local resolved pkgs=()
        resolved=$(pkg_names ollama)
        mapfile -t pkgs <<< "$resolved"
        pkg_install "${pkgs[@]}"
        return
    fi
    upstream_installer ollama https://ollama.com/install.sh sh
}

# Models pulled by the ollama-models extra; override with OLLAMA_MODELS (space separated).
install_ollama_models() {
    has_extra ollama-models || return 0
    local model
    for model in ${OLLAMA_MODELS:-qwen2.5-coder:7b-base}; do
        run ollama pull "$model"
    done
}

install_apps() {
    # Upstream installers also invoke mise shims before the Stow links exist.
    local -x MISE_GLOBAL_CONFIG_FILE="$REPO_DIR/mise/.config/mise/config.toml"
    install_claude
    install_pi
    install_ollama
    install_ollama_models
    if [[ ${PROFILE:-desktop} == headless ]]; then log 'Profil headless: GUI-Apps (WezTerm, Zed, VS Code) werden übersprungen.'; return; fi
    install_wezterm
    install_zed
    install_vscode || return $?
    install_vscode_extensions
}
