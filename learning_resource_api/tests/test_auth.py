from tests.conftest import login, token

def test_login_success(client):
    response = client.post(
        "/auth/login",
        json={
            "username": "student01",
            "password": "123456"
        }
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert "access_token" in body

def test_invalid_username_returns_401(client):
    response = client.post(
        "/auth/login",
        json={
            "username": "unknown",
            "password": "123456"
        }
    )

    assert response.status_code == 401

def test_wrong_password_returns_401(client):
    response = client.post(
        "/auth/login",
        json={
            "username": "student01",
            "password": "wrong"
        }
    )

    assert response.status_code == 401

def test_inactive_account_returns_403(client):
    response = client.post(
        "/auth/login",
        json={
            "username": "student02",
            "password": "123456"
        }
    )

    assert response.status_code == 403

def test_locked_after_token_issued_returns_403(client):
    access_token = login(client, "student01", "123456")

    from data.store import users
    users["student01"]["is_active"] = False

    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 403

def test_invalid_token_role_does_not_grant_admin(client):
    access_token = token("student01", "super_admin")

    response = client.post(
        "/resources",
        headers={"Authorization": f"Bearer {access_token}"},
        json={
            "title": "Fake Admin Resource",
            "description": "Invalid role token",
            "url": "https://example.com/fake.pdf"
        }
    )

    assert response.status_code == 403

def test_expired_token_returns_401(client):
    access_token = token(
        "student01",
        "user",
        expires_minutes=-1
    )

    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 401
