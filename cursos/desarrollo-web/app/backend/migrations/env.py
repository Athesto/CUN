from alembic import context

from database import Base
from models import Curso, Tutoria  # Registra los modelos en Base.metadata.

conexion = context.config.attributes["connection"]
context.configure(connection=conexion, target_metadata=Base.metadata)
with context.begin_transaction():
    context.run_migrations()
