import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException

from app.services.user_services import UserServices


import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException

from app.services.user_services import UserServices


@pytest.mark.asyncio
@patch("app.services.user_services.send_notification_mail")
@patch("app.services.user_services.client")
async def test_create_event_success(mock_client, mock_mail):

    service = UserServices(db=None)
    service.repo = AsyncMock()

    service.repo.check_event_availablity = AsyncMock(return_value=True)
    service.repo.create_event_repo = AsyncMock(
        return_value={"booking_details": "details"}
    )

    session = MagicMock()
    mock_client.start_session.return_value.__aenter__ = AsyncMock(return_value=session)
    mock_client.start_session.return_value.__aexit__ = AsyncMock(return_value=None)
    session.start_transaction.return_value.__aenter__ = AsyncMock(return_value=None)
    session.start_transaction.return_value.__aexit__ = AsyncMock(return_value=None)

    user = {"user_id": "123", "email": "test@test.com"}

    result = await service.create_event_service("event1", user)

    assert result["booking_details"] == "details"
    service.repo.check_event_availablity.assert_called_once_with("event1")
    service.repo.create_event_repo.assert_called_once()
    mock_mail.delay.assert_called_once_with("test@test.com", "details")


@pytest.mark.asyncio
@patch("app.services.user_services.client")
async def test_create_event_failure(mock_client):

    service = UserServices(db=None)
    service.repo = AsyncMock()

    service.repo.check_event_availablity = AsyncMock(return_value=False)

    session = MagicMock()
    mock_client.start_session.return_value.__aenter__ = AsyncMock(return_value=session)
    mock_client.start_session.return_value.__aexit__ = AsyncMock(return_value=None)
    session.start_transaction.return_value.__aenter__ = AsyncMock(return_value=None)
    session.start_transaction.return_value.__aexit__ = AsyncMock(return_value=None)

    user = {"user_id": "123", "email": "x"}

    with pytest.raises(HTTPException) as exc:
        await service.create_event_service("event1", user)

    assert exc.value.status_code == 403
    service.repo.create_event_repo.assert_not_called()


@pytest.mark.asyncio
@patch("app.services.user_services.get_event")
@patch("app.services.user_services.get_event_list")
async def test_get_all_events_cache_hit(mock_get_list, mock_get_event):

    service = UserServices(db=None)

    mock_get_list.return_value = ["1"]

    mock_get_event.return_value = {
        "title": "Event1",
        "date": "today",
        "location": "A"
    }

    result = await service.get_all_events_services()

    assert len(result["Current_Active_events"]) == 1


@pytest.mark.asyncio
@patch("app.services.user_services.store_events_in_cache")
@patch("app.services.user_services.get_event_list")
async def test_get_all_events_cache_miss(mock_get_list, mock_store_cache):

    service = UserServices(db=None)
    service.repo = AsyncMock()

    mock_get_list.return_value = []

    service.repo.get_all_events_repo.return_value = {
        "Current_Active_events": [{"_id": "1"}]
    }

    result = await service.get_all_events_services()

    assert len(result["Current_Active_events"]) == 1

    mock_store_cache.assert_called_once()


@pytest.mark.asyncio
@patch("app.services.user_services.get_event")
async def test_get_event_by_id_cache_hit(mock_get_event):

    service = UserServices(db=None)

    mock_get_event.return_value = {"_id": "1"}

    result = await service.get_event_by_id_service("1")

    assert result["_id"] == "1"


@pytest.mark.asyncio
@patch("app.services.user_services.add_event")
@patch("app.services.user_services.get_event")
async def test_get_event_by_id_cache_miss(mock_get_event, mock_add_event):

    service = UserServices(db=None)
    service.repo = AsyncMock()

    mock_get_event.return_value = None
    service.repo.get_event_by_id_repo.return_value = {"_id": "1"}

    result = await service.get_event_by_id_service("1")

    assert result["_id"] == "1"

    mock_add_event.assert_called_once()


# ============================================
# ✅ GET ALL BOOKED EVENTS
# ============================================
@pytest.mark.asyncio
async def test_get_all_booked_events_success():

    service = UserServices(db=None)
    service.repo = AsyncMock()

    service.repo.get_all_booked_events_repo.return_value = [{"_id": "1"}]

    result = await service.get_all_booked_event_service("123")

    assert len(result) == 1


@pytest.mark.asyncio
async def test_get_all_booked_events_failure():

    service = UserServices(db=None)
    service.repo = AsyncMock()

    service.repo.get_all_booked_events_repo.side_effect = Exception("DB error")

    with pytest.raises(Exception) as exc:
        await service.get_all_booked_event_service("123")

    assert str(exc.value) == "DB error"