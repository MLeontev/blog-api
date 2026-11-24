import os
from datetime import UTC, datetime, timedelta
from hashlib import sha256

import jwt

JWT_SECRET = os.environ["JWT_SECRET"]
JWT_ALGORITHM = "HS256"
JWT_ISSUER = "blog-api"
JWT_AUDIENCE = "blog-api"
ACCESS_TOKEN_TTL = timedelta(minutes=15)
REFRESH_TOKEN_TTL = timedelta(days=15)


def hash_refresh_token(token: str) -> str:
    return sha256(token.encode()).hexdigest()


def create_access_token(user_id: int) -> str:
    return jwt.encode(
        {
            "sub": str(user_id),
            "exp": datetime.now(UTC) + ACCESS_TOKEN_TTL,
            "iss": JWT_ISSUER,
            "aud": JWT_AUDIENCE,
        },
        key=JWT_SECRET,
        algorithm=JWT_ALGORITHM,
    )


def get_user_id_from_token(token: str) -> int | None:
    try:
        payload = jwt.decode(
            token,
            key=JWT_SECRET,
            algorithms=[JWT_ALGORITHM],
            issuer=JWT_ISSUER,
            audience=JWT_AUDIENCE,
            options={"require": ["sub", "exp", "iss", "aud"]},
        )
        user_id = int(payload["sub"])
    except jwt.InvalidTokenError, TypeError, ValueError:
        return None

    if user_id < 1:
        return None

    return user_id
