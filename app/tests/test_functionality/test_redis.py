import pytest
from unittest.mock import AsyncMock, patch

from app.services.user_services import UserServices
from app.utils.redis_helper import store_email_token


# cache hit test case
@pytest.mark.asyncio
@patch("app.services.user_services.get_event")
@patch("app.services.user_services.get_event_list")
async def test_get_all_events_cache_hit(mock_get_event_list, mock_get_event):

    service = UserServices(db=None)
    service.repo = AsyncMock()

    mock_get_event_list.return_value = ["1"]

    mock_get_event.return_value = {
        "Title": "Event1",
        "Date": "2026-01-01",
        "Location": "Ahd"
    }

    result = await service.get_all_events_services()

    assert result["Current_Active_events" ][0]["Title"] == "Event1"
    assert result["Current_Active_events" ][0]["Date"] == "2026-01-01"
    service.repo.get_all_events_repo.assert_not_called()


# cache miss test case
@pytest.mark.asyncio
@patch("app.services.user_services.store_events_in_cache")
@patch("app.services.user_services.get_event_list")
async def test_get_all_events_cache_miss(mock_get_event_list, mock_store_cache):

    service = UserServices(db=None)
    service.repo = AsyncMock()

    mock_get_event_list.return_value = []

    service.repo.get_all_events_repo.return_value = {
        "Current_Active_events": [{"Event_Id": "1"}]
    }

    await service.get_all_events_services()

    service.repo.get_all_events_repo.assert_called_once()
    mock_store_cache.assert_called_once()


# cahce hit for event details test case
@pytest.mark.asyncio
@patch("app.services.user_services.get_event")
async def test_get_event_by_id_cache_hit(mock_get_event):

    service = UserServices(db=None)
    service.repo = AsyncMock()

    mock_get_event.return_value = {"title": "Event1"}

    result = await service.get_event_by_id_service("1")

    assert result == {"title": "Event1"}
    service.repo.get_event_by_id_repo.assert_not_called()


# cache miss for event details test case
@pytest.mark.asyncio
@patch("app.services.user_services.add_event")
@patch("app.services.user_services.get_event")
async def test_get_event_by_id_cache_miss(mock_get_event, mock_add_event):

    service = UserServices(db=None)
    service.repo = AsyncMock()

    mock_get_event.return_value = None
    service.repo.get_event_by_id_repo.return_value = {"title": "Event1"}

    await service.get_event_by_id_service("1")

    service.repo.get_event_by_id_repo.assert_called_once()
    mock_add_event.assert_called_once()


# sending verification token in email test case
@patch("app.utils.redis_helper.redis_server")
def test_store_email_token(mock_redis):

    store_email_token("token123", "test@mail.com")

    mock_redis.set.assert_called_once_with("token123", "test@mail.com")
    mock_redis.expire.assert_called_once_with("token123", 120)