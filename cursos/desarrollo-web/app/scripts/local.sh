#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="${IMAGE_NAME:-athesto/cun-desarrollo-web:latest}"
CONTAINER_NAME="${CONTAINER_NAME:-aca-desarrollo-web}"
PORT="${1:-${PORT:-8000}}"

if ! command -v docker >/dev/null 2>&1; then
    printf 'Error: Docker no está instalado. Instálalo desde https://www.docker.com/get-started\n' >&2
    exit 1
fi

if ! docker info >/dev/null 2>&1; then
    printf 'Error: Docker no está corriendo. Abre Docker Desktop y vuelve a intentar.\n' >&2
    exit 1
fi

printf 'Descargando imagen %s...\n' "$IMAGE_NAME"
docker pull "$IMAGE_NAME"

if docker ps -a --format '{{.Names}}' | grep -Fxq "$CONTAINER_NAME"; then
    printf 'Deteniendo contenedor previo (%s)...\n' "$CONTAINER_NAME"
    docker rm -f "$CONTAINER_NAME" >/dev/null
fi

printf 'Iniciando %s en http://localhost:%s ...\n' "$CONTAINER_NAME" "$PORT"
docker run -d \
    --name "$CONTAINER_NAME" \
    -e "PORT=$PORT" \
    -p "${PORT}:${PORT}" \
    "$IMAGE_NAME" >/dev/null

for _ in 1 2 3 4 5 6 7 8 9 10; do
    if curl -fsS "http://127.0.0.1:${PORT}/api/health" >/dev/null 2>&1; then
        printf '\nListo! Proyecto corriendo localmente:\n'
        printf '  App / Tutorial: http://localhost:%s\n' "$PORT"
        printf '  Swagger UI:     http://localhost:%s/docs\n' "$PORT"
        printf '  Healthcheck:    http://localhost:%s/api/health\n\n' "$PORT"
        printf 'Comandos útiles:\n'
        printf '  Ver logs:  docker logs -f %s\n' "$CONTAINER_NAME"
        printf '  Detener:   docker rm -f %s\n' "$CONTAINER_NAME"
        exit 0
    fi
    sleep 1
done

printf 'El contenedor inició, pero /api/health aún no respondió. Revisa: docker logs %s\n' "$CONTAINER_NAME" >&2
exit 1
