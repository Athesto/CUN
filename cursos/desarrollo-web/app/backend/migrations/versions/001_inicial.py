"""Crea las tablas iniciales y conserva las existentes."""

from alembic import op
from sqlalchemy import Column, Date, ForeignKey, Integer, MetaData, String, Table, inspect

revision = "001_inicial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    conexion = op.get_bind()
    inspector = inspect(conexion)
    existentes = set(inspector.get_table_names())
    columnas = {
        "cursos": {"id", "codigo", "nombre", "creditos", "cupo", "docente"},
        "tutorias": {"id", "curso_id", "fecha", "tutor", "cupo"},
    }
    if "tutorias" in existentes and "cursos" not in existentes:
        raise RuntimeError("Existen tutorías sin la tabla de cursos")
    for tabla, esperadas in columnas.items():
        if tabla in existentes:
            definiciones = inspector.get_columns(tabla)
            actuales = {columna["name"] for columna in definiciones}
            if not esperadas <= actuales:
                raise RuntimeError(f"La tabla {tabla} existente no coincide con el esquema inicial")
            if inspector.get_pk_constraint(tabla)["constrained_columns"] != ["id"]:
                raise RuntimeError(f"La tabla {tabla} necesita id como clave primaria")
            if any(columna["nullable"] for columna in definiciones
                   if columna["name"] in esperadas and columna["name"] != "id"):
                raise RuntimeError(f"La tabla {tabla} permite valores nulos inesperados")

    if "cursos" in existentes:
        indices = inspector.get_indexes("cursos")
        restricciones = inspector.get_unique_constraints("cursos")
        if not any(
            item.get("unique", True) and item.get("column_names") == ["codigo"]
            for item in [*indices, *restricciones]
        ):
            raise RuntimeError("La tabla cursos necesita un código único")
    if "tutorias" in existentes:
        relaciones = inspector.get_foreign_keys("tutorias")
        if not any(
            relacion["constrained_columns"] == ["curso_id"]
            and relacion["referred_table"] == "cursos"
            and relacion.get("options", {}).get("ondelete", "").upper() == "RESTRICT"
            for relacion in relaciones
        ):
            raise RuntimeError("La relación de tutorías no coincide con el esquema inicial")

    metadata = MetaData()
    cursos = Table(
        "cursos", metadata,
        Column("id", Integer, primary_key=True),
        Column("codigo", String(20), nullable=False),
        Column("nombre", String(120), nullable=False),
        Column("creditos", Integer, nullable=False),
        Column("cupo", Integer, nullable=False),
        Column("docente", String(100), nullable=False),
    )
    tutorias = Table(
        "tutorias", metadata,
        Column("id", Integer, primary_key=True),
        Column("curso_id", Integer, ForeignKey("cursos.id", ondelete="RESTRICT"), nullable=False),
        Column("fecha", Date, nullable=False),
        Column("tutor", String(100), nullable=False),
        Column("cupo", Integer, nullable=False),
    )
    if "cursos" not in existentes:
        cursos.create(conexion)
        op.create_index("ix_cursos_codigo", "cursos", ["codigo"], unique=True)
    if "tutorias" not in existentes:
        tutorias.create(conexion)
        op.create_index("ix_tutorias_curso_id", "tutorias", ["curso_id"])


def downgrade():
    op.drop_table("tutorias")
    op.drop_table("cursos")
