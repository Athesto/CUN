from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "aca-desarrollo-web"


def test_hello_default():
    response = client.get("/api/hello")
    assert response.status_code == 200
    body = response.json()
    assert "Hola, Mundo!" in body["message"]
    assert "timestamp" in body


def test_hello_with_custom_name():
    response = client.get("/api/hello", params={"name": "CUN"})
    assert response.status_code == 200
    assert "Hola, CUN!" in response.json()["message"]


def test_unknown_api_endpoint_returns_404():
    response = client.get("/api/no-existe")
    assert response.status_code == 404


def test_local_script_endpoint():
    response = client.get("/local.sh")
    assert response.status_code == 200
    assert response.text.startswith("#!/usr/bin/env bash")
    assert "athesto/cun-desarrollo-web:latest" in response.text
