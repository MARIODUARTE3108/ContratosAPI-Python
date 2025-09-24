from logging.config import fileConfig
from sqlalchemy import create_engine, pool
from alembic import context
import os
from app.infrastructure.db import Base
from app.infrastructure import models  # noqa
config = context.config
target_metadata = Base.metadata
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db").replace("+aiosqlite","")
def run_migrations_offline():
    context.configure(url=DATABASE_URL, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction(): context.run_migrations()
def run_migrations_online():
    connectable = create_engine(DATABASE_URL, poolclass=pool.NullPool)
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction(): context.run_migrations()
if context.is_offline_mode(): run_migrations_offline()
else: run_migrations_online()
