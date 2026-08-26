"""Shared fixtures — isolated SQLite per test."""
import pytest
from app.plugins import db as dbm


@pytest.fixture()
def fresh_db(tmp_path):
    dbm._db = None
    dbm._db_path = str(tmp_path / "test.db")
    yield
    if dbm._db is not None:
        dbm._db.close()
    dbm._db = None
