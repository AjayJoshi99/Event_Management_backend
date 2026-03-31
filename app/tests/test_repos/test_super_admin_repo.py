import pytest
from fastapi import Response, HTTPException
from types import SimpleNamespace

from app.repositories.super_admin_repo import SuperAdminRepo
from app.tests.test_repos.db_connection_for_test import db
from app.core.security import verify_password


@pytest.mark.asyncio
async def test_register_user_repo(db):
    repo = SuperAdminRepo(db)
    user_data = SimpleNamespace(
        user_name="newuser",
        email="new@test.com",
        password="123456",
        created_at="2026-03-30"
    )
    
    result = await repo.register_admin(user_data)
    assert "User registered" in result["message"]

    user = await db["user_details"].find_one({"username": "newuser"})
    assert user is not None
    assert user["email"] == "new@test.com"
    assert verify_password("123456", user["password"])
