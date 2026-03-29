import pytest
from types import SimpleNamespace
from fastapi import HTTPException
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.auth_service import AuthService


@pytest.mark.asyncio
@patch("app.services.auth_service.send_mail")
async def test_register_user_success(mock_send_mail):

    service = AuthService(db=None)
    service.repo = AsyncMock()


    service.repo.check_user.return_value = False
    service.repo.register_user_repo.return_value = {"message": "User registered"}

    user_data = SimpleNamespace(
                        email="test@test.com",
                        user_name="test",
                        password="pass",
                        created_at="now"
                    )

    result = await service.register_user(user_data)

    assert result["message"] == "User registered"
    service.repo.check_user.assert_called_once()
    service.repo.register_user_repo.assert_called_once()
    mock_send_mail.delay.assert_called_once_with(user_data.email)


@pytest.mark.asyncio
@patch("app.services.auth_service.send_mail")
async def test_register_user_exists(mock_send_mail):

    service = AuthService(db=None)
    service.repo = AsyncMock()

    service.repo.check_user.return_value = True

    user_data = SimpleNamespace(
            email="test@test.com",
            user_name="test",
            password="pass",
            created_at="now"
        )
    mock_send_mail.delay.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        await service.register_user(user_data)

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "User already exists"

    service.repo.check_user.assert_called_once()
    service.repo.register_user_repo.assert_not_called()
    mock_send_mail.delay.assert_not_called()


@pytest.mark.asyncio
@patch("app.services.auth_service.send_mail")
async def test_register_user_send_mail_failure(mock_send_mail):
    
    service = AuthService(db=None)
    service.repo = AsyncMock()

    service.repo.check_user.return_value = False
    mock_send_mail.delay.side_effect = Exception("Email service failure")

    user_data = SimpleNamespace(
            email="test@test.com",
            user_name="test",
            password="pass",
            created_at="now"
        )   
    with pytest.raises(Exception) as exce:
        await service.register_user(user_data)

    assert str(exce.value) == "Email service failure"
    service.repo.check_user.assert_called_once()
    service.repo.register_user_repo.assert_not_called()
    mock_send_mail.delay.assert_called_once_with(user_data.email)


@pytest.mark.asyncio
@patch("app.services.auth_service.check_email_token")
async def test_verify_user_success(mock_check_email_token):
    service = AuthService(db=None)
    service.repo = AsyncMock()

    mock_check_email_token.return_value = True
    service.repo.verify_user_repo.return_value = {"message": "Email verified successfully"}

    assert await service.verify_user_service("valid_token") == {"message": "Email verified successfully"}

    mock_check_email_token.assert_called_once_with("valid_token")
    service.repo.verify_user_repo.assert_called_once_with(True)


@pytest.mark.asyncio
@patch("app.services.auth_service.check_email_token")
async def test_verify_user_token_expired(mock_check_email_token):
    service = AuthService(db=None)
    service.repo = AsyncMock()

    mock_check_email_token.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        await service.verify_user_service("expired_token")

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Token is expired"

    mock_check_email_token.assert_called_once_with("expired_token")
    service.repo.verify_user_repo.assert_not_called()


@pytest.mark.asyncio
async def test_login_user_success():
    service = AuthService(db=None)
    service.repo = AsyncMock()

    service.repo.login_repo.return_value = {"message": "Login successful"}

    assert await service.login_service("Response object", "valid_token") == {"message": "Login successful"}

    service.repo.login_repo.assert_called_once_with("Response object", "valid_token")


@pytest.mark.asyncio
async def test_login_user_failure():
    service = AuthService(db=None)
    service.repo = AsyncMock()

    service.repo.login_repo.side_effect = HTTPException(status_code=401, detail="Invalid username or password")

    with pytest.raises(HTTPException) as exec:
        await service.login_service("Response object", "invalid_token")

    assert exec.value.status_code == 401
    assert exec.value.detail == "Invalid username or password"

    service.repo.login_repo.assert_called_once_with("Response object", "invalid_token")


@pytest.mark.asyncio
@patch("app.services.auth_service.decode_refresh_token")
@patch("app.services.auth_service.create_access_token")
@patch("app.services.auth_service.create_refresh_token")
async def test_refresh_token(mock_create_refresh_token, mock_create_access_token, mock_decode_refresh_token):
    service = AuthService(db=None)

    mock_decode_refresh_token.return_value = {"user_id": "123"}
    mock_create_access_token.return_value = "new_access_token"
    mock_create_refresh_token.return_value = "new_refresh_token"

    response = MagicMock()
    result = service.refresh_token_service("valid_refresh_token", response)

    assert result == {
        "access_token": "new_access_token",
        "refresh_token": "new_refresh_token",
        "token_type": "bearer"
    }
    mock_decode_refresh_token.assert_called_once_with("valid_refresh_token")
    mock_create_access_token.assert_called_once_with({"user_id": "123"})
    mock_create_refresh_token.assert_called_once_with({"user_id": "123"})


