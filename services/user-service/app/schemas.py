from pydantic import BaseModel, EmailStr, Field, ConfigDict
import uuid
from datetime import datetime


class UserCreate(BaseModel):
    name: str = Field(max_length=50)
    user_name: str = Field(max_length=50)
    email: EmailStr
    password: str = Field(min_length=10, max_length=36)


class UserLogin(BaseModel):
    user_name: str = Field(max_length=50)
    password: str = Field(min_length=10, max_length=36)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str = Field(max_length=50)
    user_name: str = Field(max_length=50)
    email: EmailStr


class UserCreateRead(UserRead):
    created_at: datetime


class UserLoginRead(UserRead):
    last_login: datetime
    access_token: str
    token_type: str = "bearer"


class UserProfileRead(UserCreateRead):
    last_login: datetime | None
