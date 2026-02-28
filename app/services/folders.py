from datetime import UTC
from datetime import datetime
from app.models import User
from fastapi import HTTPException
from app.models import Folder
from sqlalchemy.orm import Session


def default_folder_name():
    return f"Untitled Folder {datetime.now(UTC).strftime('%d %b %H:%M')}"


def create_folder_service(
    db: Session, user_id: int, name: str = None, is_default: bool = False
):
    name = name if name and name.strip() else default_folder_name()
    folder = Folder(user_id=user_id, name=name, is_default=is_default)
    db.add(folder)
    db.commit()
    db.refresh(folder)
    return folder


def get_folder_or_404(folder_id: int, db: Session, current_user: User) -> Folder:
    folder = db.get(Folder, folder_id)
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")
    if folder.user_id != current_user.id:
        raise HTTPException(status_code=401, detail="Unauthorised access")
    return folder


def check_folder_not_archived(folder: Folder):
    if folder.archived:
        raise HTTPException(
            status_code=400, detail="Cannot perform this action on an archived folder"
        )
