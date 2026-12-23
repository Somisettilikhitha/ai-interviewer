import hashlib
import hmac
import secrets
import sqlite3
from datetime import datetime, timezone

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import new_id
from app.db.session import connect
from app.services.interview_service import utcnow

PASSWORD_ITERATIONS = 600_000
SESSION_LIFETIME_SECONDS = 60 * 60 * 24 * 30
bearer_scheme = HTTPBearer(auto_error=False)
_DUMMY_SALT = bytes(16)
_DUMMY_HASH = hashlib.pbkdf2_hmac(
    "sha256", b"unmatchable-password", _DUMMY_SALT, PASSWORD_ITERATIONS
)


def _password_hash(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS
    )


def _encode_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = _password_hash(password, salt)
    return f"{salt.hex()}:{digest.hex()}"


def _verify_password(password: str, encoded_hash: str) -> bool:
    try:
        salt_hex, digest_hex = encoded_hash.split(":", 1)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(_password_hash(password, salt), expected)


def _issue_session(user_id: str | None = None) -> dict:
    token = secrets.token_urlsafe(32)
    session_id = new_id()
    now = datetime.now(timezone.utc).timestamp()
    expires_at = now + SESSION_LIFETIME_SECONDS
    with connect() as db:
        db.execute("DELETE FROM auth_sessions WHERE expires_at<=?", (now,))
        db.execute(
            "INSERT INTO auth_sessions(id, user_id, token_hash, expires_at, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                session_id,
                user_id,
                hashlib.sha256(token.encode("ascii")).hexdigest(),
                expires_at,
                utcnow(),
            ),
        )
        user = (
            db.execute(
                "SELECT id, email, display_name FROM users WHERE id=?", (user_id,)
            ).fetchone()
            if user_id
            else None
        )
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_at": expires_at,
        "user": dict(user) if user else None,
        "is_demo": user_id is None,
    }


def create_account(email: str, password: str, name: str) -> dict:
    user_id = new_id()
    password_hash = _encode_password(password)
    try:
        with connect() as db:
            db.execute(
                "INSERT INTO users(id, email, display_name, password_hash, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (user_id, email, name, password_hash, utcnow()),
            )
    except sqlite3.IntegrityError as exc:
        raise ValueError("An account with this email already exists.") from exc
    return _issue_session(user_id)


def authenticate(email: str, password: str) -> dict:
    with connect() as db:
        user = db.execute(
            "SELECT id, email, password_hash FROM users WHERE email=?", (email,)
        ).fetchone()
    if user:
        password_matches = _verify_password(password, user["password_hash"])
    else:
        hmac.compare_digest(_password_hash(password, _DUMMY_SALT), _DUMMY_HASH)
        password_matches = False
    if not password_matches:
        raise ValueError("Email or password is incorrect.")
    return _issue_session(user["id"])


def get_current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Authentication required.")
    token_hash = hashlib.sha256(credentials.credentials.encode("ascii", "ignore")).hexdigest()
    now = datetime.now(timezone.utc).timestamp()
    with connect() as db:
        row = db.execute(
            "SELECT s.id AS session_id, s.user_id, u.email, u.display_name "
            "FROM auth_sessions s LEFT JOIN users u ON u.id=s.user_id "
            "WHERE s.token_hash=? AND s.expires_at>?",
            (token_hash, now),
        ).fetchone()
    if not row:
        raise HTTPException(status_code=401, detail="Session is invalid or expired.")
    return {
        "session_id": row["session_id"],
        "user_id": row["user_id"],
        "email": row["email"],
        "name": row["display_name"],
        "is_demo": row["user_id"] is None,
        "owner_id": row["user_id"] or f"demo:{row['session_id']}",
    }


def require_interview_owner(interview_id: str, principal: dict) -> None:
    with connect() as db:
        owned = db.execute(
            "SELECT 1 FROM interviews WHERE id=? AND owner_id=?",
            (interview_id, principal["owner_id"]),
        ).fetchone()
    if not owned:
        raise HTTPException(
            status_code=404,
            detail={"code": "NOT_FOUND", "message": "Interview not found."},
        )


def revoke_session(session_id: str) -> None:
    with connect() as db:
        db.execute("DELETE FROM auth_sessions WHERE id=?", (session_id,))


def create_demo_session() -> dict:
    return _issue_session()
