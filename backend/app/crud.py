"""DB operations for books."""

from __future__ import annotations

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models, schemas


def create_book(db: Session, payload: schemas.BookCreate) -> models.Book:
    book = models.Book(
        title=payload.title,
        author=payload.author,
        year=payload.year,
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


def get_book(db: Session, book_id: int) -> Optional[models.Book]:
    return db.get(models.Book, book_id)


def list_books(
    db: Session,
    *,
    page: int = 1,
    page_size: int = 10,
    search: Optional[str] = None,
) -> list[models.Book]:
    """Paginated, optionally search-filtered list of books.

    BUG (issue #1 - planted): the OFFSET should be `(page - 1) * page_size`
    so that page=1 returns the first chunk. As written, page=1 returns rows
    starting at offset 10 — the entire first page is silently skipped.

    BUG (issue #3 - planted): search uses `contains` (case-sensitive). A
    library search for "lord" should still find "The Lord of the Rings",
    but `contains` is case-sensitive in SQLite, so a query in the wrong
    case returns nothing.
    """
    stmt = select(models.Book)
    if search:
        stmt = stmt.where(models.Book.title.ilike(f"%{search}%"))
    stmt = stmt.order_by(models.Book.id.asc())
    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    return list(db.scalars(stmt).all())


def update_book(
    db: Session, book_id: int, payload: schemas.BookUpdate
) -> Optional[models.Book]:
    book = db.get(models.Book, book_id)
    if book is None:
        return None
    data = payload.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(book, field, value)
    db.commit()
    db.refresh(book)
    return book


def delete_book(db: Session, book_id: int) -> bool:
    book = db.get(models.Book, book_id)
    if book is None:
        return False
    db.delete(book)
    db.commit()
    return True
