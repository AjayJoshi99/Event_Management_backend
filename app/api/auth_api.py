from fastapi import APIRouter, Depends, Response, Cookie, Request, HTTPException
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Annotated
from fastapi.security import OAuth2PasswordRequestForm


from app.services.auth_service import AuthService
from app.dependencies.dependencies import get_current_user
from app.dependencies.permissions import PermissionChecker
from app.dependencies.connection import get_db
from app.schemas.auth_schemas import (RegisterRequest, RegisterResponse, 
                                      LoginResponse, UserDetailResponse
                                      )

auth_router = APIRouter()

@auth_router.post("/register", response_model=RegisterResponse)
async def register_route(user_data: RegisterRequest,  db: Annotated[AsyncIOMotorDatabase , Depends(get_db)]):
    return await AuthService(db).register_user(user_data)


@auth_router.get("/verify-email/{token}", response_model=RegisterResponse)
async def verify_user_email(token : str, db: Annotated[AsyncIOMotorDatabase , Depends(get_db)]):
    return await AuthService(db).verify_user_service(token)


@auth_router.post("/login", response_model=LoginResponse)
async def login_route(user_data : Annotated[OAuth2PasswordRequestForm, Depends()], db: Annotated[AsyncIOMotorDatabase , Depends(get_db)], response : Response):
    return await AuthService(db).login_service(response, user_data) 
    

@auth_router.get("/refresh", response_model=LoginResponse, responses={401: {"description": "Login required"}})
async def refresh_token_route(request: Request, db: Annotated[AsyncIOMotorDatabase , Depends(get_db)], response : Response):
    refresh_token = request.cookies.get("refresh_token")
    if refresh_token == None :
        raise HTTPException(status_code=401 ,detail="Login required")
    return AuthService(db).refresh_token_service(refresh_token, response)


@auth_router.get("/me", response_model = UserDetailResponse ,dependencies=[Depends(PermissionChecker(["User", "Admin"]))])
async def get_current_user_route(user :Annotated[dict, Depends(get_current_user)]):
    return user