from app.models import FolderColor
from pydantic import BaseModel, ConfigDict
from datetime import datetime


# Auth Schemas
class UserAuth(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str


class TokenResponse(BaseModel):
    token: str
    token_type: str


# Folder Schemas


class FolderCreate(BaseModel):
    name: str | None = None


class FolderUpdate(BaseModel):
    name: str | None = None
    color: FolderColor | None = None
    archived: bool | None = None


class FolderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    color: FolderColor | None
    archived: bool 
    is_default: bool
    created_at: datetime
    updated_at: datetime
