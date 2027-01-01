# Sustentación ACA · Desarrollo Web

- **Proyecto:** Sistema de Gestión de Cursos y Tutorías
- **Institución:** Corporación Unificada Nacional de Educación Superior (CUN)
- **Docente:** Pedro Daniel Ospina Arias
- **Integrantes:** Gustavo Mejía, Erika Cárdenas, Andrea Ulloa y Laura Bustamante

Duración prevista: **4 minutos y 45 segundos**, con 15 segundos de margen hasta el máximo de cinco minutos.

La distribución de la exposición es una propuesta que el equipo debe confirmar con sus responsabilidades reales. El formato de la ACA establece un máximo de tres integrantes; consultar al docente la autorización para presentar con cuatro.

## Diapositiva 1 — Presentación del equipo

- **Tiempo:** 0:00–0:25 (25 s).
- **Presenta:** Gustavo Mejía, con todos los integrantes en cámara.
- **En pantalla:** título del proyecto, CUN, asignatura, docente e integrantes.
- **Guion:** «Somos Gustavo Mejía, Erika Cárdenas, Andrea Ulloa y Laura Bustamante. Presentamos un sistema web para administrar cursos y tutorías de manera centralizada. Mostraremos la interfaz, la arquitectura, el funcionamiento y la validación del sistema».

## Diapositiva 2 — Problema y objetivo

- **Tiempo:** 0:25–0:50 (25 s).
- **Presenta:** Erika Cárdenas.
- **En pantalla:** gestión centralizada de cursos, programación de tutorías, búsqueda y control de datos.
- **Guion:** «El proyecto permite organizar cursos y las tutorías asociadas. Desde el navegador se pueden registrar, consultar, editar y eliminar registros, con validaciones que ayudan a conservar la integridad de los datos».

## Diapositiva 3 — Arquitectura y tecnologías

- **Tiempo:** 0:50–1:25 (35 s).
- **Presenta:** Andrea Ulloa.
- **En pantalla:** Navegador → Vue 3 y Vue Router → API REST de FastAPI → SQLAlchemy → PostgreSQL. Mostrar también los archivos principales y Alembic.
- **Guion:** «Vue organiza la interfaz en componentes y Vue Router controla la navegación. Las peticiones HTTP se centralizan en api.js. FastAPI valida las entradas y ejecuta las operaciones CRUD con SQLAlchemy. PostgreSQL conserva los datos y Alembic administra el esquema mediante migraciones. En desarrollo también podemos trabajar con SQLite».

## Diapositiva 4 — Modelo de datos y seguridad

- **Tiempo:** 1:25–1:55 (30 s).
- **Presenta:** Andrea Ulloa.
- **En pantalla:** relación Curso 1 a N Tutorías, código único, clave foránea y cabecera X-API-Key.
- **Guion:** «Un curso puede tener varias tutorías. Cada tutoría pertenece a un curso existente. El sistema impide eliminar un curso que tiene tutorías vinculadas y normaliza los códigos a mayúsculas. El acceso se protege con una clave de API validada en el servidor y almacenada como variable de entorno».

## Diapositiva 5 — Demostración de la aplicación

- **Tiempo:** 1:55–3:20 (85 s).
- **Presenta:** Erika Cárdenas y Gustavo Mejía.
- **En pantalla:** navegador con la aplicación abierta.
- **Demostración en vivo:**
  1. Introducir la API key sin mostrar su valor (10 s).
  2. Crear un curso de demostración y encontrarlo en el catálogo (20 s).
  3. Editar sus datos y registrar una tutoría asociada (20 s).
  4. Intentar eliminar el curso con tutorías y mostrar el conflicto 409 (15 s).
  5. Eliminar la tutoría y después el curso (15 s).
  6. Abrir Acerca de para mostrar los integrantes (5 s).
- **Guion:** narrar cada operación mientras se ejecuta, explicar que los cambios recorren la interfaz, la API y la base de datos.

## Diapositiva 6 — Pruebas y control de errores

- **Tiempo:** 3:20–4:05 (45 s).
- **Presenta:** Laura Bustamante.
- **En pantalla:** terminal con la suite PyTest y resultados.
- **Demostración en vivo:** ejecutar `./run.sh test` y mostrar el resultado. Mientras se ejecuta, explicar los casos de CRUD, validación, conflictos, migraciones y acceso sin clave. Si se muestra Swagger, usar Authorize sin exponer la clave.
- **Guion:** «Utilizamos PyTest para comprobar las operaciones exitosas y el tratamiento de errores. Las pruebas verifican también que una clave ausente o incorrecta reciba un 401 y que el servicio de salud permanezca disponible».

## Diapositiva 7 — Despliegue y repositorio

- **Tiempo:** 4:05–4:25 (20 s).
- **Presenta:** Gustavo Mejía.
- **En pantalla:** repositorio GitHub, flujo Docker y Render; enlace de la aplicación si el despliegue se ha verificado.
- **Guion:** «El repositorio conserva el código del frontend, el backend y las pruebas. Docker compila Vue y FastAPI sirve los archivos estáticos. Render está configurado para publicar la aplicación con PostgreSQL».

## Diapositiva 8 — Conclusiones

- **Tiempo:** 4:25–4:45 (20 s).
- **Presentan:** Laura Bustamante y todos en cámara.
- **En pantalla:** integración full stack, persistencia, seguridad y calidad.
- **Guion:** «El proyecto integra la interfaz, la API y la base de datos en un flujo funcional. Aprendimos a validar datos en el servidor, proteger el acceso y comprobar automáticamente las reglas del sistema. Gracias por su atención».

## Preparación antes de grabar

- Confirmar los roles reales y la autorización del equipo de cuatro integrantes.
- Preparar el diagrama de arquitectura y el modelo entidad-relación.
- Verificar el enlace de Render y configurar `API_KEY` en el servicio.
- Ensayar la demostración con datos de ejemplo y la terminal preparados.
- Mantener a cada integrante en cámara durante su intervención.
- Publicar el video en YouTube como público o no listado y comprobar el enlace.
