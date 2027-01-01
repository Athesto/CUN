import os
import subprocess
import sys
from pathlib import Path

from sqlalchemy import create_engine, inspect, text


BACKEND = Path(__file__).resolve().parents[1]


def ejecutar(codigo, archivo, ambiente="test"):
    entorno = {**os.environ, "DATABASE_URL": f"sqlite:///{archivo}", "APP_ENV": ambiente}
    return subprocess.run(
        [sys.executable, "-c", codigo], cwd=BACKEND, env=entorno,
        capture_output=True, text=True,
    )


def test_arranque_crea_tablas_y_registra_migracion(tmp_path):
    archivo = tmp_path / "nueva.db"
    codigo = (
        "from fastapi.testclient import TestClient; from main import app; "
        "client = TestClient(app); client.__enter__(); client.__exit__(None, None, None)"
    )
    for _ in range(2):
        resultado = ejecutar(codigo, archivo)
        assert resultado.returncode == 0, resultado.stderr
    motor = create_engine(f"sqlite:///{archivo}")
    assert {"cursos", "tutorias", "alembic_version"} <= set(inspect(motor).get_table_names())
    with motor.connect() as conexion:
        assert conexion.execute(text("SELECT version_num FROM alembic_version")).scalar() == "001_inicial"
    motor.dispose()


def test_arranque_en_desarrollo_carga_ejemplos_sin_duplicar(tmp_path):
    archivo = tmp_path / "desarrollo.db"
    codigo = (
        "from fastapi.testclient import TestClient; from main import app; "
        "client = TestClient(app); client.__enter__(); client.__exit__(None, None, None)"
    )
    for _ in range(2):
        resultado = ejecutar(codigo, archivo, "development")
        assert resultado.returncode == 0, resultado.stderr
    motor = create_engine(f"sqlite:///{archivo}")
    with motor.connect() as conexion:
        assert conexion.execute(text("SELECT count(*) FROM cursos")).scalar() == 3
        assert conexion.execute(text("SELECT count(*) FROM tutorias")).scalar() == 3
    motor.dispose()


def test_arranque_en_produccion_no_carga_ejemplos(tmp_path):
    archivo = tmp_path / "produccion.db"
    codigo = (
        "from fastapi.testclient import TestClient; from main import app; "
        "client = TestClient(app); client.__enter__(); client.__exit__(None, None, None)"
    )
    resultado = ejecutar(codigo, archivo, "production")
    assert resultado.returncode == 0, resultado.stderr
    motor = create_engine(f"sqlite:///{archivo}")
    with motor.connect() as conexion:
        assert conexion.execute(text("SELECT count(*) FROM cursos")).scalar() == 0
    motor.dispose()


def test_migracion_conserva_datos_existentes(tmp_path):
    archivo = tmp_path / "existente.db"
    codigo = (
        "from database import Base, engine; from models import Curso; "
        "from sqlalchemy.orm import Session; Base.metadata.create_all(engine); "
        "s = Session(engine); s.add(Curso(codigo='A1', nombre='Anterior', "
        "creditos=3, cupo=30, docente='Docente')); s.commit()"
    )
    resultado = ejecutar(codigo, archivo)
    assert resultado.returncode == 0, resultado.stderr
    resultado = ejecutar("from migrations.runner import migrar; migrar(); migrar()", archivo)
    assert resultado.returncode == 0, resultado.stderr
    motor = create_engine(f"sqlite:///{archivo}")
    with motor.connect() as conexion:
        assert conexion.execute(text("SELECT nombre FROM cursos WHERE codigo='A1'")).scalar() == "Anterior"
    motor.dispose()


def test_esquema_incompatible_no_se_marca_como_migrado(tmp_path):
    archivo = tmp_path / "incompatible.db"
    motor = create_engine(f"sqlite:///{archivo}")
    with motor.begin() as conexion:
        conexion.execute(text("CREATE TABLE cursos (id INTEGER PRIMARY KEY, nombre TEXT)"))
        conexion.execute(text("INSERT INTO cursos (id, nombre) VALUES (1, 'Conservar')"))
    resultado = ejecutar("from migrations.runner import migrar; migrar()", archivo)
    assert resultado.returncode != 0
    with motor.connect() as conexion:
        assert conexion.execute(text("SELECT nombre FROM cursos WHERE id=1")).scalar() == "Conservar"
        if "alembic_version" in inspect(conexion).get_table_names():
            assert conexion.execute(text("SELECT count(*) FROM alembic_version")).scalar() == 0
    motor.dispose()
