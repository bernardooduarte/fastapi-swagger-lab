import os

from dotenv import load_dotenv
from sqlalchemy import URL, text
from sqlmodel import SQLModel, Session, create_engine

load_dotenv()

DATABASE_NAME = os.getenv("DATABASE_NAME", "accounts")


def _database_url(database: str) -> URL:
    password = os.getenv("DATABASE_PASSWORD")
    if not password:
        raise RuntimeError("Defina DATABASE_PASSWORD (veja .env.example)")

    return URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DATABASE_USER", "postgres"),
        password=password,
        host=os.getenv("DATABASE_HOST", "localhost"),
        port=int(os.getenv("DATABASE_PORT", "5432")),
        database=database,
    )


ADMIN_DATABASE_URL = _database_url("postgres")
DATABASE_URL = _database_url(DATABASE_NAME)


def _ensure_database_exists() -> None:
    admin_engine = create_engine(ADMIN_DATABASE_URL, isolation_level="AUTOCOMMIT")

    try:
        with admin_engine.connect() as connection:
            result = connection.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :database_name"),
                {"database_name": DATABASE_NAME},
            ).scalar()

            if not result:
                connection.execute(text(f'CREATE DATABASE "{DATABASE_NAME}"'))
    finally:
        admin_engine.dispose()


_ensure_database_exists()

engine = create_engine(DATABASE_URL, echo=True, pool_pre_ping=True)

def get_session():
    with Session(engine) as session:
        yield session

def init_db():
    from app.models import AccountDB, UserDB

    SQLModel.metadata.create_all(engine)
