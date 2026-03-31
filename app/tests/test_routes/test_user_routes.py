from unittest.mock import patch
from fastapi.testclient import TestClient
from fastapi import HTTPException
from datetime import datetime

from app.main import create_app
from app.dependencies.dependencies import get_current_user

user_id = "507f1f77bcf86cd799439012"
event_id = "507f1f77bcf86cd799439013"

def override_get_current_user_user():
    return {"user_id": user_id, "role": "User"}


app = create_app(testing=True)

client = TestClient(app)


@patch("app.services.user_services.UserServices.get_all_events_services")
def test_get_all_events_user(get_all_events_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_user
    date_str = datetime.now().isoformat()
    get_all_events_service_mock.return_value = {
        "Events": [
            {
                "Event_id": event_id,
                "Title": "Test Event",
                "Location": "Test Location",
                "Date": date_str
            }
        ]
    }

    response = client.get("/app/api/v1/bookings/")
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

@patch("app.services.user_services.UserServices.get_all_booked_event_service")
def test_get_all_booked_events_user(get_all_booked_event_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_user
    date_str = datetime.now().isoformat()
    get_all_booked_event_service_mock.return_value = {
        "Events": [
            {
                "Event_id": event_id,
                "Title": "Test Event",
                "Location": "Test Location",
                "Date": date_str
            }
        ]
    }

    response = client.get("/app/api/v1/bookings/me")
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


@patch("app.services.user_services.UserServices.get_event_by_id_service")
def test_get_event_by_id_user(get_event_by_id_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_user
    date_str = datetime.now().isoformat()
    get_event_by_id_service_mock.return_value = {
        "Title": "Test Event",
        "Location": "Test Location",
        "Date": date_str
    }

    response = client.get(f"/app/api/v1/bookings/{event_id}")
    assert response.status_code == 200
    assert response.json() == {
        "Title": "Test Event",
        "Location": "Test Location",
        "Date": date_str
    }

@patch("app.services.user_services.UserServices.get_event_by_id_service")
def test_get_event_by_id_user_not_found(get_event_by_id_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_user
    get_event_by_id_service_mock.side_effect = HTTPException(status_code=404, detail="Event not found")

    response = client.get(f"/app/api/v1/bookings/{event_id}")
    assert response.status_code == 404
    assert response.json() == {"detail": "Event not found"}


@patch("app.services.user_services.UserServices.create_event_service")
def test_create_event_booking_user(create_event_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_user
    date_str = datetime.now().isoformat()

    create_event_service_mock.return_value = {"message": "Booking successful", "booking_details": {
        "_id": event_id,
        "user_id": user_id,
        "event_id": event_id,
        "status": "success",
        "created_at": date_str
    }}

    response = client.post("/app/api/v1/bookings/", json={"event_id": event_id})
    assert response.status_code == 200
    assert response.json() == {"message": "Booking successful", "booking_details": {
        "_id": event_id,
        "user_id": user_id,
        "event_id": event_id,
        "status": "success",
        "created_at": date_str
    }}


@patch("app.services.user_services.UserServices.create_event_service")
def test_create_event_booking_user_already_booked(create_event_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_user
    create_event_service_mock.side_effect = HTTPException(status_code=400, detail="You have already booked a slot for this event.")

    response = client.post("/app/api/v1/bookings/", json={"event_id": event_id})
    assert response.status_code == 400
    assert response.json() == {"detail": "You have already booked a slot for this event."}


@patch("app.services.user_services.UserServices.create_event_service")
def test_create_event_booking_user_event_not_found(create_event_service_mock):
    app.dependency_overrides[get_current_user] = override_get_current_user_user
    create_event_service_mock.side_effect = HTTPException(status_code=403, detail="Event does not exist")
    response = client.post("/app/api/v1/bookings/", json={"event_id": event_id})
    assert response.status_code == 403
    assert response.json() == {"detail": "Event does not exist"}