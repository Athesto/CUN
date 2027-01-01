def crear_curso(client, curso_payload, **cambios):
    payload = {**curso_payload, **cambios}
    response = client.post("/api/cursos", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def crear_tutoria(client, curso_id, **cambios):
    payload = {
        "curso_id": curso_id,
        "fecha": "2027-01-15",
        "tutor": "Grace Hopper",
        "cupo": 8,
        **cambios,
    }
    response = client.post("/api/tutorias", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


# ---------------------------------------------------------------------------
# Cursos
# ---------------------------------------------------------------------------


def test_crud_curso_completo(client, curso_payload):
    creado = crear_curso(client, curso_payload)
    curso_id = creado["id"]
    assert creado["codigo"] == "DW-101"
    assert creado["nombre"] == "Desarrollo Web"
    assert creado["creditos"] == 4
    assert creado["cupo"] == 30
    assert creado["docente"] == "Ada Lovelace"

    listado = client.get("/api/cursos")
    assert listado.status_code == 200
    assert [c["id"] for c in listado.json()] == [curso_id]

    detalle = client.get(f"/api/cursos/{curso_id}")
    assert detalle.status_code == 200
    assert detalle.json()["codigo"] == "DW-101"

    actualizacion = client.put(
        f"/api/cursos/{curso_id}",
        json={"nombre": "Desarrollo Web Avanzado", "cupo": 40},
    )
    assert actualizacion.status_code == 200
    body = actualizacion.json()
    assert body["nombre"] == "Desarrollo Web Avanzado"
    assert body["cupo"] == 40
    assert body["codigo"] == "DW-101"

    eliminado = client.delete(f"/api/cursos/{curso_id}")
    assert eliminado.status_code == 204
    assert client.get(f"/api/cursos/{curso_id}").status_code == 404
    assert client.get("/api/cursos").json() == []


def test_busqueda_y_filtros_de_cursos(client, curso_payload):
    crear_curso(client, curso_payload, codigo="DW-101", nombre="Desarrollo Web", docente="Ada Lovelace", creditos=4)
    crear_curso(client, curso_payload, codigo="BD-201", nombre="Bases de Datos", docente="Edgar Codd", creditos=3)
    crear_curso(client, curso_payload, codigo="IA-301", nombre="Inteligencia Artificial", docente="Ada Lovelace", creditos=4)

    por_texto = client.get("/api/cursos", params={"q": "bases"}).json()
    assert [c["codigo"] for c in por_texto] == ["BD-201"]

    por_docente = client.get("/api/cursos", params={"docente": "lovelace"}).json()
    assert {c["codigo"] for c in por_docente} == {"DW-101", "IA-301"}

    por_creditos = client.get("/api/cursos", params={"creditos": 3}).json()
    assert [c["codigo"] for c in por_creditos] == ["BD-201"]

    combinado = client.get("/api/cursos", params={"q": "ada", "creditos": 4}).json()
    assert {c["codigo"] for c in combinado} == {"DW-101", "IA-301"}


def test_curso_codigo_se_normaliza_a_mayusculas(client, curso_payload):
    creado = crear_curso(client, curso_payload, codigo=" dw-101 ")
    assert creado["codigo"] == "DW-101"

    actualizado = client.put(f"/api/cursos/{creado['id']}", json={"codigo": " bd-201 "})
    assert actualizado.status_code == 200
    assert actualizado.json()["codigo"] == "BD-201"


def test_curso_codigo_duplicado_retorna_409(client, curso_payload):
    crear_curso(client, curso_payload)
    duplicado = client.post("/api/cursos", json={**curso_payload, "codigo": " dw-101 "})
    assert duplicado.status_code == 409
    assert "código" in duplicado.json()["detail"]


def test_curso_codigo_duplicado_desde_minusculas_retorna_409(client, curso_payload):
    crear_curso(client, curso_payload, codigo="dw-101")
    duplicado = client.post("/api/cursos", json={**curso_payload, "codigo": "DW-101"})
    assert duplicado.status_code == 409


def test_actualizar_curso_codigo_duplicado_retorna_409(client, curso_payload):
    primero = crear_curso(client, curso_payload)
    segundo = crear_curso(client, curso_payload, codigo="BD-201")
    response = client.put(f"/api/cursos/{segundo['id']}", json={"codigo": primero["codigo"].lower()})
    assert response.status_code == 409
    assert client.get(f"/api/cursos/{segundo['id']}").json()["codigo"] == "BD-201"


def test_crear_curso_concurrencia_duplicado_retorna_409(client, curso_payload, monkeypatch):
    import main

    crear_curso(client, curso_payload)
    monkeypatch.setattr(main, "_validar_codigo_disponible", lambda *args, **kwargs: None)
    response = client.post("/api/cursos", json={**curso_payload, "codigo": "dw-101"})
    assert response.status_code == 409
    assert "código" in response.json()["detail"]
    assert [c["codigo"] for c in client.get("/api/cursos").json()] == ["DW-101"]


def test_actualizar_curso_concurrencia_duplicado_retorna_409(client, curso_payload, monkeypatch):
    import main

    primero = crear_curso(client, curso_payload)
    segundo = crear_curso(client, curso_payload, codigo="BD-201")
    monkeypatch.setattr(main, "_validar_codigo_disponible", lambda *args, **kwargs: None)
    response = client.put(f"/api/cursos/{segundo['id']}", json={"codigo": primero["codigo"].lower()})
    assert response.status_code == 409
    assert client.get(f"/api/cursos/{segundo['id']}").json()["codigo"] == "BD-201"


def test_modelo_sin_borrado_en_cascada():
    from models import Curso, Tutoria

    relacion = Curso.__mapper__.relationships["tutorias"]
    assert "delete" not in relacion.cascade
    assert "delete-orphan" not in relacion.cascade
    fk = next(iter(Tutoria.__table__.c.curso_id.foreign_keys))
    assert fk.ondelete == "RESTRICT"


def test_curso_no_encontrado_retorna_404(client):
    assert client.get("/api/cursos/999").status_code == 404
    assert client.put("/api/cursos/999", json={"nombre": "Otro"}).status_code == 404
    assert client.delete("/api/cursos/999").status_code == 404


def test_validaciones_de_curso(client, curso_payload):
    casos = [
        {"codigo": ""},
        {"codigo": "X"},
        {"nombre": " "},
        {"creditos": 0},
        {"creditos": 11},
        {"cupo": 0},
        {"cupo": 501},
        {"docente": ""},
    ]
    for cambio in casos:
        response = client.post("/api/cursos", json={**curso_payload, **cambio})
        assert response.status_code == 422, cambio

    response = client.post("/api/cursos", json={"codigo": "DW-1"})
    assert response.status_code == 422


def test_actualizacion_parcial_rechaza_nulos(client, curso_payload):
    curso = crear_curso(client, curso_payload)
    for cambio in ({"nombre": None}, {"creditos": None}, {"cupo": None}, {"docente": None}):
        response = client.put(f"/api/cursos/{curso['id']}", json=cambio)
        assert response.status_code == 422, cambio


# ---------------------------------------------------------------------------
# Tutorías
# ---------------------------------------------------------------------------


def test_crud_tutoria_completo(client, curso_payload):
    curso = crear_curso(client, curso_payload)
    tutoria = crear_tutoria(client, curso["id"])
    tutoria_id = tutoria["id"]
    assert tutoria["curso_id"] == curso["id"]
    assert tutoria["fecha"] == "2027-01-15"
    assert tutoria["tutor"] == "Grace Hopper"
    assert tutoria["cupo"] == 8

    listado = client.get("/api/tutorias")
    assert listado.status_code == 200
    assert [t["id"] for t in listado.json()] == [tutoria_id]

    detalle = client.get(f"/api/tutorias/{tutoria_id}")
    assert detalle.status_code == 200
    assert detalle.json()["tutor"] == "Grace Hopper"

    actualizacion = client.put(
        f"/api/tutorias/{tutoria_id}",
        json={"fecha": "2027-02-01", "cupo": 12},
    )
    assert actualizacion.status_code == 200
    body = actualizacion.json()
    assert body["fecha"] == "2027-02-01"
    assert body["cupo"] == 12
    assert body["tutor"] == "Grace Hopper"

    eliminada = client.delete(f"/api/tutorias/{tutoria_id}")
    assert eliminada.status_code == 204
    assert client.get(f"/api/tutorias/{tutoria_id}").status_code == 404
    assert client.get("/api/tutorias").json() == []


def test_tutorias_por_curso_y_filtros(client, curso_payload):
    curso_a = crear_curso(client, curso_payload)
    curso_b = crear_curso(client, curso_payload, codigo="BD-201", nombre="Bases de Datos")
    t1 = crear_tutoria(client, curso_a["id"], tutor="Grace Hopper")
    t2 = crear_tutoria(client, curso_a["id"], tutor="Alan Turing", fecha="2027-01-20")
    t3 = crear_tutoria(client, curso_b["id"], tutor="Margaret Hamilton")

    del_curso = client.get(f"/api/cursos/{curso_a['id']}/tutorias")
    assert del_curso.status_code == 200
    assert [t["id"] for t in del_curso.json()] == [t1["id"], t2["id"]]

    filtradas = client.get("/api/tutorias", params={"curso_id": curso_b["id"]}).json()
    assert [t["id"] for t in filtradas] == [t3["id"]]

    por_tutor = client.get("/api/tutorias", params={"q": "turing"}).json()
    assert [t["id"] for t in por_tutor] == [t2["id"]]

    assert client.get("/api/cursos/999/tutorias").status_code == 404


def test_tutoria_requiere_curso_existente(client):
    response = client.post(
        "/api/tutorias",
        json={"curso_id": 999, "fecha": "2027-01-15", "tutor": "Grace Hopper", "cupo": 8},
    )
    assert response.status_code == 404


def test_actualizar_tutoria_valida_curso_y_existencia(client, curso_payload):
    curso = crear_curso(client, curso_payload)
    tutoria = crear_tutoria(client, curso["id"])

    assert client.put(f"/api/tutorias/{tutoria['id']}", json={"curso_id": 999}).status_code == 404
    for cambio in ({"fecha": None}, {"curso_id": None}, {"cupo": None}, {"tutor": None}):
        assert client.put(f"/api/tutorias/{tutoria['id']}", json=cambio).status_code == 422
    assert client.put("/api/tutorias/999", json={"cupo": 5}).status_code == 404
    assert client.get("/api/tutorias/999").status_code == 404
    assert client.delete("/api/tutorias/999").status_code == 404


def test_validaciones_de_tutoria(client, curso_payload):
    curso = crear_curso(client, curso_payload)
    base = {"curso_id": curso["id"], "fecha": "2027-01-15", "tutor": "Grace Hopper", "cupo": 8}
    casos = [
        {"fecha": "no-es-fecha"},
        {"fecha": None},
        {"tutor": " "},
        {"cupo": 0},
        {"cupo": 201},
        {"curso_id": 0},
    ]
    for cambio in casos:
        response = client.post("/api/tutorias", json={**base, **cambio})
        assert response.status_code == 422, cambio


def test_eliminar_curso_con_tutorias_retorna_409_y_conserva_datos(client, curso_payload):
    curso = crear_curso(client, curso_payload)
    tutoria = crear_tutoria(client, curso["id"])

    response = client.delete(f"/api/cursos/{curso['id']}")
    assert response.status_code == 409
    assert "tutorías" in response.json()["detail"]

    assert client.get(f"/api/cursos/{curso['id']}").status_code == 200
    assert client.get(f"/api/tutorias/{tutoria['id']}").status_code == 200
    assert [c["id"] for c in client.get("/api/cursos").json()] == [curso["id"]]
    assert [t["id"] for t in client.get("/api/tutorias").json()] == [tutoria["id"]]

    assert client.delete(f"/api/tutorias/{tutoria['id']}").status_code == 204
    assert client.delete(f"/api/cursos/{curso['id']}").status_code == 204


def test_eliminar_curso_concurrencia_con_tutoria_retorna_409(client, curso_payload, monkeypatch):
    import main

    curso = crear_curso(client, curso_payload)
    tutoria = crear_tutoria(client, curso["id"])
    monkeypatch.setattr(main, "_curso_tiene_tutorias", lambda *args, **kwargs: False)

    response = client.delete(f"/api/cursos/{curso['id']}")
    assert response.status_code == 409
    assert client.get(f"/api/cursos/{curso['id']}").status_code == 200
    assert client.get(f"/api/tutorias/{tutoria['id']}").status_code == 200



def test_curso_antiguo_sin_docente_se_puede_consultar_y_corregir(client, curso_payload):
    from database import SessionLocal
    from models import Curso

    with SessionLocal.begin() as sesion:
        curso = Curso(**{**curso_payload, "docente": ""})
        sesion.add(curso)
        sesion.flush()
        curso_id = curso.id

    listado = client.get("/api/cursos")
    assert listado.status_code == 200
    assert listado.json()[0]["docente"] == ""

    detalle = client.get(f"/api/cursos/{curso_id}")
    assert detalle.status_code == 200
    assert detalle.json()["docente"] == ""

    assert client.put(f"/api/cursos/{curso_id}", json={"docente": ""}).status_code == 422
    actualizado = client.put(f"/api/cursos/{curso_id}", json={"docente": "Ada Lovelace"})
    assert actualizado.status_code == 200
    assert actualizado.json()["docente"] == "Ada Lovelace"
