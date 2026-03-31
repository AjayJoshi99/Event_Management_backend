from unittest.mock import patch
from fastapi.testclient import TestClient
from fastapi import HTTPException
from datetime import datetime

from app.main import create_app
from app.dependencies.dependencies import get_current_user


admin_id = "507f1f77bcf86cd799439011"
user_id = "507f1f77bcf86cd799439012"
event_id = "507f1f77bcf86cd799439013"

app = create_app(testing=True)

def override_get_current_user_admin():
    return {"user_id": admin_id, "role": "Admin"}


def override_get_current_user_user():
    return {"user_id": user_id, "role": "User"}


client = TestClient(app)


@patch("app.services.admin_services.AdminServices.get_all_event_service")
def test_get_all_events_admin(get_all_event_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_admin
    date_str = datetime.now().isoformat()
    get_all_event_service_mock.return_value = {
        "Events": [
            {
                "Event_id": event_id,
                "Title": "Test Event",
                "Location": "Test Location",
                "Date": date_str
            }
        ]
    }

    response = client.get("/app/api/v1/events/")
    assert response.status_code == 200
    assert response.json() == {
        "Events": [
            {
                "Event_id": event_id,
                "Title": "Test Event",
                "Location": "Test Location",
                "Date": date_str
            }
        ]
    }
    get_all_event_service_mock.assert_called_once()  


@patch("app.services.admin_services.AdminServices.get_all_event_service")
def test_get_all_events_user(get_all_event_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_user
    response = client.get("/app/api/v1/events/")
    assert response.status_code == 403
    assert response.json() == {"detail": "You do not have the required permissions"}
    get_all_event_service_mock.assert_not_called()


@patch("app.services.admin_services.AdminServices.add_event_service")
def test_add_event_admin(add_event_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_admin
    date_str = datetime.now().isoformat()
    add_event_service_mock.return_value = {
        "title": "Test Event",
        "date": date_str,
        "location": "Test Location",
        "total_slots": 100,
        "available_slots": 100,
        "created_by": admin_id,
        "created_at": date_str,
        "updated_at": date_str,
        "_id": event_id
    }

    response = client.post("/app/api/v1/events/", json={
        "title": "Test Event",
        "date": date_str,
        "location": "Test Location",
        "total_slots": 100
    })
    assert response.status_code == 200
    assert response.json() == {
        "title": "Test Event",
        "date": date_str,
        "location": "Test Location",
        "total_slots": 100,
        "available_slots": 100,
        "created_by": admin_id,
        "created_at": date_str,
        "updated_at": date_str,
        "_id": event_id
    }
    add_event_service_mock.assert_called_once()

@patch("app.services.admin_services.AdminServices.add_event_service")
def test_add_event_user(add_event_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_user
    date_str = datetime.now().isoformat()
    response = client.post("/app/api/v1/events/", json={
        "title": "Test Event",
        "date": date_str,
        "location": "Test Location",
        "total_slots": 100
    })
    assert response.status_code == 403
    assert response.json() == {"detail": "You do not have the required permissions"}
    add_event_service_mock.assert_not_called()


@patch("app.services.admin_services.AdminServices.add_event_service")
def test_add_event_invalid_data(add_event_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_admin
    response = client.post("/app/api/v1/events/", json={
        "title": "Test Event",
        "date": "invalid-date",
        "location": "Test Location",
        "total_slots": 100
    })
    assert response.status_code == 422  
    add_event_service_mock.assert_not_called() 


@patch("app.services.admin_services.AdminServices.add_event_service")
def test_add_event_duplicate_event(add_event_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_admin
    date_str = datetime.now().isoformat()
    add_event_service_mock.side_effect = HTTPException(status_code=403, detail="Event with same and location avaiable")

    response = client.post("/app/api/v1/events/", json={
        "title": "Test Event",
        "date": date_str,
        "location": "Test Location",
        "total_slots": 100
    })

    assert response.status_code == 403
    assert response.json() == {"detail": "Event with same and location avaiable"}
    add_event_service_mock.assert_called_once()


@patch("app.services.admin_services.AdminServices.get_event_by_id_service")
def test_get_event_by_id_admin(get_event_by_id_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_admin
    date_str = datetime.now().isoformat()
    get_event_by_id_service_mock.return_value = {
        "Title": "Test Event",
        "Location": "Test Location",
        "Date": date_str
    }

    response = client.get(f"/app/api/v1/events/{event_id}")
    assert response.status_code == 200
    assert response.json() == {
        "Title": "Test Event",
        "Location": "Test Location",
        "Date": date_str
    }
    get_event_by_id_service_mock.assert_called_once()


@patch("app.services.admin_services.AdminServices.get_event_by_id_service")
def test_get_event_by_id_user(get_event_by_id_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_user
    response = client.get(f"/app/api/v1/events/{event_id}")
    assert response.status_code == 403
    assert response.json() == {"detail": "You do not have the required permissions"}
    get_event_by_id_service_mock.assert_not_called()


@patch("app.services.admin_services.AdminServices.get_event_by_id_service")
def test_get_event_by_id_not_found(get_event_by_id_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_admin
    get_event_by_id_service_mock.side_effect = HTTPException(status_code=404, detail="Event not found")

    response = client.get(f"/app/api/v1/events/{event_id}")
    assert response.status_code == 404
    assert response.json() == {"detail": "Event not found"}
    get_event_by_id_service_mock.assert_called_once()


@patch("app.services.admin_services.AdminServices.update_event_by_id_service")
def test_update_event_by_id_admin(update_event_by_id_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_admin
    date_str = datetime.now().isoformat()
    update_event_by_id_service_mock.return_value = {
        "title": "Updated Test Event",
        "date": date_str,
        "location": "Updated Test Location",
        "total_slots": 150,
        "updated_at": date_str,
        "_id": event_id
    }

    response = client.put(f"/app/api/v1/events/{event_id}", json={
        "title": "Updated Test Event",
        "date": date_str,
        "location": "Updated Test Location",
        "total_slots": 150
    })
    assert response.status_code == 200
    assert response.json() == {
        "title": "Updated Test Event",
        "date": date_str,
        "location": "Updated Test Location",
        "total_slots": 150,
        "updated_at": date_str,
        "_id": event_id
    }
    update_event_by_id_service_mock.assert_called_once()

@patch("app.services.admin_services.AdminServices.delete_event_by_id")
def test_delete_event_by_id_admin(delete_event_by_id_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_admin
    delete_event_by_id_service_mock.return_value = {"message": "Event deleted successfully"}

    response = client.delete(f"/app/api/v1/events/{event_id}")
    assert response.status_code == 200
    assert response.json() == {"message": "Event deleted successfully"}
    delete_event_by_id_service_mock.assert_called_once()


@patch("app.services.admin_services.AdminServices.delete_event_by_id")
def test_delete_event_by_id_user(delete_event_by_id_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_user
    response = client.delete(f"/app/api/v1/events/{event_id}")
    assert response.status_code == 403
    assert response.json() == {"detail": "You do not have the required permissions"}
    delete_event_by_id_service_mock.assert_not_called()
