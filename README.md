# Book Inventory API

A tiny FastAPI service for a personal book library — list, search, paginate,
update with basic auth. Stored in SQLite via SQLAlchemy. The whole backend
lives in `backend/`.

## Quick start

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
# then visit http://127.0.0.1:8000/docs
```

## Running tests

```bash
cd backend
uv run pytest
```

## Auth

`POST /login` with `{"username": "...", "password": "..."}` returns a token.
Pass it as `Authorization: Bearer <token>` on mutating endpoints
(`POST /books`, `PATCH /books/{id}`, `DELETE /books/{id}`).

A single seed user exists for local development:
- username: `alice`
- password: `correct-horse-battery-staple`

## Endpoints

| Method | Path | Notes |
|--------|------|-------|
| `GET`  | `/books` | List books, supports `?page=N&page_size=M&search=...` |
| `GET`  | `/books/{id}` | Single book |
| `POST` | `/books` | Create (auth required) |
| `PATCH`| `/books/{id}` | Partial update (auth required) |
| `DELETE` | `/books/{id}` | Delete (auth required) |
| `POST` | `/login` | Get a session token |
