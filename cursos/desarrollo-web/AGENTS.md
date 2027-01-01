# Desarrollo Web · CUN

## Descripción del proyecto

Este directorio pertenece al monorepositorio `Athesto/CUN`. El proyecto de la ACA
está en `app/` y sirve para explicar desarrollo web full stack en clase. Consulta
`aca/Formato_ACA_Desarrollo_Web.pdf` para los requisitos de la actividad.

## Forma de trabajo

- Prefiere soluciones sencillas, legibles y fáciles de explicar en clase. Mantén
  pocas variables de configuración y evita capas o herramientas innecesarias.
- Conserva el CRUD de cursos y tutorías, sus validaciones y las cuatro vistas
  funcionales requeridas por la ACA.
- Respeta los cambios existentes del usuario. Este directorio comparte el repositorio
  con otras asignaturas, así que limita las modificaciones al alcance solicitado.
- Responde en español y distingue entre lo implementado, lo propuesto y lo verificado.

## Aplicación

- Frontend: Vue 3, Vue Router y Vite. Los archivos principales están en
  `app/frontend/src/`. `main.js` inicia Vue, `App.vue` contiene el diseño general,
  `router.js` configura las rutas y `api.js` centraliza las peticiones HTTP.
- Vistas en `app/frontend/src/views/`: `HomeView.vue`, `CursosView.vue`,
  `CursoFormView.vue` y `TutoriasView.vue`.
- Backend: FastAPI en `app/backend/main.py`, conexión y sesiones SQLAlchemy en
  `database.py`, y modelos SQLAlchemy y validaciones Pydantic en `models.py`.
- Las entidades son curso y tutoría, con relación uno a muchos. Un curso con tutorías
  no se puede eliminar y la API responde con 409. Los códigos se normalizan a
  mayúsculas. La API protege el CRUD con `X-API-Key` y la variable de entorno
  `API_KEY`. `/api/health` es público para comprobar el estado del servicio.
- La aplicación usa SQLite local cuando no hay `DATABASE_URL`. Docker Compose y
  Render usan PostgreSQL. Al iniciar, Alembic aplica las migraciones versionadas en
  `app/backend/migrations/` y registra la versión del esquema.

## Ejecución y comprobación

- `./run.sh setup` instala las dependencias con `uv` y npm.
- `./run.sh seed` carga ejemplos opcionales fuera de producción.
- `./run.sh dev` inicia Vite y FastAPI para desarrollo.
- `./run.sh check` compila Vue y ejecuta PyTest. Los tests usan SQLite temporal.
- `./run.sh docker-start` construye y ejecuta la aplicación con PostgreSQL local.
  `./run.sh docker-stop` detiene Compose. Conserva los volúmenes y datos existentes.
- `app/Dockerfile` compila Vue y sirve los estáticos desde FastAPI. `app/render.yaml`
  describe el servicio web y PostgreSQL gestionado en Render. El despliegue previsto
  parte del repositorio Git, sin publicar una imagen propia en Docker Hub.

## Contexto y trabajo pendiente

- Los ejemplos de `app/backend/seeds/` se cargan al iniciar en desarrollo y también
  con `./run.sh seed`. La carga repetida no duplica ejemplos, pero repone los borrados.
  Render usa `APP_ENV=development` para disponer de ejemplos en la entrega.
  El seed está bloqueado cuando se configura explícitamente producción.
- Se propuso quitar el cupo de las tutorías porque estas se consideran abiertas. El
  campo aún existe en el modelo, la API y la interfaz. Mantén el cupo del curso.
- Ejemplo acordado de curso: nombre «Cálculo Multivariado» y código `55555`. Bloque y
  período se ignoran en esta versión. Los demás datos de ejemplo no son oficiales.
- La ACA también solicita diagramas de arquitectura y entidades, evidencias de pruebas,
  informe, video y script de base de datos. Comprueba cada entregable antes de afirmar
  que está listo. La configuración de Render por sí sola no demuestra un despliegue.
