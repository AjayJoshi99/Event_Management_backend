from fastapi import HTTPException
from fastapi.testclient import TestClient
from unittest.mock import patch
import pytest

from app.main import create_app   
from app.dependencies.dependencies import get_current_user

app = create_app(testing=True)

client = TestClient(app)

def override_get_current_user():
    return {
        "user_id": "1",
        "username": "ajay",
        "email": "ajay@test.com",
        "role": "User"
    }

@patch("app.api.auth_api.AuthService.register_user")
def test_register_success(mock_register):

    mock_register.return_value = {"message": "User registered"}

    payload = {
        "user_name": "ajay",
        "email": "ajay@test.com",
        "password": "12345678",
        "confirm_password": "12345678",
    }

    response = client.post("/app/api/v1/auth/register", json=payload)

    assert response.status_code == 200
    assert response.json()["message"] == "User registered"


@patch("app.api.auth_api.AuthService.register_user")
def test_register_user_exists(mock_register):

    mock_register.side_effect = HTTPException(status_code=401, detail="User already exists")

    payload = {
        "user_name": "ajay",
        "email": "ajay@test.com",
        "password": "12345678",
        "confirm_password": "12345678"
    }

    response = client.post("/app/api/v1/auth/register", json=payload)

    assert response.status_code == 401
    assert response.json()["detail"] == "User already exists"


@patch("app.api.auth_api.AuthService.verify_user_service")
def test_verify_email_success(mock_verify):

    mock_verify.return_value = {"message": "Email verified"}

    token = "sample-token"

    response = client.get(f"/app/api/v1/auth/verify-email/{token}")

    assert response.status_code == 200
    assert response.json()["message"] == "Email verified"


@patch("app.api.auth_api.AuthService.verify_user_service")
def test_verify_email_invalid_token(mock_verify):

    mock_verify.side_effect = HTTPException(
        status_code=400,
        detail="Invalid token"
    )

    response = client.get("/app/api/v1/auth/verify-email/bad-token")

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid token"


@patch("app.api.auth_api.AuthService.login_service")
def test_login_success(mock_login):

    mock_login.return_value = {
        "access_token": "abc",
        "refresh_token": "xyz",
        "token_type": "bearer"
    }

    response = client.post(
        "/app/api/v1/auth/login",
        data={
            "username": "ajay",
            "password": "12345678"
        }
    )

    assert response.status_code == 200
    assert response.json()["access_token"] == "abc"


@patch("app.api.auth_api.AuthService.login_service")
def test_login_invalid_credentials(mock_login):

    mock_login.side_effect = HTTPException(
        status_code=401,
        detail="Invalid credentials"
    )

    response = client.post(
        "/app/api/v1/auth/login",
        data={
            "username": "ajay",
            "password": "wrongpass"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


@patch("app.api.auth_api.AuthService.refresh_token_service")
def test_refresh_token_success(mock_refresh):

    mock_refresh.return_value = {
        "access_token": "new_access",
        "refresh_token": "new_refresh",
        "token_type": "bearer"
    }

    client.cookies.set("refresh_token", "valid-token")

    response = client.get("/app/api/v1/auth/refresh")

    assert response.status_code == 200
    assert response.json()["access_token"] == "new_access"


@patch("app.api.auth_api.AuthService.refresh_token_service")
def test_refresh_token_missing_cookie(mock_refresh):

    mock_refresh.side_effect = HTTPException(
        status_code=401,
        detail="Login required"
    )
    response = client.get("/app/api/v1/auth/refresh")

    assert response.status_code == 401
    assert response.json()["detail"] == "Login required"


def test_me_success():

    app.dependency_overrides[get_current_user] = override_get_current_user

    response = client.get("/app/api/v1/auth/me")

    assert response.status_code == 200
    assert response.json()["username"] == "ajay"

    app.dependency_overrides.clear()


def test_me_unauthorized():

    response = client.get("/app/api/v1/auth/me")

    assert response.status_code in [401, 403]