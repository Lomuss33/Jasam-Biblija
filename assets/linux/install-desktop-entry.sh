#!/usr/bin/env sh
set -eu

resolve_repo_root() {
    target="$1"
    while [ -L "$target" ]; do
        link_dir=$(CDPATH= cd -- "$(dirname -- "$target")" && pwd -P)
        link_dest=$(readlink "$target")
        case "$link_dest" in
            /*) target="$link_dest" ;;
            *) target="$link_dir/$link_dest" ;;
        esac
    done
    CDPATH= cd -- "$(dirname -- "$target")/../.." && pwd -P
}

MODE="install"
APPLICATIONS_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"

while [ "$#" -gt 0 ]; do
    case "$1" in
        --uninstall)
            MODE="uninstall"
            shift
            ;;
        --print)
            MODE="print"
            shift
            ;;
        --applications-dir)
            if [ "$#" -lt 2 ]; then
                echo "Missing directory argument for --applications-dir" >&2
                exit 2
            fi
            APPLICATIONS_DIR="$2"
            shift 2
            ;;
        -h|--help)
            echo "Usage: ./assets/linux/install-desktop-entry.sh [--print|--uninstall] [--applications-dir DIR]"
            exit 0
            ;;
        *)
            echo "Unknown option: $1" >&2
            exit 2
            ;;
    esac
done

DESKTOP_FILE="$APPLICATIONS_DIR/jeb-reading-desk.desktop"

if [ "$MODE" = "uninstall" ]; then
    rm -f -- "$DESKTOP_FILE"
    if command -v update-desktop-database >/dev/null 2>&1 && [ -d "$APPLICATIONS_DIR" ]; then
        update-desktop-database "$APPLICATIONS_DIR" >/dev/null 2>&1 || true
    fi
    echo "Removed $DESKTOP_FILE"
    exit 0
fi

ROOT=$(resolve_repo_root "$0")
EXEC_ESCAPED=$(printf '%s' "$ROOT/start-reading-demo.sh" | sed 's/\\/\\\\/g; s/"/\\"/g; s/\$/\\$/g; s/`/\\`/g')

render_desktop() {
    cat <<EOF
[Desktop Entry]
Type=Application
Version=1.5
Name=JSB Reading Desk (Synthetic Demo)
Name[hr]=JSB Stol za čitanje (sintetički primjer)
Comment=Open the isolated synthetic JSB reading and research desk locally
Comment[hr]=Otvori izolirani sintetički JSB stol za čitanje i istraživanje lokalno
Exec=/usr/bin/env JEB_PAUSE_ON_ERROR=1 "$EXEC_ESCAPED"
Path=$ROOT
Icon=$ROOT/assets/brand/icon.svg
Terminal=true
Categories=Education;Office;Literature;
Keywords=bible;biblija;reading;research;notes;jeb;jsb;
StartupNotify=true
EOF
}

if [ "$MODE" = "print" ]; then
    render_desktop
    exit 0
fi

mkdir -p -- "$APPLICATIONS_DIR"
render_desktop >"$DESKTOP_FILE"
chmod 644 "$DESKTOP_FILE"

if command -v desktop-file-validate >/dev/null 2>&1; then
    desktop-file-validate "$DESKTOP_FILE"
fi

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPLICATIONS_DIR" >/dev/null 2>&1 || true
fi

if command -v kbuildsycoca6 >/dev/null 2>&1; then
    kbuildsycoca6 --noincremental >/dev/null 2>&1 || true
elif command -v kbuildsycoca5 >/dev/null 2>&1; then
    kbuildsycoca5 --noincremental >/dev/null 2>&1 || true
fi

echo "Installed KDE/XDG desktop launcher: $DESKTOP_FILE"
