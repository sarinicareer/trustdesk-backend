
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings


if settings.database_url:
    database_url = settings.database_url

else:
    required_settings = {
        "DB_USER": settings.db_user,
        "DB_PASSWORD": settings.db_password,
        "DB_HOST": settings.db_host,
        "DB_NAME": settings.db_name,
    }

    missing_settings = [
        name for name, value in required_settings.items() if not value
    ]

    if missing_settings:
        raise RuntimeError(
            "Missing database settings: " + ", ".join(missing_settings)
        )

    connection_options = {}

    if settings.db_host not in ("localhost", "127.0.0.1", "::1"):
        connection_options["sslmode"] = "require"
    else:
        connection_options["sslmode"] = "disable"

    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=settings.db_user,
        password=settings.db_password,
        host=settings.db_host,
        port=settings.db_port,
        database=settings.db_name,
        query=connection_options,
    )

engine = create_engine(
    database_url,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
