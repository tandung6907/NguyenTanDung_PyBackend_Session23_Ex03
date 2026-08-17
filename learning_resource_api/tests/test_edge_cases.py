from tests.conftest import login

def test_user_cannot_access_unpublished_resource(client):
    access_token = login(client, "student01", "123456")

    response = client.get(
        "/resources/2",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 404

def test_missing_resource_returns_404(client):
    access_token = login(client, "student01", "123456")

    response = client.get(
        "/resources/999",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 404

def test_options_does_not_require_jwt(client):
    response = client.options(
        "/resources",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "Authorization"
        }
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"

def test_health_is_public(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_cors_rejects_unknown_origin(client):
    response = client.options(
        "/resources",
        headers={
            "Origin": "http://evil.example",
            "Access-Control-Request-Method": "GET"
        }
    )

    assert "access-control-allow-origin" not in response.headers

def test_response_contains_request_headers(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert "x-request-id" in response.headers
    assert "x-process-time" in response.headers

def test_invalid_input_does_not_crash(client):
    response = client.post(
        "/auth/login",
        json={
            "username": "",
            "password": ""
        }
    )

    assert response.status_code == 422
