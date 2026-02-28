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


# Note Schemas


class NoteCreate(BaseModel):
    title: str | None = None
    folder_id: int


class NoteRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    folder_id: int
    title: str
    content: str
    pinned: bool
    tags: list | None = None
    created_at: datetime
    updated_at: datetime


class NoteDetail(NoteRead):
    tags: list[TagRead] = []


class NoteUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    pinned: bool | None = None
    folder_id: int | None = None


# Tag schemas


class TagRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    note_id: int


class TagCreate(BaseModel):
    name: str
    note_id: int | None = None


class TagAllDetail(TagRead):
    note_count: int


class TagDetail(TagRead):
    notes: list[NoteRead]

class TagUpdate(BaseModel):
    name: str