"""Carga datos de ejemplo en la base de datos configurada."""

import os
from datetime import date

from sqlalchemy import func, select, text

from database import Base, SessionLocal, engine
from models import Curso, Tutoria


def main():
    if os.getenv("APP_ENV", "development").strip().lower() in {"production", "prod"}:
        raise SystemExit("El seed no se puede ejecutar en producción.")

    ejemplos = [
        {
            "codigo": "55555",
            "nombre": "Cálculo Multivariado",
            "creditos": 3,
            "cupo": 40,
            "docente": "Peter Parker",
            "fecha": date(2027, 2, 10),
            "tutor": "Tutor de ejemplo",
        },
        {
            "codigo": "56606",
            "nombre": "Desarrollo Web",
            "creditos": 4,
            "cupo": 30,
            "docente": "Brandon Sanderson",
            "fecha": date(2027, 2, 11),
            "tutor": "Tutora de ejemplo",
        },
        {
            "codigo": "55571",
            "nombre": "Ingenieria Web",
            "creditos": 4,
            "cupo": 30,
            "docente": "Santiago Posteguillo",
            "fecha": date(2027, 2, 11),
            "tutor": "Tutora de ejemplo",
        },
    ]

    with engine.begin() as conexion:
        # Serializa ejecuciones del seed para evitar inserciones simultáneas.
        if conexion.dialect.name == "sqlite":
            conexion.exec_driver_sql("BEGIN IMMEDIATE")
        elif conexion.dialect.name == "postgresql":
            conexion.execute(text("SELECT pg_advisory_xact_lock(55555101)"))

        Base.metadata.create_all(bind=conexion)
        with SessionLocal(bind=conexion) as sesion:
            for ejemplo in ejemplos:
                curso = sesion.scalar(
                    select(Curso).where(func.upper(Curso.codigo) == ejemplo["codigo"])
                )
                if curso is None:
                    curso = Curso(
                        codigo=ejemplo["codigo"],
                        nombre=ejemplo["nombre"],
                        creditos=ejemplo["creditos"],
                        cupo=ejemplo["cupo"],
                        docente=ejemplo["docente"],
                    )
                    sesion.add(curso)
                    sesion.flush()

                tutoria = sesion.scalar(
                    select(Tutoria).where(
                        Tutoria.curso_id == curso.id,
                        Tutoria.fecha == ejemplo["fecha"],
                        Tutoria.tutor == ejemplo["tutor"],
                    )
                )
                if tutoria is None:
                    sesion.add(
                        Tutoria(
                            curso_id=curso.id,
                            fecha=ejemplo["fecha"],
                            tutor=ejemplo["tutor"],
                            cupo=10,
                        )
                    )
            sesion.commit()

    print("Datos de ejemplo cargados.")


if __name__ == "__main__":
    main()
