import os
from secrets import compare_digest
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from dotenv import dotenv_values
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, Response, status
from fastapi.responses import FileResponse
from fastapi.security import APIKeyHeader
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from migrations.runner import migrar
from models import (
    Curso,
    CursoCreate,
    CursoOut,
    CursoUpdate,
    Tutoria,
    TutoriaCreate,
    TutoriaOut,
    TutoriaUpdate,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    migrar()
    if os.getenv("APP_ENV", "development").strip().lower() in {"development", "dev"}:
        from seeds.ejemplos import main as cargar_ejemplos

        cargar_ejemplos()
    yield

app = FastAPI(
    title="ACA Desarrollo Web API",
    version="0.3.0",
    description="API REST para la gestión de cursos y tutorías (ACA Desarrollo Web - CUN).",
    lifespan=lifespan,
)
environment = os.getenv("APP_ENV", "development")
if environment.strip().lower() in {"development", "dev"} and not os.getenv("API_KEY"):
    clave_local = dotenv_values(Path(__file__).resolve().parent.parent / ".env").get("API_KEY")
    if clave_local:
        os.environ["API_KEY"] = clave_local
static = Path(os.getenv("STATIC_DIR", Path(__file__).resolve().parent / "static"))

DbSession = Annotated[Session, Depends(get_db)]
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def validar_api_key(clave: Annotated[str | None, Depends(api_key_header)]):
    esperada = os.getenv("API_KEY")
    if not esperada or not esperada.strip():
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "API key no configurada")
    if clave is None or not compare_digest(clave.encode(), esperada.encode()):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "API key incorrecta o ausente")


api_router = APIRouter(prefix="/api", dependencies=[Depends(validar_api_key)])


@api_router.get("/auth")
def autenticar():
    return {"status": "ok"}


def _buscar_curso(db: Session, curso_id: int) -> Curso:
    curso = db.get(Curso, curso_id)
    if curso is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Curso no encontrado")
    return curso


def _buscar_tutoria(db: Session, tutoria_id: int) -> Tutoria:
    tutoria = db.get(Tutoria, tutoria_id)
    if tutoria is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Tutoría no encontrada")
    return tutoria


def _validar_codigo_disponible(db: Session, codigo: str, excluir_id: int | None = None) -> None:
    stmt = select(Curso).where(func.upper(Curso.codigo) == codigo.upper())
    if excluir_id is not None:
        stmt = stmt.where(Curso.id != excluir_id)
    if db.scalar(stmt) is not None:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Ya existe un curso con el código '{codigo}'",
        )


def _codigo_duplicado(codigo: str) -> HTTPException:
    return HTTPException(
        status.HTTP_409_CONFLICT,
        f"Ya existe un curso con el código '{codigo}'",
    )


def _curso_tiene_tutorias(db: Session, curso_id: int) -> bool:
    stmt = select(Tutoria.id).where(Tutoria.curso_id == curso_id).limit(1)
    return db.scalar(stmt) is not None


def _error_curso_con_tutorias() -> HTTPException:
    return HTTPException(
        status.HTTP_409_CONFLICT,
        "No se puede eliminar el curso porque tiene tutorías asociadas",
    )


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "aca-desarrollo-web", "environment": environment}


# ---------------------------------------------------------------------------
# CRUD de cursos
# ---------------------------------------------------------------------------


@api_router.get("/cursos", response_model=list[CursoOut])
def listar_cursos(
    db: DbSession,
    q: str | None = Query(default=None, max_length=100),
    docente: str | None = Query(default=None, max_length=100),
    creditos: int | None = Query(default=None, ge=1, le=10),
):
    stmt = select(Curso)
    if q and q.strip():
        patron = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                Curso.codigo.ilike(patron),
                Curso.nombre.ilike(patron),
                Curso.docente.ilike(patron),
            )
        )
    if docente and docente.strip():
        stmt = stmt.where(Curso.docente.ilike(f"%{docente.strip()}%"))
    if creditos is not None:
        stmt = stmt.where(Curso.creditos == creditos)
    return db.scalars(stmt.order_by(Curso.id)).all()


@api_router.post("/cursos", response_model=CursoOut, status_code=status.HTTP_201_CREATED)
def crear_curso(datos: CursoCreate, db: DbSession):
    _validar_codigo_disponible(db, datos.codigo)
    curso = Curso(**datos.model_dump())
    db.add(curso)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise _codigo_duplicado(datos.codigo) from exc
    db.refresh(curso)
    return curso


@api_router.get("/cursos/{curso_id}", response_model=CursoOut)
def obtener_curso(curso_id: int, db: DbSession):
    return _buscar_curso(db, curso_id)


@api_router.put("/cursos/{curso_id}", response_model=CursoOut)
def actualizar_curso(curso_id: int, datos: CursoUpdate, db: DbSession):
    curso = _buscar_curso(db, curso_id)
    cambios = datos.model_dump(exclude_unset=True)
    if "codigo" in cambios:
        _validar_codigo_disponible(db, cambios["codigo"], excluir_id=curso_id)
    codigo = cambios.get("codigo", curso.codigo)
    for campo, valor in cambios.items():
        setattr(curso, campo, valor)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise _codigo_duplicado(codigo) from exc
    db.refresh(curso)
    return curso


@api_router.delete("/cursos/{curso_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_curso(curso_id: int, db: DbSession):
    curso = _buscar_curso(db, curso_id)
    if _curso_tiene_tutorias(db, curso_id):
        raise _error_curso_con_tutorias()
    db.delete(curso)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise _error_curso_con_tutorias() from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@api_router.get("/cursos/{curso_id}/tutorias", response_model=list[TutoriaOut])
def listar_tutorias_de_curso(curso_id: int, db: DbSession):
    _buscar_curso(db, curso_id)
    stmt = select(Tutoria).where(Tutoria.curso_id == curso_id).order_by(Tutoria.fecha, Tutoria.id)
    return db.scalars(stmt).all()


# ---------------------------------------------------------------------------
# CRUD de tutorías
# ---------------------------------------------------------------------------


@api_router.get("/tutorias", response_model=list[TutoriaOut])
def listar_tutorias(
    db: DbSession,
    curso_id: int | None = Query(default=None, ge=1),
    q: str | None = Query(default=None, max_length=100),
):
    stmt = select(Tutoria)
    if curso_id is not None:
        stmt = stmt.where(Tutoria.curso_id == curso_id)
    if q and q.strip():
        stmt = stmt.where(Tutoria.tutor.ilike(f"%{q.strip()}%"))
    return db.scalars(stmt.order_by(Tutoria.fecha, Tutoria.id)).all()


@api_router.post("/tutorias", response_model=TutoriaOut, status_code=status.HTTP_201_CREATED)
def crear_tutoria(datos: TutoriaCreate, db: DbSession):
    _buscar_curso(db, datos.curso_id)
    tutoria = Tutoria(**datos.model_dump())
    db.add(tutoria)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "No se pudo guardar la tutoría porque el curso ya no existe",
        ) from exc
    db.refresh(tutoria)
    return tutoria


@api_router.get("/tutorias/{tutoria_id}", response_model=TutoriaOut)
def obtener_tutoria(tutoria_id: int, db: DbSession):
    return _buscar_tutoria(db, tutoria_id)


@api_router.put("/tutorias/{tutoria_id}", response_model=TutoriaOut)
def actualizar_tutoria(tutoria_id: int, datos: TutoriaUpdate, db: DbSession):
    tutoria = _buscar_tutoria(db, tutoria_id)
    cambios = datos.model_dump(exclude_unset=True)
    if "curso_id" in cambios:
        _buscar_curso(db, cambios["curso_id"])
    for campo, valor in cambios.items():
        setattr(tutoria, campo, valor)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "No se pudo guardar la tutoría porque el curso ya no existe",
        ) from exc
    db.refresh(tutoria)
    return tutoria


@api_router.delete("/tutorias/{tutoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_tutoria(tutoria_id: int, db: DbSession):
    tutoria = _buscar_tutoria(db, tutoria_id)
    db.delete(tutoria)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------------------------------------------------------------------------
# Vue: archivos compilados y rutas del navegador
# ---------------------------------------------------------------------------

app.include_router(api_router)

if (static / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=static / "assets"), name="assets")


if (static / "index.html").is_file():

    @app.get("/{path:path}", include_in_schema=False)
    def frontend(path: str):
        if path == "api" or path.startswith("api/"):
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Endpoint no encontrado")
        return FileResponse(static / "index.html")

else:

    @app.get("/", include_in_schema=False)
    def home():
        return {
            "message": "Backend FastAPI activo. Usa Vite en desarrollo.",
            "endpoints": [
                "/api/health",
                "/api/cursos",
                "/api/tutorias",
                "/docs",
            ],
        }
