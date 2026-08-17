from tests.conftest import login

def test_user_can_view_published_resources(client):
    access_token = login(client, "student01", "123456")

    response = client.get(
        "/resources",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["is_published"] is True

def test_admin_can_view_published_and_unpublished_resources(client):
    access_token = login(client, "admin01", "123456")

    response = client.get(
        "/resources",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 2

def test_user_cannot_create_resource(client):
    access_token = login(client, "student01", "123456")

    response = client.post(
        "/resources",
        headers={"Authorization": f"Bearer {access_token}"},
        json={
            "title": "User Resource",
            "description": "Should fail",
            "url": "https://example.com/user.pdf"
        }
    )

    assert response.status_code == 403

def test_user_cannot_publish_resource(client):
    access_token = login(client, "student01", "123456")

    response = client.patch(
        "/resources/1/publish",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 403

def test_user_cannot_delete_resource(client):
    access_token = login(client, "student01", "123456")

    response = client.delete(
        "/resources/1",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 403

def test_admin_can_create_resource(client):
    access_token = login(client, "admin01", "123456")

    response = client.post(
        "/resources",
        headers={"Authorization": f"Bearer {access_token}"},
        json={
            "title": "New Resource",
            "description": "Created by admin",
            "url": "https://example.com/new.pdf"
        }
    )

    assert response.status_code == 201

def test_admin_can_publish_resource(client):
    access_token = login(client, "admin01", "123456")

    response = client.patch(
        "/resources/2/publish",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 200
    assert response.json()["is_published"] is True

def test_admin_can_delete_resource(client):
    access_token = login(client, "admin01", "123456")

    response = client.delete(
        "/resources/1",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 204
