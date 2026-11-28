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

OPEN_BROWSER=1
if [ "${JEB_NO_OPEN:-0}" = "1" ]; then
    OPEN_BROWSER=0
fi

for arg in "$@"; do
    case "$arg" in
        --no-open)
            OPEN_BROWSER=0
            ;;
        -h|--help)
            echo "Usage: ./start-reading-demo.sh [--no-open]"
            echo "Starts the isolated synthetic reading desk on loopback and opens the browser on Wayland/X11 sessions."
            exit 0
            ;;
        *)
            echo "Unknown option: $arg (use --no-open or --help)" >&2
            exit 2
            ;;
    esac
done

maybe_pause() {
    if [ "${JEB_PAUSE_ON_ERROR:-0}" = "1" ] && [ -t 0 ]; then
        printf "Press Enter to close..." >&2
        read -r _ || true
    fi
}

ROOT=$(resolve_root "$0")
cd "$ROOT"

echo "JSB - synthetic reading practice with private notes"
echo "This opens the invented examples, not an actual Bible text."
echo "Leave this terminal open while reading. Stop with Ctrl+C."
echo ""

if ! command -v node >/dev/null 2>&1 || ! node -e 'process.exit(Number(process.versions.node.split(".")[0]) >= 22 ? 0 : 1)' >/dev/null 2>&1; then
    echo "Node.js 22 or later is needed. On Fedora: sudo dnf install nodejs" >&2
    echo "See README.md for the local viewer setup." >&2
    maybe_pause
    exit 2
fi

PYTHON="$ROOT/.venv/bin/python"
if [ ! -x "$PYTHON" ]; then
    echo "The local Python environment is missing. Follow the Linux setup in README.md." >&2
    maybe_pause
    exit 2
fi

PORT="${PORT:-5187}"
case "$PORT" in
    ''|*[!0-9]*)
        echo "PORT must be an integer from 1024 to 65535." >&2
        maybe_pause
        exit 2
        ;;
esac
if [ "$PORT" -lt 1024 ] || [ "$PORT" -gt 65535 ]; then
    echo "PORT must be an integer from 1024 to 65535." >&2
    maybe_pause
    exit 2
fi

URL="http://127.0.0.1:${PORT}/#desk"

find_opener() {
    for candidate in xdg-open kde-open kde-open5 kioclient kioclient5; do
        if command -v "$candidate" >/dev/null 2>&1; then
            echo "$candidate"
            return 0
        fi
    done
    return 1
}

server_pid=""
opener_pid=""
interrupted=0

cleanup() {
    if [ -n "$opener_pid" ]; then
        kill "$opener_pid" >/dev/null 2>&1 || true
    fi
}

handle_signal() {
    interrupted=1
    if [ -n "$server_pid" ]; then
        kill "$server_pid" >/dev/null 2>&1 || true
    fi
    cleanup
}

trap cleanup EXIT
trap handle_signal INT TERM HUP

PORT="$PORT" node "$ROOT/web/reading-dev.mjs" --synthetic &
server_pid=$!

if [ "$OPEN_BROWSER" = "1" ] && [ -n "${WAYLAND_DISPLAY:-}${DISPLAY:-}" ]; then
    if OPENER=$(find_opener); then
        (
            if node -e '
const net = require("node:net");
const port = Number(process.argv[1]);
const serverPid = Number(process.argv[2]);
const deadline = Date.now() + 20000;
function probe() {
  try { process.kill(serverPid, 0); } catch { process.exit(1); }
  const sock = net.connect({ host: "127.0.0.1", port });
  sock.once("connect", () => { sock.end(); process.exit(0); });
  sock.once("error", () => {
    if (Date.now() >= deadline) process.exit(1);
    setTimeout(probe, 150);
  });
}
probe();
' "$PORT" "$server_pid"; then
                case "$OPENER" in
                    kioclient|kioclient5) "$OPENER" exec "$URL" >/dev/null 2>&1 || true ;;
                    *) "$OPENER" "$URL" >/dev/null 2>&1 || true ;;
                esac
            fi
        ) &
        opener_pid=$!
    fi
fi

set +e
wait "$server_pid"
exit_code=$?
set -e

if [ "$interrupted" = "1" ]; then
    exit 0
fi

if [ "$exit_code" -ne 0 ]; then
    echo "" >&2
    echo "The reading desk could not start. Existing notes have been preserved." >&2
    echo "See docs/READING_DESK_FIRST_SESSION.md and the error above." >&2
    maybe_pause
fi

exit "$exit_code"
