import os
from pathlib import Path

import pytest
from sqlalchemy import create_engine, text

MIGRATIONS = sorted((Path(__file__).parents[2] / "migrations").glob("*.sql"))


@pytest.fixture(scope="session")
def engine():
    engine = create_engine(os.environ["DATABASE_URL"])
    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE; CREATE SCHEMA public"))
        for path in MIGRATIONS:
            conn.execute(text(path.read_text()))
    return engine


@pytest.fixture
def conn(engine):
    with engine.connect() as conn:
        tx = conn.begin()
        yield conn
        tx.rollback()
