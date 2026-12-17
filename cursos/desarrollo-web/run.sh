#!/usr/bin/env bash
set -euo pipefail # ExitOnError | UnsetError | PipelineFail

#------------------------------------------------------------------------------
# METADATA AND HELP
#------------------------------------------------------------------------------

PROGRAM=$(basename "$0")
ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$ROOT_DIR/app"
SCRIPTS_DIR="$APP_DIR/scripts"
BACKEND_DIR="$APP_DIR/backend"
FRONTEND_DIR="$APP_DIR/frontend"
VENV_DIR="$BACKEND_DIR/.venv"
IMAGE_NAME="${IMAGE_NAME:-athesto/cun-desarrollo-web:latest}"
DEFAULT_ARG='--help'

HELP=$(cat <<EOF
Usage: ./${PROGRAM} [command [args...]]
       ./${PROGRAM} --help

Setup, build, test, run, and package the ACA Desarrollo Web app (FastAPI + uv + Vue 3 + Docker).

Commands:
  setup                     Sync Python deps with uv, install Node deps, and initialize .env
  build                     Build the Vue 3 (Vite) frontend into app/frontend/dist
  test [pytest-args...]     Run backend PyTest suite via uv
  check                     Run build, PyTest suite, and integrated Vue SPA + API smoke test
  dev                       Run FastAPI (reload) and Vite dev server concurrently
  start [port]              Build frontend if needed and serve full-stack app locally
  docker-build [tag]        Build the multi-stage Docker image (default: ${IMAGE_NAME})
  docker-start [port] [tag] Run the Docker container with dynamic PORT (simulates Render/Railway)
  docker-push [image:tag]   Build for linux/amd64 and push to Docker Hub / GHCR
  clean [--all]             Remove build/test caches (--all also removes .venv & node_modules)

Options:
  --help, -h                Show this help and exit

Examples:
  ./${PROGRAM} setup
  ./${PROGRAM} check
  ./${PROGRAM} test -k health
  ./${PROGRAM} dev
  ./${PROGRAM} start 8000
  ./${PROGRAM} docker-build
  ./${PROGRAM} docker-start 10000
  ./${PROGRAM} docker-push ghcr.io/athesto/cun/desarrollo-web:latest
  ./${PROGRAM} clean
EOF
)

if [[ "${1:-$DEFAULT_ARG}" == "--help" || "${1:-$DEFAULT_ARG}" == "-h" ]]; then
    printf '%s\n' "$HELP"
    exit 0
fi

#------------------------------------------------------------------------------
# FUNCTIONS
#------------------------------------------------------------------------------

_ensure_ready() {
    if [[ ! -x "$VENV_DIR/bin/python" || ! -d "$FRONTEND_DIR/node_modules" ]]; then
        setup
    fi
}

setup() {
    "$SCRIPTS_DIR/setup.sh"
}

build() {
    _ensure_ready
    printf 'Building Vue 3 frontend...\n'
    (cd "$FRONTEND_DIR" && ./node_modules/.bin/vite build)
}

test() {
    _ensure_ready
    printf 'Running backend PyTest suite (uv)...\n'
    uv run --no-sync --directory "$BACKEND_DIR" pytest -v "$@"
}

check() {
    build
    test
    printf 'Running integrated FastAPI + Vue 3 smoke test...\n'
    PYTHONPATH="$BACKEND_DIR" STATIC_DIR="$FRONTEND_DIR/dist" uv run --no-sync --directory "$BACKEND_DIR" \
        python "$SCRIPTS_DIR/check.py"
}

dev() {
    _ensure_ready
    "$SCRIPTS_DIR/dev.sh"
}

start() {
    _ensure_ready
    if [[ ! -f "$FRONTEND_DIR/dist/index.html" ]]; then
        build
    fi

    local port="${1:-${PORT:-8000}}"
    printf 'Starting full-stack server on http://localhost:%s\n' "$port"
    STATIC_DIR="$FRONTEND_DIR/dist" uv run --no-sync --directory "$BACKEND_DIR" \
        uvicorn app.main:app --host 0.0.0.0 --port "$port"
}

docker-build() {
    "$SCRIPTS_DIR/docker.sh" build "$@"
}

docker-start() {
    "$SCRIPTS_DIR/docker.sh" start "$@"
}

docker-push() {
    "$SCRIPTS_DIR/docker.sh" push "$@"
}

clean() {
    rm -rf -- \
        "$FRONTEND_DIR/dist" \
        "$FRONTEND_DIR/.vite" \
        "$ROOT_DIR/.pytest_cache" \
        "$APP_DIR/.pytest_cache" \
        "$BACKEND_DIR/.pytest_cache"
    find "$BACKEND_DIR" -type d -name '__pycache__' -prune -exec rm -rf -- {} +

    if [[ "${1:-}" == "--all" ]]; then
        rm -rf -- "$VENV_DIR" "$FRONTEND_DIR/node_modules"
        printf 'Cleaned build artifacts, caches, .venv, and node_modules.\n'
    else
        printf 'Cleaned build artifacts and caches.\n'
    fi
}

#------------------------------------------------------------------------------
# ENTRYPOINT
#------------------------------------------------------------------------------

command="${1:-$DEFAULT_ARG}"
if [[ "$command" == _* ]] || ! declare -F -- "$command" >/dev/null; then
    printf 'Unknown command: %s\n' "$command" >&2
    exit 1
fi

TIMEFORMAT="Task completed in %3lR"
if [[ $# -gt 1 ]]; then
    time "$command" "${@:2}"
else
    time "$command"
fi
