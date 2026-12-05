#!/usr/bin/env bash
# Shared by install.sh and its modules; never enable shell tracing (identity data).
log() { printf '\n%s\n' "$*"; }
die() { printf 'Fehler: %s\n' "$*" >&2; exit 1; }
# have CMD: wrapper around command -v (overridable in tests).
have() { command -v "$1" >/dev/null 2>&1; }
need() { command -v "$1" >/dev/null 2>&1 || die "Programm fehlt: $1. Zuerst --only system ausführen."; }
has_extra() { [[ ",$EXTRAS," == *",$1,"* ]]; }
is_wsl() {
    local osrelease="${DOTFILES_SYSROOT:-}/proc/sys/kernel/osrelease"
    [[ -n ${WSL_INTEROP:-}${WSL_DISTRO_NAME:-} ]] ||
        { [[ -r $osrelease ]] && [[ $(< "$osrelease") == *[Mm]icrosoft* || $(< "$osrelease") == *[Ww][Ss][Ll]* ]]; }
}
run() {
    printf '  +'; printf ' %q' "$@"; printf '\n'
    if ((!DRY_RUN)); then "$@"; fi
}
workspace() {
    if [[ -z ${WORK_DIR:-} ]]; then WORK_DIR=$(mktemp -d -t dotfiles.XXXXXXXX); fi
}
download() {
    curl --fail --show-error --silent --location --proto '=https' --tlsv1.2 \
        --retry 3 --connect-timeout 20 --output "$2" "$1"
}
upstream_installer() {
    local name=$1 url=$2 interpreter=$3
    shift 3
    log "$name: offizieller Installer ($url)"
    if ((DRY_RUN)); then return; fi
    workspace
    download "$url" "$WORK_DIR/$name-install.sh"
    "$interpreter" "$WORK_DIR/$name-install.sh" "$@"
}

# Select a stable upstream asset. Never substitute a nightly release.
github_asset() {
    local repo=$1 pattern=$2 output=$3
    workspace
    download "https://api.github.com/repos/$repo/releases/latest" "$WORK_DIR/release.json"
    local url
    url=$(python3 - "$WORK_DIR/release.json" "$pattern" <<'PY'
import json, re, sys
release = json.load(open(sys.argv[1]))
if release.get('prerelease') or release.get('draft'):
    raise SystemExit('Kein stabiles Release.')
assets = [a for a in release['assets'] if re.fullmatch(sys.argv[2], a['name'])]
if len(assets) != 1:
    raise SystemExit('Kein eindeutiges stabiles Release für diese Architektur gefunden.')
print(assets[0]['browser_download_url'])
PY
    )
    download "$url" "$output"
    # Newer GitHub assets provide a SHA-256 digest; verify it when supplied.
    python3 - "$WORK_DIR/release.json" "$url" "$output" <<'PY'
import hashlib, json, sys
asset = next(a for a in json.load(open(sys.argv[1]))['assets'] if a['browser_download_url'] == sys.argv[2])
digest = asset.get('digest')
if digest and digest.startswith('sha256:'):
    with open(sys.argv[3], 'rb') as f:
        actual = hashlib.file_digest(f, 'sha256').hexdigest()
    if actual != digest.removeprefix('sha256:'):
        raise SystemExit('SHA-256-Prüfung fehlgeschlagen.')
else:
    print('Hinweis: Upstream liefert keinen SHA-256-Digest; Download ist HTTPS-gesichert.')
PY
}

# vscode_missing_extensions: IDs from vscode-config/extensions.txt that `code` does not list yet (case-insensitive).
vscode_missing_extensions() {
    local list=$REPO_DIR/vscode-config/extensions.txt installed='' ext
    [[ -r $list ]] || die "Extension-Liste fehlt: $list"
    if have code; then installed=$(code --list-extensions | tr '[:upper:]' '[:lower:]') || return $?; fi
    while IFS= read -r ext || [[ -n $ext ]]; do
        [[ -z $ext || $ext == \#* ]] && continue
        grep -qixF -- "$ext" <<< "$installed" || printf '%s\n' "$ext"
    done < "$list"
}

# vscode_sync_extensions: installs missing extensions, never removes any; keeps going after a failure and returns the last error.
vscode_sync_extensions() {
    local missing=() ext rc=0 out
    out=$(vscode_missing_extensions) || return $?
    [[ -z $out ]] || mapfile -t missing <<< "$out"
    if ((${#missing[@]} == 0)); then log 'VS Code-Extensions sind vollständig.'; return 0; fi
    log "VS Code-Extensions: ${#missing[@]} fehlen"
    for ext in "${missing[@]}"; do run code --install-extension "$ext" || rc=$?; done
    return "$rc"
}
