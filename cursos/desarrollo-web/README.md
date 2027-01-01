# Desarrollo Web (CUN) — Vue 3 + FastAPI + uv + Docker

Repositorio de la asignatura **Desarrollo Web (CUN)**:

- [Tutorial y bitácora](./index.html).
- Proyecto ACA en `app/`, construido con Vue 3, Vite, Vue Router, FastAPI, SQLAlchemy y uv. Informes en [aca/](./aca/).
- [Arquitectura y recorrido del código](./arquitectura.html).

## Estructura del proyecto

```text
app/
├── Dockerfile                  # Multi-stage: Vue -> FastAPI
├── docker-compose.yml          # App + PostgreSQL 16 local
├── render.yaml                 # Blueprint de Render (web + PostgreSQL)
├── scripts/                    # setup.sh y dev.sh
├── backend/
│   ├── main.py                 # API REST, CRUD, Swagger y servidor SPA
│   ├── database.py             # Conexión SQLAlchemy (PostgreSQL / SQLite)
│   ├── models.py               # Modelos SQLAlchemy y esquemas Pydantic
│   └── tests/                  # PyTest: health, CRUD y SPA
└── frontend/
    └── src/                    # main.js, router.js, api.js, App.vue y views/
        └── views/
            ├── HomeView.vue        # Inicio y pruebas de la API
            ├── CursosView.vue      # Listado, búsqueda y eliminación de cursos sin tutorías
            ├── CursoFormView.vue   # Crear y editar curso
            └── TutoriasView.vue    # CRUD de tutorías por curso
```

## Ejecutar con Docker Compose

Desde la raíz del repositorio `Athesto/CUN`:

```bash
cd cursos/desarrollo-web/app
docker compose up --build
```

Abre http://localhost:8000. Para detener la aplicación, ejecuta `docker compose down`.
Compose inicia también PostgreSQL 16 con un volumen persistente y credenciales de ejemplo (usuario `cun`, contraseña `cun_dev` y base de datos `cun_cursos`). La aplicación recibe `DATABASE_URL` automáticamente. Configura la variable `API_KEY` antes de abrir la aplicación (ver Seguridad).

## Despliegue en Render desde GitHub

1. En [Render](https://dashboard.render.com/), selecciona **New → Blueprint** y conecta el repositorio `Athesto/CUN`.
2. En Blueprint Path, introduce `cursos/desarrollo-web/app/render.yaml`.
3. Aplica el Blueprint para crear el servicio web y PostgreSQL con el plan gratuito.

Render construye el Dockerfile directamente desde el repositorio y despliega automáticamente los cambios en la rama vinculada. Docker Compose utiliza ese mismo Dockerfile para ejecutar la aplicación localmente.

Si configuras los recursos manualmente, crea primero PostgreSQL y usa estos valores para el Web Service:

| Configuración | Valor |
| --- | --- |
| Runtime | Docker |
| Root Directory | `cursos/desarrollo-web/app` |
| Dockerfile Path | `./Dockerfile` |
| Health Check Path | `/api/health` |
| Environment | `DATABASE_URL` = URL interna de PostgreSQL |
| Environment | `API_KEY` = clave de acceso generada |
| Environment | `APP_ENV` = `development` para la demostración académica |

Render genera las credenciales de PostgreSQL e inyecta `DATABASE_URL`. El Dockerfile utiliza el puerto `PORT` asignado por Render. La base de datos gratuita de Render caduca a los 30 días ([documentación de Render](https://render.com/docs/free)).

## Seguridad

Genera una clave de acceso con OpenSSL y exporta la variable antes de ejecutar la aplicación:

```bash
export API_KEY="$(openssl rand -hex 8)"
```

También puedes guardar la variable `API_KEY` en `app/.env` (excluido de Git).
`run.sh` y FastAPI en desarrollo leen esa variable si no está exportada. En Render, configura la clave en
Environment del servicio web y compártela con los usuarios autorizados.

La pantalla de acceso solicita esta clave. Vue la conserva en `sessionStorage`
durante la sesión de la pestaña y la envía mediante la cabecera `X-API-Key`.
Cerrar sesión elimina la clave almacenada. En Swagger, usa **Authorize** para
introducirla. Las operaciones de cursos y tutorías requieren una clave válida;
responden `401` si falta o es incorrecta y `503` si el servidor no tiene clave
configurada. `/api/health` es público para la comprobación de Render.

## Sustentación

Entra con la API key y abre **Presentación** en la navegación. En `/presentacion`
están las ocho diapositivas del [guion](aca/guion-presentacion.md), con navegación
mediante flechas, cronómetro, pantalla completa, diagramas y una demostración
integrada de la aplicación. La diapositiva de pruebas comprueba los endpoints
en vivo; la suite automatizada se ejecuta en terminal con `./run.sh test`.

## Endpoints

| Método | Ruta | Descripción |
| --- | --- | --- |
| `GET` | `/` | SPA de Vue (build en producción o Vite en desarrollo). |
| `GET` | `/api/auth` | Verifica la API key. |
| `GET` | `/api/health` | Comprobación de estado. |
| `GET` | `/docs` | Swagger/OpenAPI. |
| `GET` | `/api/cursos` | Lista cursos. Filtros opcionales: `q`, `docente`, `creditos`. |
| `POST` | `/api/cursos` | Crea un curso (`201`). |
| `GET` | `/api/cursos/{id}` | Consulta un curso (`404` si no existe). |
| `PUT` | `/api/cursos/{id}` | Actualiza un curso (parcial o total). |
| `DELETE` | `/api/cursos/{id}` | Elimina un curso sin tutorías (`204`); responde `409` y conserva los datos si tiene tutorías. |
| `GET` | `/api/cursos/{id}/tutorias` | Lista las tutorías de un curso. |
| `GET` | `/api/tutorias` | Lista tutorías. Filtros opcionales: `curso_id`, `q`. |
| `POST` | `/api/tutorias` | Crea una tutoría asociada a un curso existente (`201`). |
| `GET` | `/api/tutorias/{id}` | Consulta una tutoría (`404` si no existe). |
| `PUT` | `/api/tutorias/{id}` | Actualiza una tutoría. |
| `DELETE` | `/api/tutorias/{id}` | Elimina una tutoría (`204`). |

### Entidades y validaciones

- **Curso**: `codigo` (2–20 caracteres, normalizado a mayúsculas antes de guardar y único sin distinguir mayúsculas), `nombre` (2–120), `creditos` (entero 1–10), `cupo` (entero 1–500), `docente` (2–100). Los textos se recortan y no pueden quedar vacíos.
- **Tutoría**: `curso_id` (debe existir), `fecha` (fecha válida `YYYY-MM-DD`), `tutor` (2–100), `cupo` (entero 1–200). Relación 1:N con `Curso` sin borrado en cascada (`ON DELETE RESTRICT`); un curso con tutorías no se puede eliminar.
- Los errores de validación responden `422`, los recursos inexistentes `404` y los conflictos `409` (código de curso duplicado o intento de eliminar un curso con tutorías). Si una escritura concurrente infringe una restricción de integridad, la API revierte la transacción (`IntegrityError`) y responde `409` sin perder datos.

## Ejecutar localmente sin Docker

```bash
./run.sh setup
./run.sh dev
```

El modo `dev` sirve Vue en http://localhost:5173 y FastAPI en http://localhost:8000. Si no se define `DATABASE_URL`, el backend usa SQLite local (`app/backend/cursos.db`); en Compose y Render usa PostgreSQL mediante `DATABASE_URL`.

## Calidad y pruebas

Al iniciar, la aplicación aplica las migraciones de `app/backend/migrations/`. La
migración inicial reconoce las tablas existentes y conserva sus datos. Las siguientes
migraciones deben añadirse en `migrations/versions/`.

En desarrollo (incluida la demostración académica en Render), el arranque también carga los datos de `app/backend/seeds/`. Para
ejecutarlos manualmente usa `./run.sh seed`. La carga crea las tablas necesarias y no
duplica los ejemplos al repetirse, aunque vuelve a insertar ejemplos eliminados.
Usa `DATABASE_URL` si está definida y, en caso contrario, SQLite local. El seed
rechaza `APP_ENV=production` y `APP_ENV=prod`.

Para cargar los ejemplos en el PostgreSQL de Compose, inicia los servicios y ejecuta
`docker compose -f app/docker-compose.yml exec web .venv/bin/python seed.py`.

```bash
./run.sh build   # Compila Vue con Vite
./run.sh test    # Ejecuta PyTest
./run.sh check   # Compila Vue y ejecuta toda la suite PyTest
```

La suite cubre los endpoints previos (`health`, Swagger y SPA), el CRUD completo de cursos y tutorías, filtros, validaciones Pydantic, normalización de códigos a mayúsculas, duplicados, relaciones 1:N sin cascada, rechazo `409` al eliminar cursos con tutorías y manejo de `IntegrityError` ante concurrencia. Las pruebas usan una base SQLite temporal aislada, por lo que no requieren PostgreSQL.

Otros comandos: `./run.sh start`, `./run.sh docker-start`, `./run.sh docker-stop`, `./run.sh clean`. El comando `clean` limpia artefactos generados y conserva la base SQLite local (`cursos.db`), los volúmenes y los archivos `.env`. Consulta `./run.sh --help`.

## Recorrido para explicar en clase

| Orden | Archivo | Concepto |
| --- | --- | --- |
| 1 | [main.py](app/backend/main.py) | API REST, CRUD, respuestas JSON y Swagger |
| 2 | [models.py](app/backend/models.py) | Modelos SQLAlchemy y esquemas Pydantic |
| 3 | [database.py](app/backend/database.py) | Motor, sesión y conexión a PostgreSQL/SQLite |
| 4 | [api.js](app/frontend/src/api.js) | Peticiones HTTP con fetch y manejo de errores |
| 5 | [router.js](app/frontend/src/router.js) | Rutas de las cuatro vistas de Vue |
| 6 | [CursosView.vue](app/frontend/src/views/CursosView.vue) y [TutoriasView.vue](app/frontend/src/views/TutoriasView.vue) | Listado, filtros y CRUD desde la interfaz |
| 7 | [test_crud.py](app/backend/tests/test_crud.py) | Pruebas de CRUD, validaciones y relaciones |
| 8 | [Dockerfile](app/Dockerfile), [Compose](app/docker-compose.yml) y [render.yaml](app/render.yaml) | Compilación, PostgreSQL y despliegue |
