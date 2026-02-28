from fastapi import HTTPException
from app.models import User, Tag
from sqlalchemy.orm import Session


def get_tag_or_404(tag_id: int, db: Session, current_user: User) -> Tag:
    tag = db.get(Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    if tag.user_id != current_user.id:
        raise HTTPException(status_code=401, detail="Unauthorised access")
    return tag
