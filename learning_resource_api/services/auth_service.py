from fastapi import HTTPException, status
from data.store import users
from security.security import create_access_token

def authenticate_user(username: str, password: str):
    user = users.get(username)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    if not user["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    if user["password"] != password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    return {
        "access_token": create_access_token(
            user["username"],
            user["role"]
        ),
        "token_type": "bearer"
    }
