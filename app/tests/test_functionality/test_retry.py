from unittest.mock import patch
from fastapi import HTTPException
import pytest

from app.utils.retry_decorator import retry

@pytest.mark.asyncio
@patch("app.utils.retry_decorator.store_notification_log_repo")
async def test_retry_success(mock_store_log):

    @retry()
    async def dummy(email, data):
        return "success"

    data = {"_id": "b1", "user_id": "u1"}

    result = await dummy("mail", data)

    assert result == "success"
    mock_store_log.assert_called_once()


@pytest.mark.asyncio
@patch("app.utils.retry_decorator.store_notification_log_repo")
async def test_retry_failure(mock_store_log):

    @retry(max_attempts=3, delay=0.1)
    async def dummy(email, data):
        raise HTTPException(status_code=500, detail="Failed to send")

    data = {"_id": "b1", "user_id": "u1", "event_id": "e1"}

    with pytest.raises(Exception):
        await dummy("mail", data)

    assert mock_store_log.call_count == 0


@pytest.mark.asyncio
@patch("app.utils.retry_decorator.store_notification_log_repo")
async def test_retry_success_in_second_attempt(mock_store_log):
    count = 0
    @retry(max_attempts=3, delay=0.1)
    async def dummy(email, data):
        nonlocal count
        count+=1
        if count < 2:
            raise HTTPException(status_code=500, detail="Failed to send")
        return "success"

    data = {"_id": "b1", "user_id": "u1"}

    result = await dummy("mail", data)

    assert mock_store_log.call_count == 1
    assert result == "success"