from pydantic import BaseModel, EmailStr, Field, model_validator
from datetime import datetime, timezone


class RegisterRequest(BaseModel):
    user_name : str 
    email : EmailStr
    password : str = Field(..., min_length=8)
    confirm_password : str = Field(..., min_length=8)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @model_validator(mode='after')
    def check_passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError('Passwords do not match')
        return self


class RegisterResponse(BaseModel):
    message : str


class LoginResponse(BaseModel):
    access_token : str
    refresh_token : str
    token_type : str


class UserDetailResponse(BaseModel):
    username : str
    role : str
    user_id : str
    email : str


class Token(BaseModel):
    token : str