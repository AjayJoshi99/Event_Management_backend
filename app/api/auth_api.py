from fastapi import APIRouter, Depends, Response
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Annotated
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer


from app.schemas.auth_schemas import RegisterRequest, Token
from app.services.auth_service import AuthService
from app.dependencies.dependencies import get_current_user
from app.dependencies.permissions import PermissionChecker
from app.dependencies.connection import get_db

auth_router = APIRouter()

@auth_router.post("/register")
async def register_route(user_data: RegisterRequest,  db: Annotated[AsyncIOMotorDatabase , Depends(get_db)]):
    return await AuthService(db).register_user(user_data)


@auth_router.get("/verify-email/{token}")
async def verify_user_email(token : Token, db: Annotated[AsyncIOMotorDatabase , Depends(get_db)]):
    return await AuthService(db).verify_user_service(token)


@auth_router.post("/login")
async def login_route(user_data : Annotated[OAuth2PasswordRequestForm, Depends()], db: Annotated[AsyncIOMotorDatabase , Depends(get_db)], response : Response):
    return await AuthService(db).login_service(response, user_data) 
    

@auth_router.get("/me", dependencies=[Depends(PermissionChecker(["User", "Admin"]))])
async def get_current_user_route(user :Annotated[dict, Depends(get_current_user)]):
    return user