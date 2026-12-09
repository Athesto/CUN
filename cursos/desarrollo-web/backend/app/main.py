from datetime import datetime, timezone
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles

APP_ENV = os.getenv("APP_ENV", "development")
STATIC_DIR = Path(
    os.getenv("STATIC_DIR", str(Path(__file__).resolve().parent.parent / "static"))
).resolve()


def _resolve_local_script() -> Path:
    env_path = os.getenv("LOCAL_SCRIPT_PATH")
    if env_path:
        return Path(env_path).resolve()
    candidates = [
        Path(__file__).resolve().parent.parent / "scripts" / "local.sh",
        Path(__file__).resolve().parent.parent.parent / "scripts" / "local.sh",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return candidates[0]

app = FastAPI(
    title="ACA Desarrollo Web API",
    version="0.2.0",
    description="API REST con FastAPI y uv para el Sistema de Gestión de Cursos y Tutorías (CUN).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", tags=["Sistema"])
def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "aca-desarrollo-web",
        "environment": APP_ENV,
    }


@app.get("/api/hello", tags=["Sistema"])
def hello(name: str = Query(default="Mundo", min_length=1, max_length=60)) -> dict[str, str]:
    clean_name = name.strip() or "Mundo"
    return {
        "message": f"Hola, {clean_name}! FastAPI + uv + Vue 3 corriendo en Docker.",
        "service": "ACA Desarrollo Web — CUN",
        "environment": APP_ENV,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/local.sh", tags=["Sistema"], response_class=PlainTextResponse)
def get_local_script() -> PlainTextResponse:
    script_path = _resolve_local_script()
    if not script_path.is_file():
        raise HTTPException(status_code=404, detail="Script local.sh no disponible")
    return PlainTextResponse(
        content=script_path.read_text(encoding="utf-8"),
        media_type="text/x-shellscript; charset=utf-8",
    )


if (STATIC_DIR / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")


@app.get("/", include_in_schema=False)
def serve_root():
    index_file = STATIC_DIR / "index.html"
    if index_file.is_file():
        return FileResponse(index_file)
    return JSONResponse(
        {
            "message": "Backend FastAPI activo. Compila el frontend o usa Vite en desarrollo.",
            "endpoints": ["/api/health", "/api/hello", "/docs"],
        }
    )


@app.get("/{full_path:path}", include_in_schema=False)
def serve_spa(full_path: str):
    if full_path == "api" or full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="Endpoint no encontrado")

    if STATIC_DIR.is_dir():
        candidate = (STATIC_DIR / full_path).resolve()
        try:
            candidate.relative_to(STATIC_DIR)
        except ValueError:
            raise HTTPException(status_code=404, detail="Recurso no encontrado")

        if candidate.is_file():
            return FileResponse(candidate)

        index_file = STATIC_DIR / "index.html"
        if index_file.is_file():
            return FileResponse(index_file)

    raise HTTPException(status_code=404, detail="Recurso no encontrado")
