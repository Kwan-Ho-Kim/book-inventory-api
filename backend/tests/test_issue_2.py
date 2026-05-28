"""Test for issue #2: POST /login accepts empty password."""

import pytest


def test_login_rejects_empty_password(client):
    """Issue #2 — empty password should be rejected with 401."""
    resp = client.post(
        "/login",
        json={"username": "alice", "password": ""},
    )
    # Bug: currently returns 200 + token; should be 401.
    assert resp.status_code == 401, f"Expected 401, got {resp.status_code}: {resp.text}"
    assert "detail" in resp.json()


def test_login_rejects_wrong_password(client):
    """Sanity check: wrong non-empty password is rejected."""
    resp = client.post(
        "/login",
        json={"username": "alice", "password": "definitely-wrong"},
    )
    assert resp.status_code == 401


def test_login_accepts_correct_password(client):
    """Sanity check: correct password succeeds."""
    resp = client.post(
        "/login",
        json={"username": "alice", "password": "correct-horse-battery-staple"},
    )
    assert resp.status_code == 200
    assert "token" in resp.json()
