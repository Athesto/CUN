#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"

if [[ -f "$ROOT_DIR/.env" ]]; then
    set -a
    # shellcheck disable=SC1091
    source "$ROOT_DIR/.env"
    set +a
fi

PORT="${PORT:-8000}"
printf 'Starting FastAPI (uv) on http://localhost:%s and Vite (Vue 3) on http://localhost:5173\n' "$PORT"

uv run --directory "$BACKEND_DIR" uvicorn app.main:app --reload --host 0.0.0.0 --port "$PORT" &
BACKEND_PID=$!

(cd "$FRONTEND_DIR" && ./node_modules/.bin/vite) &
FRONTEND_PID=$!

trap 'kill "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true' EXIT INT TERM
wait "$BACKEND_PID" "$FRONTEND_PID"
