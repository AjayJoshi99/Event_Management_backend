import pytest
from types import SimpleNamespace
from bson import ObjectId
from fastapi import HTTPException
from datetime import datetime, timedelta

from app.repositories.admin_repo import AdminRepository
from app.tests.test_repos.db_connection_for_test import db


@pytest.mark.asyncio
async def test_check_event_exists_true(db):
    repo = AdminRepository(db)

    future_date = datetime.now() + timedelta(days=1)

    await db["events"].insert_one({
        "title": "Event1",
        "location": "Ahmedabad",
        "date": future_date
    })

    event_data = SimpleNamespace(title="Event1", location="Ahmedabad")

    result = await repo.check_event_exists(event_data)

    assert result == True


@pytest.mark.asyncio
async def test_check_event_exists_false(db):
    repo = AdminRepository(db)

    event_data = SimpleNamespace(title="NoEvent", location="Nowhere")

    result = await repo.check_event_exists(event_data)

    assert result == False


@pytest.mark.asyncio
async def test_add_event_repo(db):
    repo = AdminRepository(db)

    user_id = str(ObjectId())

    event_data = SimpleNamespace(
        title="New Event",
        date=datetime.now(),
        location="Ahmedabad",
        total_slots=50
    )

    result = await repo.add_event_repo(event_data, user_id)

    assert result["title"] == "New Event"

    event = await db["events"].find_one({"title": "New Event"})
    assert event is not None
    assert event["available_slots"] == 50
   

@pytest.mark.asyncio
async def test_get_event_by_id_success(db):
    repo = AdminRepository(db)

    user_id = ObjectId()

    event = {
        "title": "Event1",
        "location": "Ahmedabad",
        "date": datetime.now(),
        "created_by": user_id
    }

    inserted = await db["events"].insert_one(event)

    result = await repo.get_event_by_id_repo(str(inserted.inserted_id), str(user_id))

    assert result["Title"] == "Event1"


@pytest.mark.asyncio
async def test_get_event_by_id_not_found(db):
    repo = AdminRepository(db)

    with pytest.raises(HTTPException):
        await repo.get_event_by_id_repo(str(ObjectId()), str(ObjectId()))


@pytest.mark.asyncio
async def test_get_event_by_id_wrong_user(db):
    repo = AdminRepository(db)

    event = {
        "title": "Event1",
        "location": "Ahmedabad",
        "date": datetime.now(),
        "created_by": ObjectId()
    }

    inserted = await db["events"].insert_one(event)

    with pytest.raises(HTTPException):
        await repo.get_event_by_id_repo(str(inserted.inserted_id), str(ObjectId()))


@pytest.mark.asyncio
async def test_get_all_events_repo(db):
    repo = AdminRepository(db)

    user_id = ObjectId()

    await db["events"].insert_many([
        {
            "title": "Event1",
            "location": "Ahmedabad",
            "date": datetime.now(),
            "created_by": user_id
        },
        {
            "title": "Event2",
            "location": "Surat",
            "date": datetime.now(),
            "created_by": user_id
        }
    ])

    result = await repo.get_all_events_repo(str(user_id))

    assert len(result["Events"]) == 2


@pytest.mark.asyncio
async def test_delete_event_success(db):
    repo = AdminRepository(db)

    user_id = ObjectId()

    event = {
        "title": "DeleteMe",
        "location": "Ahmedabad",
        "date": datetime.now(),
        "created_by": user_id
    }

    inserted = await db["events"].insert_one(event)

    result = await repo.delete_event_by_id_repo(
        str(inserted.inserted_id),
        str(user_id)
    )

    assert result["message"] == "Event with id : {event_id} is deleted"

    deleted = await db["events"].find_one({"_id": inserted.inserted_id})
    assert deleted is None


@pytest.mark.asyncio
async def test_update_event_by_id_repo(db):
    repo = AdminRepository(db)

    user_id = ObjectId()

    event = {
        "title": "Old",
        "location": "Ahmedabad",
        "date": datetime.now(),
        "total_slots": 10,
        "created_by": user_id
    }

    inserted = await db["events"].insert_one(event)

    updated_data = SimpleNamespace(
        title="Updated",
        location="Surat",
        date=datetime.now(),
        total_slots=20
    )

    result = await repo.upadte_event_by_id_repo(
        updated_data,
        str(inserted.inserted_id),
        str(user_id)
    )

    assert result["title"] == "Updated"

    updated_event = await db["events"].find_one({"_id": inserted.inserted_id})
    assert updated_event["title"] == "Updated"


@pytest.mark.asyncio
async def test_delete_event_not_found(db):
    repo = AdminRepository(db)

    result = await repo.delete_event_by_id_repo(
        str(ObjectId()),
        str(ObjectId())
    )

    assert result["message"] == "No document matched with event id."