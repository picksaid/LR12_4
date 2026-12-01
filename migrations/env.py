from alembic import context
from sqlalchemy import create_engine

import app.models  # noqa: F401 — модели должны быть импортированы до чтения metadata
from app.conf import DB_URL
from app.storage import Base

if context.is_offline_mode():
    context.configure(url=DB_URL, target_metadata=Base.metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    connectable = context.config.attributes.get("connection") or create_engine(DB_URL)
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()
