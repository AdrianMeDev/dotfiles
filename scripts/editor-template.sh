#!/usr/bin/env bash
# `dot editor-template` (Alias: `dot zed-template`): Projektvorlage für Zed (.zed/*.json)
# und VS Code (.vscode/*.json) in ein Projekt kopieren.
# Setzt common.sh voraus und REPO_DIR (von dot geladen).

editor_template_usage() {
    cat <<'USAGE'
dot editor-template [--dry-run] [--backup] angular|django|dotnet <PFAD>
dot zed-template    ...  (Alias, identisches Verhalten)
  Kopiert zed-config/projects/<Vorlage>/.zed/*.json nach <PFAD>/.zed/ und
  vscode-config/projects/<Vorlage>/.vscode/*.json nach <PFAD>/.vscode/.
  Identische Dateien bleiben unverändert; abweichende Dateien in einem der beiden Ordner brechen ab
  (nichts wird geschrieben), außer mit --backup (Sicherung als <Datei>.bak-<Zeitstempel>).
  Symlinks als Ziel werden abgelehnt.
--dry-run    Zeigt Schritte ohne Schreibzugriffe.
--backup     Sichert abweichende Zieldateien, bevor sie ersetzt werden.
--help       Zeigt diese Hilfe.
USAGE
}

dot_editor_template() {
    DRY_RUN=0
    local backup=0 template='' dest='' arg
    while (($#)); do
        arg=$1
        case "$arg" in
            --dry-run) DRY_RUN=1 ;;
            --backup) backup=1 ;;
            -h|--help) editor_template_usage; return 0 ;;
            -*) die "Unbekannte Option: $arg" ;;
            *)
                if [[ -z $template ]]; then template=$arg
                elif [[ -z $dest ]]; then dest=$arg
                else die "Unerwartetes Argument: $arg"
                fi ;;
        esac
        shift
    done
    case "$template" in
        angular|django|dotnet) ;;
        '') die 'Vorlage fehlt (angular, django oder dotnet).' ;;
        *) die "Unbekannte Vorlage: $template (erwartet: angular, django oder dotnet)." ;;
    esac
    [[ -n $dest ]] || die 'Zielpfad fehlt.'
    if [[ -e $dest && ! -d $dest ]]; then die "Zielpfad ist kein Verzeichnis: $dest"; fi

    # One entry per editor: display name, source directory, target directory.
    local -a editors=(Zed VS-Code)
    local -A srcs=(
        [Zed]="$REPO_DIR/zed-config/projects/$template/.zed"
        [VS-Code]="$REPO_DIR/vscode-config/projects/$template/.vscode"
    )
    local -A targets=([Zed]="$dest/.zed" [VS-Code]="$dest/.vscode")

    # Pass 1: check every target of every editor before writing anything.
    local editor src target file name out
    local -a differing=()
    local -A todo=()
    for editor in "${editors[@]}"; do
        src=${srcs[$editor]} target=${targets[$editor]}
        [[ -d $src ]] || die "Vorlage nicht gefunden: $src"
        if [[ -L $target ]]; then die "Ziel ist ein Symlink: $target"; fi
        if [[ -e $target && ! -d $target ]]; then die "Ziel ist kein Verzeichnis: $target"; fi
        todo[$editor]=''
        for file in "$src"/*.json; do
            name=${file##*/}
            out="$target/$name"
            if [[ -L $out ]]; then die "Zieldatei ist ein Symlink: $out"; fi
            if [[ ! -e $out ]]; then
                todo[$editor]+="$name "
            elif [[ ! -f $out ]]; then
                die "Zieldatei ist keine reguläre Datei: $out"
            elif ! cmp -s "$file" "$out"; then
                todo[$editor]+="$name "
                differing+=("$out")
            fi
        done
    done
    if ((${#differing[@]} && !backup)); then
        printf 'Fehler: Abweichende Dateien: %s\n' "${differing[*]}" >&2
        printf 'Nichts geschrieben. Mit --backup werden sie gesichert und ersetzt.\n' >&2
        return 1
    fi

    # Pass 2: write.
    local stamp bak n any=0
    local -a names
    stamp=$(date +%Y%m%d%H%M%S)
    for editor in "${editors[@]}"; do
        src=${srcs[$editor]} target=${targets[$editor]}
        read -r -a names <<< "${todo[$editor]}"
        if ((!${#names[@]})); then
            printf '%s-Vorlage %s: %s ist bereits aktuell.\n' "$editor" "$template" "$target"
            continue
        fi
        any=1
        log "$editor-Vorlage $template -> $target"
        run mkdir -p "$target" || return $?
        for name in "${names[@]}"; do
            out="$target/$name"
            if [[ -e $out ]]; then
                bak="$out.bak-$stamp"
                n=0
                while [[ -e $bak ]]; do n=$((n + 1)); bak="$out.bak-$stamp-$n"; done
                run mv -- "$out" "$bak" || return $?
            fi
            run cp -- "$src/$name" "$out" || return $?
        done
    done
    if ((DRY_RUN && any)); then printf '\nVorschau abgeschlossen.\n'; fi
}
