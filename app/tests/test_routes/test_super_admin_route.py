from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from fastapi import HTTPException

from app.main import create_app   
app = create_app(testing=True)
client = TestClient(app)


@patch("app.services.super_admin_services.SuperAdminServices.add_admin_services")
def test_register_admin_success(mock_add_admin):

    mock_add_admin.return_value = {
        "message": "Admin registered successfully"
    }

    response = client.post(
        "/app/api/v1/register/admin/admin/secret123",
        json={
            "user_name": "new_admin",
            "email": "admin@test.com",
            "password": "pass1234",
            "confirm_password": "pass1234",
        }
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Admin registered successfully"
    }

    mock_add_admin.assert_called_once()


@patch("app.api.super_admin_api.SuperAdminServices.add_admin_services")
def test_register_admin_invalid_credentials(mock_add_admin):

    mock_add_admin.side_effect = HTTPException(
        status_code=403,
        detail="Invalid super admin credentials"
    )

    payload = {
        "user_name": "new_admin",
        "email": "admin@test.com",
        "password": "12345678",
        "confirm_password": "12345678"
    }

    response = client.post(
        "/app/api/v1/register/admin/wrong_user/wrong_pass",
        json=payload
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Invalid super admin credentials"


def test_register_admin_validation_error():

    payload = {
        "username": "only_name"
    }

    response = client.post(
        "/app/api/v1/register/admin/admin/secret123",
        json=payload
    )

    assert response.status_code == 422