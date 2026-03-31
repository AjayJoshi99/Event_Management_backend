import pytest
from types import SimpleNamespace
from fastapi import HTTPException
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.super_admin_services import SuperAdminServices

@pytest.mark.asyncio
@patch("app.services.auth_service.send_mail")
async def test_super_admin_failure(mock_send_mail):

    service = SuperAdminServices(db=None)
    service.repo = AsyncMock()
    service.auth_repo = AsyncMock()

    service.auth_repo.check_user.return_value = False
    service.repo.register_admin.side_effect = HTTPException(status_code=401, detail="Invalid user")

    admin_data = SimpleNamespace(
                        email="test@example.com",
                        password="password123"
                    )
    user_name = "ajay"
    with pytest.raises(HTTPException) as exce: 
        await service.add_admin_services(admin_data, user_name)

    service.auth_repo.check_user.assert_called_once()


@pytest.mark.asyncio
@patch("app.services.auth_service.send_mail")
async def test_super_admin_success(mock_send_mail):

    service = SuperAdminServices(db=None)
    service.repo = AsyncMock()
    service.auth_repo = AsyncMock()

    service.auth_repo.check_user.return_value = False
    service.repo.register_admin.return_value = {"message": "Admin registered"}

    admin_data = SimpleNamespace(
                        email="test@example.com",
                        password="password123"
                    )
    user_name = "ajay"
    result = await service.add_admin_services(admin_data, user_name)
    assert result["message"] == "Admin registered"

    service.auth_repo.check_user.assert_called_once()
    service.repo.register_admin.assert_called_once()
