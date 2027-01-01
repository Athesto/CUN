#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_DIR

_print_help() {
  cat <<'HELP'
Uso: ./run.sh comando

  setup          Instalar dependencias
  seed           Cargar datos de ejemplo fuera de producción
  build          Compilar Vue
  test           Ejecutar PyTest
  check          Compilar y probar la aplicación
  dev            Iniciar Vue y FastAPI en desarrollo
  start [port]   Iniciar la aplicación compilada
  docker-build   Construir la imagen
  docker-start   Iniciar Docker Compose
  docker-stop    Detener Docker Compose
  clean [--all]  Limpiar archivos generados (conserva la BD local)
HELP
}

main() {
  cd -- "$SCRIPT_DIR"
  if [[ -z "${API_KEY:-}" && -f app/.env ]]; then
    export API_KEY="$(sed -n 's/^API_KEY=//p' app/.env)"
  fi
  local command="${1:-help}"
  if [[ $# -gt 0 ]]; then shift; fi

  case "$command" in
    -h|--help|help) _print_help ;;
    setup)          app/scripts/setup.sh ;;
    seed)           uv run --locked --directory app/backend python seed.py ;;
    build)          build ;;
    test)           test_suite "$@" ;;
    check)          check ;;
    dev)            _ensure_ready; app/scripts/dev.sh ;;
    start)          start "$@" ;;
    docker-build)   docker compose -f app/docker-compose.yml build "$@" ;;
    docker-start)   docker compose -f app/docker-compose.yml up --build ;;
    docker-stop)    docker compose -f app/docker-compose.yml down ;;
    clean)          clean "$@" ;;
    *)              printf 'Comando desconocido: %s\n' "$command" >&2; return 1 ;;
  esac
}

build() {
  _ensure_ready
  npm --prefix app/frontend run build
}

test_suite() {
  _ensure_ready
  uv run --no-sync --directory app/backend pytest -v "$@"
}

check() {
  build
  STATIC_DIR="$PWD/app/frontend/dist" test_suite
}

start() {
  _ensure_ready
  if [[ ! -f app/frontend/dist/index.html ]]; then build; fi
  STATIC_DIR="$PWD/app/frontend/dist" uv run --no-sync --directory app/backend \
    uvicorn main:app --host 0.0.0.0 --port "${1:-${PORT:-8000}}"
}

clean() {
  rm -rf -- app/frontend/dist app/frontend/.vite .pytest_cache \
    app/.pytest_cache app/backend/.pytest_cache
  find app/backend -type d -name '__pycache__' -prune -exec rm -rf -- {} +
  if [[ "${1:-}" == "--all" ]]; then
    rm -rf -- app/backend/.venv app/frontend/node_modules
  fi
}

_ensure_ready() {
  if [[ ! -x app/backend/.venv/bin/python || ! -d app/frontend/node_modules ]]; then
    app/scripts/setup.sh
  fi
}

main "$@"
