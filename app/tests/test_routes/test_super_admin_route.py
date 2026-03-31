from fastapi.testclient import TestClient
from fastapi import HTTPException
from unittest.mock import patch
import pytest

from app.main import create_app  
from app.dependencies.dependencies import get_current_user

app = create_app(testing=True)

client = TestClient(app)

def override_current_user():
    user = {
        "username" : "ajay",
        "email" : "ajay@gmail.com"
    }
    return user

app.dependency_overrides[get_current_user] = override_current_user

@patch("app.api.super_admin_api.SuperAdminServices.add_admin_services")
def test_admin_register(mock_add_admin):
    mock_add_admin.return_value = {"message" : "User registered"}

    payload = {
        "user_name": "ajay",
        "email": "ajay@test.com",
        "password": "12345678",
        "confirm_password": "12345678",
    }

    response = client.post("/app/api/v1/register/admin", json = payload)

    assert response.status_code == 200
    assert "User registered" in response.json()['message']


@patch("app.api.super_admin_api.SuperAdminServices.add_admin_services")
def test_admin_register_failure(mock_add_admin):
    mock_add_admin.side_effect = HTTPException(status_code=401, detail="Invalid user")

    payload = {
        "user_name": "ajay",
        "email": "ajay@test.com",
        "password": "12345678",
        "confirm_password": "12345678",
    }

    response = client.post("/app/api/v1/register/admin", json = payload)

    assert response.status_code == 401
    assert response.json()['detail'] == "Invalid user"
