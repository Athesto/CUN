import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.mark.parametrize("method,path", [
    ("GET", "/api/auth"),
    ("GET", "/api/cursos"),
    ("POST", "/api/cursos"),
    ("GET", "/api/cursos/1"),
    ("PUT", "/api/cursos/1"),
    ("DELETE", "/api/cursos/1"),
    ("GET", "/api/cursos/1/tutorias"),
    ("GET", "/api/tutorias"),
    ("POST", "/api/tutorias"),
    ("GET", "/api/tutorias/1"),
    ("PUT", "/api/tutorias/1"),
    ("DELETE", "/api/tutorias/1"),
])
def test_operaciones_requieren_clave(method, path):
    client = TestClient(app)
    for headers in ({}, {"X-API-Key": "incorrecta"}):
        assert client.request(method, path, headers=headers).status_code == 401


def test_clave_valida(client):
    assert client.get("/api/auth").status_code == 200
    assert client.get("/api/cursos").status_code == 200
    assert client.get("/api/tutorias").status_code == 200


def test_sin_clave_configurada(client, monkeypatch):
    monkeypatch.delenv("API_KEY")
    assert client.get("/api/cursos").status_code == 503
    assert client.get("/api/health").status_code == 200


def test_swagger_declara_seguridad(client):
    schema = client.get("/openapi.json").json()
    assert schema["components"]["securitySchemes"]["APIKeyHeader"]["name"] == "X-API-Key"
    assert schema["paths"]["/api/cursos"]["get"]["security"] == [{"APIKeyHeader": []}]
