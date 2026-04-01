import pytest
from types import SimpleNamespace

from app.repositories.super_admin_repo import SuperAdminRepo
from app.tests.test_repos.db_connection_for_test import db
from app.core.security import verify_password


@pytest.mark.asyncio
async def test_register_admin_success(db):
    repo = SuperAdminRepo(db)

    user_data = SimpleNamespace(
        user_name="admin1",
        email="admin1@test.com",
        password="123456",
        created_at="2026-03-30"
    )

    result = await repo.register_admin(user_data)

    assert "User registered with id" in result["message"]

    user = await db["user_details"].find_one({"username": "admin1"})
    assert user is not None
    assert user["email"] == "admin1@test.com"
    assert user["role"] == "Admin"
    assert user["verified"] == 0
    assert verify_password("123456", user["password"])


@pytest.mark.asyncio
async def test_register_admin_role(db):
    repo = SuperAdminRepo(db)

    user_data = SimpleNamespace(
        user_name="admin2",
        email="admin2@test.com",
        password="123456",
        created_at="2026-03-30"
    )

    await repo.register_admin(user_data)

    user = await db["user_details"].find_one({"username": "admin2"})
    assert user["role"] == "Admin"


@pytest.mark.asyncio
async def test_register_admin_password_hashed(db):
    repo = SuperAdminRepo(db)

    user_data = SimpleNamespace(
        user_name="admin3",
        email="admin3@test.com",
        password="plainpass",
        created_at="2026-03-30"
    )

    await repo.register_admin(user_data)

    user = await db["user_details"].find_one({"username": "admin3"})
    assert user["password"] != "plainpass"
    assert verify_password("plainpass", user["password"])


@pytest.mark.asyncio
async def test_register_admin_fields(db):
    repo = SuperAdminRepo(db)

    user_data = SimpleNamespace(
        user_name="admin6",
        email="admin6@test.com",
        password="123456",
        created_at="2026-03-30"
    )

    await repo.register_admin(user_data)

    user = await db["user_details"].find_one({"username": "admin6"})

    assert "username" in user
    assert "email" in user
