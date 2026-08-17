from datetime import datetime, timedelta, timezone
import jwt
from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

def create_access_token(username: str, role: str, expires_minutes: int | None = None):
    minutes = (
        ACCESS_TOKEN_EXPIRE_MINUTES
        if expires_minutes is None
        else expires_minutes
    )

    expire = datetime.now(timezone.utc) + timedelta(minutes=minutes)

    payload = {
        "sub": username,
        "role": role,
        "exp": expire,
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
