import os

os.environ.setdefault("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5433/kremls_test")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from api.database import Base, engine
from api.main import app
import api.models  # noqa: F401  registers the models on Base.metadata

# The schema is dropped and recreated, so never let this run against a real database.
assert engine.url.database.endswith("_test"), "DATABASE_URL must point to a *_test database"


@pytest.fixture(scope="session", autouse=True)
def schema():
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture(autouse=True)
def clean_tables():
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE users, fortresses, comments RESTART IDENTITY CASCADE"))


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def token(client):
    r = client.post("/api/auth/register", json={"username": "andrey", "email": "a@test.com", "password": "secret"})
    return r.json()["accessToken"]


@pytest.fixture
def fortress_id():
    with engine.begin() as conn:
        return conn.execute(text(
            "INSERT INTO fortresses (name, city, foundation_year, location) "
            "VALUES ('Kazan Kremlin', 'Kazan', 1552, ST_SetSRID(ST_MakePoint(49.1064, 55.7999), 4326)) "
            "RETURNING id"
        )).scalar_one()
