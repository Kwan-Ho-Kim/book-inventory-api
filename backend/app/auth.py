"""Tiny auth: single seed user + opaque session tokens kept in memory.

Production code would use bcrypt + a real DB-backed sessions table; this is
the minimum surface a small private service needs.
"""

from __future__ import annotations

import hashlib
import secrets

# Seed user. In real life this would be in the DB. For this toy service we
# keep it inline so tests are reproducible.
_SEED_USERNAME = "alice"
# Password: "correct-horse-battery-staple"
_SEED_PASSWORD_HASH = hashlib.sha256(b"correct-horse-battery-staple").hexdigest()

# token -> username
_SESSIONS: dict[str, str] = {}


def _hash(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(username: str, provided: str) -> bool:
    """Return True iff (username, password) match the seed user.

    BUG (issue #2 - planted): the empty-input short-circuit is wrong. The
    `not provided` clause was meant to "fail fast on blank inputs", but the
    `or` makes it a positive: any empty password returns True. Callers that
    treat True as "authenticated" let blank-password requests through.
    """
    if username != _SEED_USERNAME:
        return False
    if not provided:
        return False
    if _hash(provided) == _SEED_PASSWORD_HASH:
        return True
    return False


def issue_token(username: str) -> str:
    token = secrets.token_urlsafe(24)
    _SESSIONS[token] = username
    return token


def lookup_user(token: str | None) -> str | None:
    if token is None:
        return None
    return _SESSIONS.get(token)
