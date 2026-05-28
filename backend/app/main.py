from __future__ import annotations

from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Query, status
from sqlalchemy.orm import Session

from . import auth, crud, models, schemas
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="book-inventory-api")


def require_user(authorization: Optional[str] = Header(None)) -> str:
    token = None
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1]
    user = auth.lookup_user(token)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid token"
        )
    return user


@app.post("/login", response_model=schemas.LoginResponse)
def login(payload: schemas.LoginRequest):
    if not auth.verify_password(payload.username, payload.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="bad credentials"
        )
    token = auth.issue_token(payload.username)
    return schemas.LoginResponse(token=token)


@app.get("/books", response_model=list[schemas.BookOut])
def list_books(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    return crud.list_books(db, page=page, page_size=page_size, search=search)


@app.get("/books/{book_id}", response_model=schemas.BookOut)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = crud.get_book(db, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="book not found")
    return book


@app.post("/books", response_model=schemas.BookOut, status_code=201)
def create_book(
    payload: schemas.BookCreate,
    _user: str = Depends(require_user),
    db: Session = Depends(get_db),
):
    return crud.create_book(db, payload)


@app.patch("/books/{book_id}", response_model=schemas.BookOut)
def update_book(
    book_id: int,
    payload: schemas.BookUpdate,
    _user: str = Depends(require_user),
    db: Session = Depends(get_db),
):
    book = crud.update_book(db, book_id, payload)
    if book is None:
        raise HTTPException(status_code=404, detail="book not found")
    return book


@app.delete("/books/{book_id}", status_code=204)
def delete_book(
    book_id: int,
    _user: str = Depends(require_user),
    db: Session = Depends(get_db),
):
    ok = crud.delete_book(db, book_id)
    if not ok:
        raise HTTPException(status_code=404, detail="book not found")
