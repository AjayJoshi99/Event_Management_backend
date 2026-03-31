from unittest.mock import AsyncMock, AsyncMock, patch
import pytest

from app.utils.sendmail import send_mail, send_notification_mail, _send_email, _send_notification_email


@patch("app.utils.sendmail._send_email")
def test_send_mail_task(mock_send_email):

    send_mail("ajay.joshi@armakuni.com")

    mock_send_email.assert_called_once_with("ajay.joshi@armakuni.com")


@pytest.mark.asyncio
@patch("app.utils.sendmail.FastMail")
@patch("app.utils.sendmail.store_email_token")
@patch("app.utils.sendmail.create_verification_token")
async def test_send_email(mock_token, mock_store, mock_fastmail):

    mock_token.return_value = "token123"

    mock_fastmail_instance = AsyncMock()
    mock_fastmail.return_value = mock_fastmail_instance

    result = await _send_email("ajay.joshi@armakuni.com")

    mock_fastmail_instance.send_message.assert_called_once()
    mock_store.assert_called_once_with("token123", "ajay.joshi@armakuni.com")

    assert result["message"] == "Email has been sent"


@pytest.mark.asyncio
@patch("app.utils.sendmail.FastMail")
async def test_notification_email_success(mock_fastmail):

    mock_fastmail_instance = AsyncMock()
    mock_fastmail.return_value = mock_fastmail_instance

    data = {"event_id": "1", "user_id": "b1", "_id": "booking123"}

    result = await _send_notification_email("ajay.joshi@armakuni.com", data)

    mock_fastmail_instance.send_message.assert_called_once()
    assert result["message"] == "Email has been sent"


@pytest.mark.asyncio
@patch("app.utils.sendmail.FastMail")
async def test_notification_email_no_booking_id(mock_fastmail):

    mock_fastmail_instance = AsyncMock()
    mock_fastmail.return_value = mock_fastmail_instance

    data = {"event_id": "1", "user_id": "b1"}

    with pytest.raises(Exception):
        await _send_notification_email("ajay.joshi@armakuni.com", data)

    mock_fastmail_instance.send_message.assert_not_called()


