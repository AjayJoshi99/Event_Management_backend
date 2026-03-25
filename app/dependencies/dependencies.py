from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt 
from typing import Annotated
from fastapi import Depends

from app.core.security import decode_token


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/app/api/v1/auth/login")


def get_current_user(access_token : Annotated[str, Depends(oauth2_scheme)]):
    result = decode_token(access_token)
    # print("result is :", result)
    return result