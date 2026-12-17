# Desarrollo Web (CUN) — 3 Productos (Vue 3 + FastAPI + uv + Docker)

Repositorio de la asignatura **Desarrollo Web (CUN)** organizado en **3 productos**:
1. **[index.html](./index.html)** — Tutorial y bitácora de la clase en un solo archivo (GitHub Pages).
2. **Proyecto ACA (`app/` — `backend/` + `frontend/` + `Dockerfile`)** — *Sistema de Gestión de Cursos y Tutorías (CUN)* construido con **Vue 3 + Vite + Vue Router** y **Python (FastAPI + uv)**. Los documentos e informes del entregable viven en **`aca/`** (como [Formato_ACA_Desarrollo_Web.pdf](./aca/Formato_ACA_Desarrollo_Web.pdf)).
3. **[arquitectura.html](./arquitectura.html)** — Recorrido interactivo del código (`uv`, FastAPI, Vue 3, PyTest, Docker, `run.sh`) y comparativa de despliegue en **Railway, Render, AWS ECS (Fargate) y Oracle Cloud VM**.

## Endpoints de la app
- `GET /` — Interfaz SPA en Vue 3 compilada y servida por FastAPI.
- `GET /api/health` — Healthcheck para Docker, Railway, Render, ECS y OCI.
- `GET /api/hello?name=CUN` — Endpoint de verificación con timestamp UTC.
- `GET /docs` — Documentación interactiva Swagger/OpenAPI.
- `GET /local.sh` — Instalador 1-línea para levantar el contenedor localmente con `curl`.

---

## Levantar localmente (sin clonar el repositorio)

### Opción 1 — Rápida (solo el contenedor de la app, sin PostgreSQL externo)
```bash
docker run --rm -p 8000:8000 athesto/cun-desarrollo-web:latest
```

### Opción 2 — Stack completo estilo Coolify / Oracle VM (App + PostgreSQL persistente)
Usa `app/docker-compose.prod.yml` directamente desde GitHub Pages:

```bash
# Directo en 1 línea (sin descargar archivos):
curl -fsSL https://athesto.github.io/CUN/cursos/desarrollo-web/app/docker-compose.prod.yml | docker compose -f - up -d

# O guardando el archivo en tu servidor / PC:
curl -fsSLO https://athesto.github.io/CUN/cursos/desarrollo-web/app/docker-compose.prod.yml
docker compose -f docker-compose.prod.yml up -d
```

### Opción 3 — Desarrollo local desde el repositorio clonado (`build: .` + PostgreSQL)
```bash
docker compose -f app/docker-compose.yml up --build
```

---

## Uso rápido con `./run.sh`

```bash
./run.sh --help              # Ver todos los comandos
./run.sh setup               # uv sync + npm ci + .env
./run.sh check               # Compila Vue 3, corre uv run pytest y smoke test integrado
./run.sh test                # Corre solo PyTest (acepta args extra, ej: -k health)
./run.sh dev                 # Levanta FastAPI (--reload) + Vite (Vue 3) juntos
./run.sh start 8000          # Sirve el full-stack compilado como en producción
./run.sh docker-build        # Construye la imagen multi-stage (Node -> Python + uv)
./run.sh docker-start 10000  # Corre el contenedor simulando PORT=10000
./run.sh docker-push         # Compila linux/amd64 y publica IMAGE_NAME (o el tag que pases)
./run.sh clean               # Limpia dist y cachés (--all también borra .venv/node_modules)
```
