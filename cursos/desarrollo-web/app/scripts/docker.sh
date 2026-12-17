#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"

ENV_IMAGE_NAME="${IMAGE_NAME:-}"
ENV_PORT="${PORT:-}"
if [[ -f "$ROOT_DIR/.env" ]]; then
    set -a
    # shellcheck disable=SC1091
    source "$ROOT_DIR/.env"
    set +a
fi

IMAGE_NAME="${ENV_IMAGE_NAME:-${IMAGE_NAME:-athesto/cun-desarrollo-web:latest}}"
PORT="${ENV_PORT:-${PORT:-8000}}"

if ! command -v docker >/dev/null 2>&1; then
    printf 'Error: required command not found: docker\n' >&2
    exit 1
fi

if ! docker info >/dev/null 2>&1; then
    printf 'Error: Docker daemon is not running. Start Docker Desktop and try again.\n' >&2
    exit 1
fi

action="${1:-}"
shift || true

case "$action" in
    build)
        tag="${1:-$IMAGE_NAME}"
        printf 'Building Docker image %s...\n' "$tag"
        docker build -t "$tag" "$ROOT_DIR"
        ;;
    start)
        port="${1:-$PORT}"
        tag="${2:-$IMAGE_NAME}"
        printf 'Starting container %s on http://localhost:%s (PORT=%s)...\n' "$tag" "$port" "$port"
        docker run --rm -e "PORT=$port" -p "${port}:${port}" "$tag"
        ;;
    push)
        tag="${1:-$IMAGE_NAME}"
        if [[ "$tag" != */* ]]; then
            printf 'Error: image tag must include a registry or username (e.g. athesto/cun-desarrollo-web:latest or ghcr.io/athesto/cun/desarrollo-web:latest)\n' >&2
            exit 1
        fi
        printf 'Building and pushing linux/amd64 image %s...\n' "$tag"
        docker buildx build --platform linux/amd64 -t "$tag" --push "$ROOT_DIR"
        ;;
    *)
        printf 'Unknown docker action: %s\n' "$action" >&2
        exit 1
        ;;
esac
