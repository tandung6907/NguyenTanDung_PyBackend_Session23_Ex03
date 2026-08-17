from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from middleware.request_middleware import RequestMiddleware
from routers import auth_router, user_router, resource_router, health_router

app = FastAPI(
    title="Learning Resource API",
    version="1.0.0",
    description="REST API quản lý tài nguyên học tập bằng JWT"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.add_middleware(RequestMiddleware)

app.include_router(auth_router.router)
app.include_router(user_router.router)
app.include_router(resource_router.router)
app.include_router(health_router.router)
