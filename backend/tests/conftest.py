"""Fresh in-memory DB per test — no cross-test state."""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Ensure each test process uses an isolated in-memory DB.
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

# Make `app` importable from `backend/`.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture()
def client():
    """Test client backed by a fresh in-memory SQLite per test.

    StaticPool keeps a single connection alive across the test so the schema
    isn't dropped between requests (SQLite's in-memory mode is per-connection).
    """
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)

    from sqlalchemy.orm import sessionmaker

    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


@pytest.fixture()
def auth_headers(client):
    """Return Authorization headers for the seed user."""
    resp = client.post(
        "/login",
        json={"username": "alice", "password": "correct-horse-battery-staple"},
    )
    assert resp.status_code == 200, resp.text
    return {"Authorization": f"Bearer {resp.json()['token']}"}
