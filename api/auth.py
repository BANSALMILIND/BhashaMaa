# api/auth.py
# JWT authentication for BhashaMaa.
# Login hands out a signed token; protected routes check it.
#
# SECRET: set the environment variable BHASHAMAA_JWT_SECRET before deploying.
#   Windows (this terminal only):  set BHASHAMAA_JWT_SECRET=some-long-random-string
# The fallback below is for local development only.

import os
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

SECRET_KEY = os.environ.get("BHASHAMAA_JWT_SECRET", "dev-only-change-me-not-for-production-32b")
ALGORITHM = "HS256"
TOKEN_TTL_MINUTES = 60

_bearer = HTTPBearer(auto_error=False)


def create_access_token(student_id: str, ttl_minutes: int = TOKEN_TTL_MINUTES,
                        secret: Optional[str] = None) -> str:
    """Sign a token that says 'this caller is student_id' and expires soon."""
    now = datetime.now(timezone.utc)
    payload = {"sub": str(student_id), "iat": now, "exp": now + timedelta(minutes=ttl_minutes)}
    return jwt.encode(payload, secret or SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str, secret: Optional[str] = None) -> str:
    """Return the student_id inside a valid token, or raise 401."""
    try:
        payload = jwt.decode(
            token,
            secret or SECRET_KEY,
            algorithms=[ALGORITHM],            # never accept 'none' or other algorithms
            options={"require": ["exp", "sub"]},
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    return payload["sub"]


def get_current_student_id(
    creds: Optional[HTTPAuthorizationCredentials] = Depends(_bearer),
) -> str:
    """Dependency: who is calling? (401 if no valid token)"""
    if creds is None:
        raise HTTPException(status_code=401, detail="Missing token")
    return decode_token(creds.credentials)


def require_same_student(student_id: str, current: str = Depends(get_current_student_id)) -> str:
    """Dependency for routes like /student/{student_id}/...
    The token's student must match the student_id in the URL (403 otherwise)."""
    if student_id != current:
        raise HTTPException(status_code=403, detail="You can only access your own data")
    return current


def check_same_student(claimed_student_id: str, current: str) -> None:
    """For routes that take student_id in the request BODY (not the URL):
    the id the caller claims must match the id inside their token (403 otherwise)."""
    if claimed_student_id != current:
        raise HTTPException(status_code=403, detail="You can only act as yourself")
