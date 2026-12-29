#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

uv run --no-sync --directory backend uvicorn main:app --reload --port 8000 &
backend=$!

(cd frontend && exec ./node_modules/.bin/vite) &
frontend=$!

trap 'kill "$backend" "$frontend" 2>/dev/null || true' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
wait "$backend" "$frontend"
