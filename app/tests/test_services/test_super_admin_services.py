import pytest
from types import SimpleNamespace
from fastapi import HTTPException
from unittest.mock import AsyncMock, patch

from app.services.super_admin_services import SuperAdminServices


@pytest.mark.asyncio
@patch("app.services.super_admin_services.settings")
@patch("app.services.super_admin_services.send_mail")
async def test_add_admin_success(mock_send_mail, mock_settings):

    service = SuperAdminServices(db=None)
    service.repo = AsyncMock()
    service.auth_repo = AsyncMock()

    service.auth_repo.check_user.return_value = False
    service.repo.register_admin.return_value = {"message": "Admin created"}

    admin_data = SimpleNamespace(email="admin@test.com")

    mock_settings.SUPER_ADMIN_USERNAME = "admin"
    mock_settings.SUPER_ADMIN_PASSWORD = "secret"

    result = await service.add_admin_services(admin_data, "admin", "secret")

    assert result["message"] == "Admin created"
    service.auth_repo.check_user.assert_called_once()
    service.repo.register_admin.assert_called_once()
    mock_send_mail.delay.assert_called_once_with(admin_data.email)


@pytest.mark.asyncio
@patch("app.services.super_admin_services.settings")
async def test_add_admin_invalid_credentials(mock_settings):

    service = SuperAdminServices(db=None)

    admin_data = SimpleNamespace(email="admin@test.com")

    mock_settings.SUPER_ADMIN_USERNAME = "admin"
    mock_settings.SUPER_ADMIN_PASSWORD = "secret"

    with pytest.raises(HTTPException) as exc:
        await service.add_admin_services(admin_data, "wrong", "wrong")

    assert exc.value.status_code == 403
    assert exc.value.detail == "Invalid super admin credentials"


@pytest.mark.asyncio
@patch("app.services.super_admin_services.settings")
async def test_add_admin_user_exists(mock_settings):

    service = SuperAdminServices(db=None)
    service.repo = AsyncMock()
    service.auth_repo = AsyncMock()

    service.auth_repo.check_user.return_value = True

    admin_data = SimpleNamespace(email="admin@test.com")

    mock_settings.SUPER_ADMIN_USERNAME = "admin"
    mock_settings.SUPER_ADMIN_PASSWORD = "secret"

    with pytest.raises(HTTPException) as exc:
        await service.add_admin_services(admin_data, "admin", "secret")

    assert exc.value.status_code == 401
    assert exc.value.detail == "User already exists"
    service.auth_repo.check_user.assert_called_once()
    service.repo.register_admin.assert_not_called()


@pytest.mark.asyncio
@patch("app.services.super_admin_services.settings")
@patch("app.services.super_admin_services.send_mail")
async def test_add_admin_send_mail_failure(mock_send_mail, mock_settings):

    service = SuperAdminServices(db=None)
    service.repo = AsyncMock()
    service.auth_repo = AsyncMock()

    service.auth_repo.check_user.return_value = False
    service.repo.register_admin.return_value = {"message": "Admin created"}

    mock_send_mail.delay.side_effect = Exception("Mail failed")

    admin_data = SimpleNamespace(email="admin@test.com")

    mock_settings.SUPER_ADMIN_USERNAME = "admin"
    mock_settings.SUPER_ADMIN_PASSWORD = "secret"

    with pytest.raises(Exception) as exc:
        await service.add_admin_services(admin_data, "admin", "secret")

    assert str(exc.value) == "Mail failed"
    service.auth_repo.check_user.assert_called_once()
    service.repo.register_admin.assert_called_once()
    mock_send_mail.delay.assert_called_once_with(admin_data.email)


@pytest.mark.asyncio
@patch("app.services.super_admin_services.settings")
@patch("app.services.super_admin_services.send_mail")
async def test_add_admin_register_called(mock_send_mail, mock_settings):

    service = SuperAdminServices(db=None)
    service.repo = AsyncMock()
    service.auth_repo = AsyncMock()

    service.auth_repo.check_user.return_value = False
    service.repo.register_admin.return_value = {"ok": True}

    admin_data = SimpleNamespace(email="admin@test.com")

    mock_settings.SUPER_ADMIN_USERNAME = "admin"
    mock_settings.SUPER_ADMIN_PASSWORD = "secret"

    await service.add_admin_services(admin_data, "admin", "secret")

    service.repo.register_admin.assert_called_once_with(admin_data)