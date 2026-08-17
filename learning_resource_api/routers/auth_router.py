from fastapi import APIRouter
from schemas.schemas import LoginRequest, TokenResponse
from services.auth_service import authenticate_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest):
    return authenticate_user(data.username, data.password)
