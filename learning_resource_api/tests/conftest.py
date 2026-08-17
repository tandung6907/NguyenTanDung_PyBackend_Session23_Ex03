import pytest
from fastapi.testclient import TestClient
from main import app
from data.store import resources, users
from security.security import create_access_token

@pytest.fixture(autouse=True)
def reset_data():
    users["admin01"]["is_active"] = True
    users["admin01"]["role"] = "admin"
    users["student01"]["is_active"] = True
    users["student01"]["role"] = "user"
    users["student02"]["is_active"] = False
    users["student02"]["role"] = "user"

    resources.clear()
    resources.extend([
        {
            "id": 1,
            "title": "JWT Authorization",
            "description": "Tài liệu JWT",
            "url": "https://example.com/jwt.pdf",
            "is_published": True,
            "created_by": "admin01",
        },
        {
            "id": 2,
            "title": "Private Resource",
            "description": "Tài liệu chưa công khai",
            "url": "https://example.com/private.pdf",
            "is_published": False,
            "created_by": "admin01",
        }
    ])

@pytest.fixture
def client():
    return TestClient(app)

def login(client, username, password):
    response = client.post(
        "/auth/login",
        json={
            "username": username,
            "password": password
        }
    )
    return response.json()["access_token"]

def token(username, role, expires_minutes=None):
    return create_access_token(username, role, expires_minutes)
