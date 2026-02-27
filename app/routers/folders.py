from app.services.folders import get_folder_or_404
from app.schemas import FolderUpdate
from fastapi import HTTPException
from sqlalchemy import select
from app.services.folders import create_folder_service
from app.models import User, Folder
from app.routers.auth import get_current_user
from app.schemas import FolderCreate, FolderRead
from app.db import get_db
from fastapi import Depends
from sqlalchemy.orm import Session
import fastapi

router = fastapi.APIRouter(prefix="/folders", tags=["folders"])


@router.post("", response_model=FolderRead)
def create_folder(
    payload: FolderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_folder_service(db, current_user.id, payload.name)


@router.get("", response_model=list[FolderRead])
def get_folders(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    return db.scalars(select(Folder).where(Folder.user_id == current_user.id)).all()


@router.get("/{folder_id}", response_model=FolderRead)
def get_folder(
    folder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_folder_or_404(folder_id, db, current_user)


@router.patch("/{folder_id}", response_model=FolderRead)
def update_folder(
    folder_id,
    payload: FolderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    folder = get_folder_or_404(folder_id, db, current_user)
    if folder.is_default and payload.archived:
        raise HTTPException(status_code=400, detail="Default folder cannot be archived")

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(folder, key, value)

    db.commit()
    db.refresh(folder)

    return folder


@router.delete("/{folder_id}", status_code=204)
def delete_folder(
    folder_id,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    folder = get_folder_or_404(folder_id, db, current_user)
    if folder.is_default:
        raise HTTPException(status_code=400, detail="Default folder cannot be deleted")
    db.delete(folder)
    db.commit()
