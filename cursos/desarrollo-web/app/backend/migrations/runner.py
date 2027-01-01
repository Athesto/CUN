"""Aplica las migraciones de la base de datos."""

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import text

from database import engine


def migrar():
    config = Config()
    config.set_main_option("script_location", str(Path(__file__).resolve().parent))
    with engine.begin() as conexion:
        if conexion.dialect.name == "sqlite":
            conexion.exec_driver_sql("BEGIN IMMEDIATE")
        elif conexion.dialect.name == "postgresql":
            conexion.execute(text("SELECT pg_advisory_xact_lock(55555101)"))
        config.attributes["connection"] = conexion
        command.upgrade(config, "head")
