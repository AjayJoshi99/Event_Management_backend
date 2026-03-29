import pytest
from unittest.mock import AsyncMock, patch
from fastapi import HTTPException

from app.services.admin_services import AdminServices


@pytest.mark.asyncio
@patch("app.services.admin_services.add_event_to_list")
@patch("app.services.admin_services.add_event")
async def test_add_event_success(mock_add_event, mock_add_event_to_list):

    service = AdminServices(db=None)
    service.repo = AsyncMock()

    event_data = {"name": "test event"}
    user_id = "123"

    service.repo.check_event_exists.return_value = False
    service.repo.add_event_repo.return_value = {"_id": "1", "name": "test event"}

    result = await service.add_event_service(event_data, user_id)

    assert result["_id"] == "1"

    service.repo.check_event_exists.assert_called_once_with(event_data)
    service.repo.add_event_repo.assert_called_once_with(event_data, user_id)

    mock_add_event_to_list.assert_called_once_with("1")
    mock_add_event.assert_called_once_with("event:1", result)


@pytest.mark.asyncio
async def test_add_event_already_exists():

    service = AdminServices(db=None)
    service.repo = AsyncMock()

    service.repo.check_event_exists.return_value = True

    with pytest.raises(HTTPException) as exec:
        await service.add_event_service({}, "123")

    assert exec.value.status_code == 403
    service.repo.add_event_repo.assert_not_called()


@pytest.mark.asyncio
async def test_get_event_by_id():

    service = AdminServices(db=None)
    service.repo = AsyncMock()

    service.repo.get_event_by_id_repo.return_value = {"_id": "1"}

    result = await service.get_event_by_id_service("1", "123")

    assert result["_id"] == "1"
    service.repo.get_event_by_id_repo.assert_called_once_with("1", "123")


@pytest.mark.asyncio
async def test_get_all_events():

    service = AdminServices(db=None)
    service.repo = AsyncMock()

    service.repo.get_all_events_repo.return_value = [{"_id": "1"}]

    result = await service.get_all_event_service("123")

    assert len(result) == 1
    service.repo.get_all_events_repo.assert_called_once_with("123")


@pytest.mark.asyncio
@patch("app.services.admin_services.update_event")
async def test_update_event(mock_update_event):

    service = AdminServices(db=None)
    service.repo = AsyncMock()

    service.repo.get_event_by_id_repo.return_value = {"_id": "1"}
    service.repo.upadte_event_by_id_repo.return_value = {"_id": "1", "name": "updated"}

    result = await service.update_event_by_id_service({}, "1", "123")

    assert result["name"] == "updated"

    mock_update_event.assert_called_once_with("event:1", result)


@pytest.mark.asyncio
@patch("app.services.admin_services.create_event_list")
@patch("app.services.admin_services.delete_event_list")
@patch("app.services.admin_services.get_event_list")
@patch("app.services.admin_services.delete_event")
async def test_delete_event(
    mock_delete_event,
    mock_get_event_list,
    mock_delete_event_list,
    mock_create_event_list
):

    service = AdminServices(db=None)
    service.repo = AsyncMock()

    service.repo.get_event_by_id_repo.return_value = {"_id": "1"}
    service.repo.delete_event_by_id_repo.return_value = {"message": "deleted"}

    mock_get_event_list.return_value = ["1", "2", "3"]

    result = await service.delete_event_by_id("1", "123")

    assert result["message"] == "deleted"

    mock_delete_event.assert_called_once_with("event:1")
    mock_delete_event_list.assert_called_once()
    mock_create_event_list.assert_called_once_with(["2", "3"])