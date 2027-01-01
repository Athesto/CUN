# Sistema de Gestión de Cursos y Tutorías · CUN

Actividad de Conocimiento Aplicado (ACA) de **Desarrollo Web**.

El proyecto busca facilitar la coordinación académica centralizando información de
cursos, docentes, cupos y tutorías. Está dirigido a personas que administran cursos
o programan sesiones de acompañamiento para estudiantes.

**[Abrir la aplicación web](https://cun-desarrollo-web.onrender.com)** ·
[Presentación de sustentación](https://cun-desarrollo-web.onrender.com/presentacion)

## ¿Qué problema resuelve?

Cuando los datos de un curso y sus tutorías se conservan en registros separados,
puede ser difícil encontrar la información actualizada, identificar la capacidad
del curso y mantener las tutorías relacionadas con el curso correcto.

La aplicación permite organizar esos datos desde el navegador, validar los registros
y consultar las sesiones asociadas a cada curso. Es un prototipo académico con
datos de ejemplo que permite demostrar el flujo de gestión de principio a fin.

## Cómo usar la aplicación

1. Abre la aplicación web e introduce la clave de acceso facilitada por el equipo.
2. En **Inicio**, consulta el resumen de cursos, cupos y próximas tutorías.
3. En **Cursos**, busca un registro o utiliza **Nuevo curso** para crear uno.
4. En **Tutorías**, selecciona el curso, la fecha, el tutor y el cupo de la sesión.
5. Puedes modificar y eliminar los registros. Si un curso tiene tutorías vinculadas,
   elimina primero las tutorías correspondientes.

| Módulo | Función |
| --- | --- |
| Inicio | Resumen de la información académica y accesos rápidos. |
| Cursos | Consulta, filtros, creación, edición y eliminación de cursos. |
| Tutorías | Programación, búsqueda, edición y eliminación de tutorías por curso. |
| Acerca de | Propósito, equipo, guía de uso y documentación. |
| Presentación | Diapositivas, demostración en vivo y pruebas para la sustentación. |

La API solicita la misma clave de acceso en las operaciones de gestión. El entorno
académico carga ejemplos automáticamente al iniciar y repone los ejemplos eliminados.

## Caso de demostración

- Registra un curso con un código único, nombre, créditos, cupo y docente.
- Consulta el curso en el catálogo y programa una tutoría asociada.
- Modifica la información del curso y de la tutoría.
- Intenta eliminar el curso mientras conserva una tutoría. El sistema mostrará un
  mensaje de conflicto para proteger la relación entre ambos registros.
- Elimina la tutoría y después el curso de demostración.

## Cómo funciona

```mermaid
flowchart LR
    A["Usuario · Navegador"] --> B["Interfaz Vue 3"]
    B <-->|"HTTP / JSON"| C["API REST · FastAPI"]
    C <-->|"SQLAlchemy"| D[("PostgreSQL")]
```

Vue organiza la interfaz. FastAPI verifica la clave de acceso y valida los datos
antes de consultar o actualizar la base de datos. PostgreSQL conserva la información
y Alembic administra el esquema. PyTest comprueba las operaciones y las reglas de negocio.

## Documentación

| Recurso | Contenido |
| --- | --- |
| [Documentación técnica](app/README.md) | Instalación, ejecución, seguridad, despliegue, endpoints y pruebas. |
| [Arquitectura y recorrido del código](arquitectura.html) | Componentes y recorrido de una solicitud a través del sistema. |
| [Guion de sustentación](aca/guion-presentacion.md) | Ocho diapositivas y tiempos para el video. |
| [Formato oficial ACA](aca/Formato_ACA_Desarrollo_Web.pdf) | Requisitos y criterios de evaluación. |
| [Tutorial de la asignatura](index.html) | Bitácora y materiales de aprendizaje. |

## Equipo

- Gustavo Mejía
- Erika Cárdenas
- Andrea Ulloa
- Laura Bustamante

**Docente:** Pedro Daniel Ospina Arias

**Institución:** Corporación Unificada Nacional de Educación Superior (CUN).
