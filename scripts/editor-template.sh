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

# Pass 1: check every target of every editor before anything is written.
# Uses the caller's locals (bash dynamic scope): reads editors, srcs, targets;
# appends "<editor>/<file>" to todo and differing target paths to differing.
editor_template_check() {
    local editor src target file name out
    for editor in "${editors[@]}"; do
        src=${srcs[$editor]} target=${targets[$editor]}
        [[ -d $src ]] || die "Vorlage nicht gefunden: $src"
        if [[ -L $target ]]; then die "Ziel ist ein Symlink: $target"; fi
        if [[ -e $target && ! -d $target ]]; then die "Ziel ist kein Verzeichnis: $target"; fi
        for file in "$src"/*.json; do
            name=${file##*/}
            out="$target/$name"
            if [[ -L $out ]]; then die "Zieldatei ist ein Symlink: $out"; fi
            if [[ ! -e $out ]]; then
                todo+=("$editor/$name")
            elif [[ ! -f $out ]]; then
                die "Zieldatei ist keine reguläre Datei: $out"
            elif ! cmp -s "$file" "$out"; then
                todo+=("$editor/$name")
                differing+=("$out")
            fi
        done
    done
}

# Pass 2: copy the files listed in todo, backing up differing targets.
# Uses the caller's locals: editors, labels, srcs, targets, todo, template.
editor_template_write() {
    local editor src target entry name out stamp bak n any=0
    local -a names
    stamp=$(date +%Y%m%d%H%M%S)
    for editor in "${editors[@]}"; do
        src=${srcs[$editor]} target=${targets[$editor]}
        names=()
        for entry in "${todo[@]}"; do
            [[ ${entry%%/*} == "$editor" ]] && names+=("${entry#*/}")
        done
        if ((!${#names[@]})); then
            printf 'Projektvorlage %s (%s): %s ist bereits aktuell.\n' "$template" "${labels[$editor]}" "$target"
            continue
        fi
        any=1
        log "Projektvorlage $template (${labels[$editor]}) -> $target"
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

    # Editor keys (no "/", used as todo prefix), display names, source and target directories.
    local -a editors=(zed vscode)
    local -A labels=([zed]='Zed' [vscode]='VS Code')
    local -A srcs=(
        [zed]="$REPO_DIR/zed-config/projects/$template/.zed"
        [vscode]="$REPO_DIR/vscode-config/projects/$template/.vscode"
    )
    local -A targets=([zed]="$dest/.zed" [vscode]="$dest/.vscode")
    local -a todo=() differing=()

    editor_template_check
    if ((${#differing[@]} && !backup)); then
        printf 'Fehler: Abweichende Dateien: %s\n' "${differing[*]}" >&2
        printf 'Nichts geschrieben. Mit --backup werden sie gesichert und ersetzt.\n' >&2
        return 1
    fi
    editor_template_write
}
