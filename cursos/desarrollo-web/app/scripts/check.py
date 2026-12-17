"""Integrated smoke test verifying FastAPI serving both API routes and built Vue 3 SPA."""

from fastapi.testclient import TestClient

from app.main import app


def main() -> None:
    client = TestClient(app)

    r_root = client.get("/")
    assert r_root.status_code == 200 and "ACA Desarrollo Web" in r_root.text, r_root.text

    r_spa = client.get("/cursos")
    assert r_spa.status_code == 200 and "ACA Desarrollo Web" in r_spa.text

    r_docs = client.get("/docs")
    assert r_docs.status_code == 200 and "Swagger UI" in r_docs.text

    r_health = client.get("/api/health")
    assert r_health.status_code == 200 and r_health.json()["status"] == "ok"

    r_hello = client.get("/api/hello", params={"name": "CUN"})
    assert r_hello.status_code == 200 and "Hola, CUN!" in r_hello.json()["message"]

    r_missing = client.get("/api/no-existe")
    assert r_missing.status_code == 404

    r_script = client.get("/local.sh")
    assert r_script.status_code == 200 and "#!/usr/bin/env bash" in r_script.text

    print("Integrated smoke test PASSED (7/7 assertions).")


if __name__ == "__main__":
    main()
