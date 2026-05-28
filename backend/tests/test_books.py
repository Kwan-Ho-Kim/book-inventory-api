"""Baseline tests — these MUST pass on a clean checkout.

We deliberately don't test the planted bugs here; the AutoIssueFixer pipeline
will write its own repro tests for each open issue.
"""

from __future__ import annotations


def _seed(client, auth_headers, count: int = 3) -> list[dict]:
    out = []
    for i in range(count):
        resp = client.post(
            "/books",
            headers=auth_headers,
            json={"title": f"Book {i}", "author": "anon", "year": 2000 + i},
        )
        assert resp.status_code == 201, resp.text
        out.append(resp.json())
    return out


def test_login_with_correct_password_returns_token(client):
    resp = client.post(
        "/login",
        json={"username": "alice", "password": "correct-horse-battery-staple"},
    )
    assert resp.status_code == 200
    assert resp.json()["token"]


def test_login_with_wrong_password_rejected(client):
    resp = client.post(
        "/login",
        json={"username": "alice", "password": "wrong"},
    )
    assert resp.status_code == 401


def test_create_book_requires_auth(client):
    resp = client.post(
        "/books",
        json={"title": "Unauthorised", "author": "x", "year": 2020},
    )
    assert resp.status_code == 401


def test_get_single_book(client, auth_headers):
    [b0, _, _] = _seed(client, auth_headers)
    resp = client.get(f"/books/{b0['id']}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Book 0"


def test_get_missing_book_is_404(client):
    resp = client.get("/books/999")
    assert resp.status_code == 404


def test_patch_partial_update_keeps_other_fields(client, auth_headers):
    [b0, _, _] = _seed(client, auth_headers)
    resp = client.patch(
        f"/books/{b0['id']}", headers=auth_headers, json={"year": 1999}
    )
    assert resp.status_code == 200
    updated = resp.json()
    assert updated["year"] == 1999
    assert updated["title"] == "Book 0"  # untouched
    assert updated["author"] == "anon"


def test_delete_book(client, auth_headers):
    [b0, _, _] = _seed(client, auth_headers)
    resp = client.delete(f"/books/{b0['id']}", headers=auth_headers)
    assert resp.status_code == 204
    follow = client.get(f"/books/{b0['id']}")
    assert follow.status_code == 404
