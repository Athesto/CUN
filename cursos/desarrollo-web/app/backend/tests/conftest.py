import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

TEST_DB = Path(tempfile.gettempdir()) / f"aca_desarrollo_web_test_{os.getpid()}.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"
os.environ.setdefault("APP_ENV", "test")
os.environ["API_KEY"] = "clave-de-pruebas"

from database import Base, engine  # noqa: E402
from main import app  # noqa: E402


@pytest.fixture(autouse=True)
def base_de_datos_limpia():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client():
    return TestClient(app, headers={"X-API-Key": "clave-de-pruebas"})


@pytest.fixture(scope="session", autouse=True)
def limpiar_archivo_pruebas():
    yield
    engine.dispose()
    TEST_DB.unlink(missing_ok=True)


@pytest.fixture
def curso_payload():
    return {
        "codigo": "DW-101",
        "nombre": "Desarrollo Web",
        "creditos": 4,
        "cupo": 30,
        "docente": "Ada Lovelace",
    }
