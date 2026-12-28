import os

from sqlalchemy import create_engine

engine = create_engine(os.environ.get("DATABASE_URL", "postgresql+psycopg://kedai:kedai@localhost:5433/kedai"))


def get_conn():
    with engine.connect() as conn:
        yield conn
