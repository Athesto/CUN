from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


# ---------------------------------------------------------------------------
# Modelos SQLAlchemy
# ---------------------------------------------------------------------------


class Curso(Base):
    __tablename__ = "cursos"

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    creditos: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    cupo: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    docente: Mapped[str] = mapped_column(String(100), nullable=False)

    tutorias: Mapped[list["Tutoria"]] = relationship(
        back_populates="curso",
        passive_deletes=True,
    )


class Tutoria(Base):
    __tablename__ = "tutorias"

    id: Mapped[int] = mapped_column(primary_key=True)
    curso_id: Mapped[int] = mapped_column(
        ForeignKey("cursos.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    tutor: Mapped[str] = mapped_column(String(100), nullable=False)
    cupo: Mapped[int] = mapped_column(Integer, nullable=False, default=5)

    curso: Mapped[Curso] = relationship(back_populates="tutorias")


# ---------------------------------------------------------------------------
# Esquemas Pydantic
# ---------------------------------------------------------------------------


def _limpiar_texto(valor: str, campo: str) -> str:
    if valor is None:
        raise ValueError(f"{campo} es obligatorio")
    valor = valor.strip()
    if not valor:
        raise ValueError(f"{campo} no puede estar vacío")
    return valor


def _normalizar_codigo(valor: str) -> str:
    codigo = _limpiar_texto(valor, "codigo").upper()
    if not 2 <= len(codigo) <= 20:
        raise ValueError("codigo debe tener entre 2 y 20 caracteres")
    return codigo


class CursoBase(BaseModel):
    codigo: str = Field(min_length=2, max_length=20)
    nombre: str = Field(min_length=2, max_length=120)
    creditos: int = Field(ge=1, le=10)
    cupo: int = Field(ge=1, le=500)
    docente: str = Field(min_length=2, max_length=100)

    @field_validator("codigo")
    @classmethod
    def validar_codigo(cls, valor: str):
        return _normalizar_codigo(valor)

    @field_validator("nombre", "docente")
    @classmethod
    def validar_textos(cls, valor: str, info):
        return _limpiar_texto(valor, info.field_name)


class CursoCreate(CursoBase):
    pass


class CursoUpdate(BaseModel):
    codigo: str | None = Field(default=None, min_length=2, max_length=20)
    nombre: str | None = Field(default=None, min_length=2, max_length=120)
    creditos: int | None = Field(default=None, ge=1, le=10)
    cupo: int | None = Field(default=None, ge=1, le=500)
    docente: str | None = Field(default=None, min_length=2, max_length=100)

    @field_validator("codigo")
    @classmethod
    def validar_codigo(cls, valor: str | None):
        if valor is None:
            raise ValueError("codigo es obligatorio")
        return _normalizar_codigo(valor)

    @field_validator("nombre", "docente")
    @classmethod
    def validar_textos(cls, valor: str | None, info):
        if valor is None:
            raise ValueError(f"{info.field_name} es obligatorio")
        return _limpiar_texto(valor, info.field_name)

    @field_validator("creditos", "cupo")
    @classmethod
    def validar_enteros(cls, valor: int | None, info):
        if valor is None:
            raise ValueError(f"{info.field_name} es obligatorio")
        return valor


class CursoOut(CursoBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    # Los registros antiguos pueden carecer de docente. Se pueden consultar
    # y editar; la validación de creación y actualización sigue siendo estricta.
    docente: str = Field(max_length=100)

    @field_validator("nombre", "docente")
    @classmethod
    def validar_textos(cls, valor: str, info):
        if info.field_name == "docente":
            return valor.strip()
        return _limpiar_texto(valor, info.field_name)


class TutoriaBase(BaseModel):
    curso_id: int = Field(ge=1)
    fecha: date
    tutor: str = Field(min_length=2, max_length=100)
    cupo: int = Field(ge=1, le=200)

    @field_validator("tutor")
    @classmethod
    def validar_tutor(cls, valor: str):
        return _limpiar_texto(valor, "tutor")


class TutoriaCreate(TutoriaBase):
    pass


class TutoriaUpdate(BaseModel):
    curso_id: int | None = Field(default=None, ge=1)
    fecha: date | None = None
    tutor: str | None = Field(default=None, min_length=2, max_length=100)
    cupo: int | None = Field(default=None, ge=1, le=200)

    @field_validator("tutor")
    @classmethod
    def validar_tutor(cls, valor: str | None):
        if valor is None:
            raise ValueError("tutor es obligatorio")
        return _limpiar_texto(valor, "tutor")

    @field_validator("curso_id", "fecha", "cupo")
    @classmethod
    def validar_obligatorios(cls, valor, info):
        if valor is None:
            raise ValueError(f"{info.field_name} es obligatorio")
        return valor


class TutoriaOut(TutoriaBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
