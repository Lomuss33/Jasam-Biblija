#!/usr/bin/env sh
set -eu

resolve_root() {
    target="$1"
    while [ -L "$target" ]; do
        link_dir=$(CDPATH= cd -- "$(dirname -- "$target")" && pwd -P)
        link_dest=$(readlink "$target")
        case "$link_dest" in
            /*) target="$link_dest" ;;
            *) target="$link_dir/$link_dest" ;;
        esac
    done
    CDPATH= cd -- "$(dirname -- "$target")" && pwd -P
}

ROOT=$(resolve_root "$0")
PYTHON="$ROOT/.venv/bin/python"

if [ ! -x "$PYTHON" ]; then
    echo "This repository needs its local Python 3.13 environment." >&2
    echo "Run the Linux setup steps in README.md, then run ./jeb.sh again." >&2
    exit 2
fi

exec "$PYTHON" -m jeb --root "$ROOT" work "$@"
