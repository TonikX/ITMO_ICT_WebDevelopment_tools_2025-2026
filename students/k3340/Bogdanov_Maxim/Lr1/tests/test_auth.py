from fastapi.testclient import TestClient


def test_register_login_and_change_password(client: TestClient) -> None:
    register_response = client.post(
        "/auth/register",
        json={
            "email": "student@example.com",
            "full_name": "Student Example",
            "password": "initial-password",
        },
    )
    assert register_response.status_code == 201
    token = register_response.json()["access_token"]

    me_response = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "student@example.com"

    login_response = client.post(
        "/auth/token",
        data={"username": "student@example.com", "password": "initial-password"},
    )
    assert login_response.status_code == 200
    assert login_response.json()["token_type"] == "bearer"

    password_response = client.patch(
        "/users/me/password",
        headers={"Authorization": f"Bearer {token}"},
        json={"current_password": "initial-password", "new_password": "updated-password"},
    )
    assert password_response.status_code == 204

    old_login_response = client.post(
        "/auth/token",
        data={"username": "student@example.com", "password": "initial-password"},
    )
    assert old_login_response.status_code == 401

    new_login_response = client.post(
        "/auth/token",
        data={"username": "student@example.com", "password": "updated-password"},
    )
    assert new_login_response.status_code == 200


def test_duplicate_registration_is_rejected(client: TestClient) -> None:
    payload = {
        "email": "duplicate@example.com",
        "full_name": "Duplicate User",
        "password": "safe-password",
    }

    assert client.post("/auth/register", json=payload).status_code == 201
    assert client.post("/auth/register", json=payload).status_code == 409


def test_users_list_does_not_expose_emails(client: TestClient) -> None:
    first = client.post(
        "/auth/register",
        json={
            "email": "first@example.com",
            "full_name": "First User",
            "password": "safe-password",
        },
    )
    assert first.status_code == 201
    second = client.post(
        "/auth/register",
        json={
            "email": "second@example.com",
            "full_name": "Second User",
            "password": "safe-password",
        },
    )
    assert second.status_code == 201

    response = client.get(
        "/users",
        headers={"Authorization": f"Bearer {first.json()['access_token']}"},
    )
    assert response.status_code == 200
    assert len(response.json()) == 2
    assert "email" not in response.json()[0]
