
from logging.config import fileConfig

from alembic import context

from app.database.base import Base
from app.database.session import engine

# Import all models so SQLAlchemy registers their tables.
from app.features.actions import model as actions_model
from app.features.ai_assistant.agent_run import model as agent_run_model
from app.features.ai_assistant.draft import model as draft_model
from app.features.ai_assistant.feedback import model as feedback_model
from app.features.ai_assistant.triage import model as triage_model
from app.features.approvals import model as approvals_model
from app.features.audit import model as audit_model
from app.features.customers import model as customers_model
from app.features.evaluations import model as evaluations_model
from app.features.knowledge import model as knowledge_model
from app.features.orders import model as orders_model
from app.features.tickets import model as tickets_model


config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=engine.url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
