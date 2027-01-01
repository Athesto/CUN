import os
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Curso, Tutoria
from seed import main


def test_seed_repetible_y_preserva_datos(monkeypatch):
    monkeypatch.setenv("APP_ENV", "test")
    with SessionLocal.begin() as sesion:
        sesion.add(Curso(codigo="55555", nombre="Curso existente", creditos=2,
                         cupo=25, docente="Docente existente"))

    main()
    main()

    with SessionLocal() as sesion:
        cursos = sesion.scalars(select(Curso).order_by(Curso.codigo)).all()
        tutorias = sesion.scalars(select(Tutoria)).all()
        assert len(cursos) == 3
        assert cursos[0].nombre == "Curso existente"
        assert len(tutorias) == 3
        assert {t.curso_id for t in tutorias} == {c.id for c in cursos}
        assert sesion.scalar(select(func.count()).select_from(Curso)) == 3


def test_seed_bloquea_produccion(monkeypatch):
    monkeypatch.setenv("APP_ENV", " Production ")
    with SessionLocal.begin() as sesion:
        sesion.add(Curso(codigo="OTRO", nombre="Existente", creditos=2,
                         cupo=25, docente="Docente"))

    with pytest.raises(SystemExit, match="producción"):
        main()
    with SessionLocal() as sesion:
        assert sesion.scalar(select(func.count()).select_from(Curso)) == 1
        assert sesion.scalar(select(func.count()).select_from(Tutoria)) == 0


def test_script_funciona_con_base_nueva(tmp_path):
    archivo = tmp_path / "seed.db"
    entorno = {**os.environ, "APP_ENV": "test", "DATABASE_URL": f"sqlite:///{archivo}"}
    script = Path(__file__).resolve().parents[1] / "seed.py"
    for _ in range(2):
        resultado = subprocess.run(
            [sys.executable, str(script)], env=entorno, capture_output=True, text=True
        )
        assert resultado.returncode == 0, resultado.stderr

    motor = create_engine(f"sqlite:///{archivo}")
    with Session(motor) as sesion:
        assert sesion.scalar(select(func.count()).select_from(Curso)) == 3
        assert sesion.scalar(select(func.count()).select_from(Tutoria)) == 3
    motor.dispose()


def test_ejecuciones_simultaneas_no_duplican(tmp_path):
    archivo = tmp_path / "concurrente.db"
    entorno = {**os.environ, "APP_ENV": "test", "DATABASE_URL": f"sqlite:///{archivo}"}
    script = Path(__file__).resolve().parents[1] / "seed.py"
    procesos = [
        subprocess.Popen([sys.executable, str(script)], env=entorno, stderr=subprocess.PIPE)
        for _ in range(2)
    ]
    for proceso in procesos:
        _, error = proceso.communicate(timeout=20)
        assert proceso.returncode == 0, error.decode()

    motor = create_engine(f"sqlite:///{archivo}")
    with Session(motor) as sesion:
        assert sesion.scalar(select(func.count()).select_from(Curso)) == 3
        assert sesion.scalar(select(func.count()).select_from(Tutoria)) == 3
    motor.dispose()
