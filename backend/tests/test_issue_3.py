"""Reproduction test for issue #3: case-sensitive book search."""

from fastapi.testclient import TestClient


def test_search_is_case_insensitive(client: TestClient, auth_headers: dict):
    """Search for 'lord' should find 'The Lord of the Rings'.
    
    Issue #3: GET /books?search=... only matches exact case in stored titles.
    A user searching for 'lord' doesn't see 'The Lord of the Rings'.
    """
    # Add two books with 'lord' in different cases
    resp1 = client.post(
        "/books",
        json={"title": "The Lord of the Rings", "author": "Tolkien", "year": 1954},
        headers=auth_headers,
    )
    assert resp1.status_code == 201, resp1.text
    
    resp2 = client.post(
        "/books",
        json={"title": "lord of the flies", "author": "Golding", "year": 1954},
        headers=auth_headers,
    )
    assert resp2.status_code == 201, resp2.text
    
    # Lowercase search should find BOTH books
    resp = client.get("/books?search=lord", headers=auth_headers)
    assert resp.status_code == 200, resp.text
    books = resp.json()
    
    # Bug: currently only finds "lord of the flies" (1 book)
    # Expected: finds both books (2 books)
    assert len(books) == 2, f"Expected 2 books for 'lord', got {len(books)}"
    
    titles = {b["title"] for b in books}
    assert "The Lord of the Rings" in titles
    assert "lord of the flies" in titles
