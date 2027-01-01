import pytest
from fastapi.testclient import TestClient

from database import normalizar_url
from main import app, static

client = TestClient(app)


def test_normalizar_url_postgres_usa_psycopg():
    assert normalizar_url("postgres://u:p@host/db") == "postgresql+psycopg://u:p@host/db"
    assert normalizar_url("postgresql://u:p@host/db") == "postgresql+psycopg://u:p@host/db"
    assert normalizar_url("postgresql+psycopg://u:p@host/db") == "postgresql+psycopg://u:p@host/db"
    assert normalizar_url("sqlite:///test.db") == "sqlite:///test.db"


def test_health_returns_ok():
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "aca-desarrollo-web"


def test_unknown_api_endpoint_returns_404():
    response = client.get("/api/no-existe")
    assert response.status_code == 404


def test_docs():
    response = client.get("/docs")
    assert response.status_code == 200
    assert "Swagger UI" in response.text


def test_openapi_incluye_crud():
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    for ruta in ("/api/cursos", "/api/cursos/{curso_id}", "/api/tutorias", "/api/tutorias/{tutoria_id}"):
        assert ruta in paths
    assert "get" in paths["/api/cursos"] and "post" in paths["/api/cursos"]
    assert {"get", "put", "delete"} <= set(paths["/api/cursos/{curso_id}"])
    assert "get" in paths["/api/tutorias"] and "post" in paths["/api/tutorias"]
    assert {"get", "put", "delete"} <= set(paths["/api/tutorias/{tutoria_id}"])
    assert "get" in paths["/api/cursos/{curso_id}/tutorias"]


@pytest.mark.skipif(not (static / "index.html").is_file(), reason="Vue sin compilar")
def test_vue():
    for path in ("/", "/cursos", "/cursos/nuevo", "/cursos/1/editar", "/tutorias", "/acerca", "/presentacion"):
        response = client.get(path)
        assert response.status_code == 200
        assert "ACA Desarrollo Web" in response.text

    asset = next((static / "assets").glob("*.js"))
    assert client.get(f"/assets/{asset.name}").status_code == 200
    assert client.get("/assets/no-existe.js").status_code == 404
