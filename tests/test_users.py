"""
Integration tests for the user authentication flow.
Covers registration, login and password length limits through the public API.
"""
import uuid

from fastapi.testclient import TestClient

from src.main import ObserverTasker

client = TestClient(ObserverTasker)

TEST_PASSWORD = "password123"


def unique_username() -> str:
    """Generate a unique username so repeated test runs do not collide (409)."""
    return f"user_{uuid.uuid4().hex[:8]}"


def test_register_and_login_returns_token():
    """A newly registered user can log in and receives a bearer access token."""
    username = unique_username()

    # Register a new user
    response = client.post(
        "/users/register",
        json={"username": username, "password": TEST_PASSWORD},
    )

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["username"] == username

    # Log in with the same credentials
    response = client.post(
        "/users/login",
        data={"username": username, "password": TEST_PASSWORD}
    )
    assert response.status_code == 200, response.text

    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


# bcrypt hashes at most 72 bytes, so longer passwords must be rejected (422)
# or treated as wrong credentials (401/400), never cause a 500 (#45).

def test_register_with_password_over_72_bytes_is_rejected():
    """A 73-byte ASCII password is rejected at registration."""
    response = client.post(
        "/users/register",
        json={"username": unique_username(), "password": "a" * 73},
    )
    assert response.status_code == 422, response.text


def test_register_with_cyrillic_password_over_72_bytes_is_rejected():
    """40 Cyrillic letters are only 40 characters but 80 bytes, so they are rejected."""
    response = client.post(
        "/users/register",
        json={"username": unique_username(), "password": "п" * 40},
    )
    assert response.status_code == 422, response.text


def test_register_and_login_with_password_of_exactly_72_bytes():
    """A password of exactly 72 bytes is the boundary value and still works."""
    username = unique_username()
    password = "a" * 72

    response = client.post(
        "/users/register",
        json={"username": username, "password": password},
    )
    assert response.status_code == 200, response.text

    response = client.post(
        "/users/login",
        data={"username": username, "password": password},
    )
    assert response.status_code == 200, response.text


def test_login_with_password_over_72_bytes_returns_401():
    """An over-long password at login is a wrong password, not a server error."""
    username = unique_username()
    client.post("/users/register", json={"username": username, "password": TEST_PASSWORD})

    response = client.post(
        "/users/login",
        data={"username": username, "password": "a" * 100},
    )
    assert response.status_code == 401, response.text


def test_password_change_with_new_password_over_72_bytes_is_rejected(auth_headers):
    """The new password must fit the bcrypt limit."""
    response = client.patch(
        "/users/me/password",
        json={"old_password": TEST_PASSWORD, "new_password": "a" * 73},
        headers=auth_headers,
    )
    assert response.status_code == 422, response.text


def test_password_change_with_old_password_over_72_bytes_returns_400(auth_headers):
    """An over-long old password is simply incorrect."""
    response = client.patch(
        "/users/me/password",
        json={"old_password": "a" * 100, "new_password": "new_password123"},
        headers=auth_headers,
    )
    assert response.status_code == 400, response.text
