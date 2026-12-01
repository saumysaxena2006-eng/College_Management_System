"""
security.py  -  password hashing and JWT token creation / checking.
(No FastAPI code here, only plain Python helpers.)
"""
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt  # PyJWT

import config

HASH_ROUNDS = 200_000


def hash_password(password: str) -> str:
    """Turns a plain password into a safe hash (so the real password is never stored)."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), HASH_ROUNDS).hex()
    return f"pbkdf2_sha256${HASH_ROUNDS}${salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Checks a typed password against the stored hash."""
    try:
        _, rounds, salt, digest = stored_hash.split("$")
        new_digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), int(rounds)).hex()
    except (ValueError, AttributeError):
        return False
    return hmac.compare_digest(new_digest, digest)


def create_access_token(user_id: int, role: str) -> str:
    """Creates the JWT that the browser sends with every request after login."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": str(user_id), "role": role, "exp": expire}
    return jwt.encode(payload, config.SECRET_KEY, algorithm=config.ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Returns the data inside a token. Raises jwt.PyJWTError if invalid or expired."""
    return jwt.decode(token, config.SECRET_KEY, algorithms=[config.ALGORITHM])
