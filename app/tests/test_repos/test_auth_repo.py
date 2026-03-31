import pytest
from fastapi import Response, HTTPException
from types import SimpleNamespace

from app.repositories.auth_repo import AuthRepository
from app.tests.test_repos.db_connection_for_test import db
from app.core.security import get_hashed_password, verify_password


@pytest.mark.asyncio
async def test_check_user_exists_verified(db):
    repo = AuthRepository(db)

    await db["user_details"].insert_one({
        "username": "ajay",
        "email": "ajay@test.com",
        "verified": 1
    })

    user_data = SimpleNamespace(user_name="ajay", email="ajay@test.com", password="123456")
    result = await repo.check_user(user_data)
    assert result == True


@pytest.mark.asyncio
async def test_check_user_not_exists(db):
    repo = AuthRepository(db)
    user_data = SimpleNamespace(user_name="no_user", email="no@test.com", password="123456")
    result = await repo.check_user(user_data)
    assert result == False


@pytest.mark.asyncio
async def test_check_user_deletes_unverified(db):
    repo = AuthRepository(db)

    await db["user_details"].insert_one({
        "username": "temp",
        "email": "temp@test.com",
        "verified": 0
    })

    user_data = SimpleNamespace(user_name="temp", email="temp@test.com", password="123456")
    await repo.check_user(user_data)

    user = await db["user_details"].find_one({"username": "temp"})
    assert user == None


@pytest.mark.asyncio
async def test_register_user_repo(db):
    repo = AuthRepository(db)
    user_data = SimpleNamespace(
        user_name="newuser",
        email="new@test.com",
        password="123456",
        created_at="2026-03-30"
    )
    
    result = await repo.register_user_repo(user_data)
    assert "User registered" in result["message"]

    user = await db["user_details"].find_one({"username": "newuser"})
    assert user is not None
    assert user["email"] == "new@test.com"
    assert verify_password("123456", user["password"])


@pytest.mark.asyncio
async def test_verify_user_repo(db):
    repo = AuthRepository(db)

    await db["user_details"].insert_one({
        "username": "verifyme",
        "email": "verify@test.com",
        "verified": 0
    })

    result = await repo.verify_user_repo("verify@test.com")
    assert result["message"] == "Email verified successfully"

    user = await db["user_details"].find_one({"email": "verify@test.com"})
    assert user["verified"] == 1


@pytest.mark.asyncio
async def test_login_repo_success(db):
    repo = AuthRepository(db)
    response = Response()

    hashed_pass = get_hashed_password("123456")
    await db["user_details"].insert_one({
        "username": "loginUser",
        "email": "login@test.com",
        "password": hashed_pass,
        "role": "User",
        "verified": 1
    })

    user_data = SimpleNamespace(username="loginUser", email="login@test.com", password="123456")
    result = await repo.login_repo(response, user_data)

    assert "access_token" in result
    assert "refresh_token" in result
    assert response.headers.get("set-cookie") is not None


@pytest.mark.asyncio
async def test_login_repo_invalid_password(db):
    repo = AuthRepository(db)
    response = Response()

    hashed_pass = get_hashed_password("correctpass")
    await db["user_details"].insert_one({
        "username": "loginUser",
        "email": "login2@test.com",
        "password": hashed_pass,
        "role": "User",
        "verified": 1
    })

    user_data = SimpleNamespace(username="loginUser", email="login2@test.com", password="wrongpass")

    with pytest.raises(HTTPException) as exc:
        await repo.login_repo(response, user_data)

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid username or password"


@pytest.mark.asyncio
async def test_login_repo_unverified_user(db):
    repo = AuthRepository(db)
    response = Response()

    hashed_pass = get_hashed_password("123456")
    await db["user_details"].insert_one({
        "username": "unverified",
        "email": "unverified@test.com",
        "password": hashed_pass,
        "role": "User",
        "verified": 0
    })

    user_data = SimpleNamespace(username="unverified", email="unverified@test.com", password="123456")

    with pytest.raises(HTTPException) as exc:
        await repo.login_repo(response, user_data)

    assert exc.value.status_code == 401
    assert exc.value.detail == "Email is not verified"