import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from app.middleware.route_log_middleware import log_requests_middleware


def create_test_app():
    app = FastAPI()

    app.middleware("http")(log_requests_middleware)

    @app.get("/test")
    async def test_route():
        return {"message": "ok"}

    return app


@patch("app.repositories.request_logging_repo.get_db")
def test_log_requests_middleware_success(mock_get_db):

    mock_collection = AsyncMock()
    mock_db = {"request_logs": mock_collection}
    mock_get_db.return_value = mock_db

    app = create_test_app()
    client = TestClient(app)

    response = client.get("/test")

    assert response.status_code == 200
    assert response.json() == {"message": "ok"}

    assert mock_collection.insert_one.called

    inserted_data = mock_collection.insert_one.call_args[0][0] 

    assert inserted_data["Endpoint"] == "/test"
    assert inserted_data["Method"] == "GET"
    assert inserted_data["Status_code"] == 200
    assert "response_time_ms" in inserted_data
    assert "Timestamp" in inserted_data



@patch("app.repositories.request_logging_repo.get_db")
def test_log_requests_multiple_calls(mock_get_db):

    mock_collection = AsyncMock()
    mock_db = {"request_logs": mock_collection}
    mock_get_db.return_value = mock_db

    app = create_test_app()
    client = TestClient(app)

    for _ in range(3):
        client.get("/test")

    assert mock_collection.insert_one.call_count == 3