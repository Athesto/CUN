# 1. Compilar Vue
FROM node:20-alpine AS frontend
WORKDIR /frontend
COPY frontend/ .
RUN npm ci && npm run build

# 2. Ejecutar FastAPI con el frontend compilado
FROM ghcr.io/astral-sh/uv:python3.12-trixie-slim
WORKDIR /app
COPY backend/ .
RUN uv sync --locked --no-dev
COPY --from=frontend /frontend/dist ./static

ENV APP_ENV=development
EXPOSE 8000
RUN useradd --create-home appuser
USER appuser
CMD ["sh", "-c", "exec .venv/bin/uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
