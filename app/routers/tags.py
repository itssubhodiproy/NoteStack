from app.services.tags import get_tag_or_404
from sqlalchemy import func, select, delete
from app.services.notes import get_note_or_404
from app.routers.auth import get_current_user
from app.models import User, Tag, NoteTag
from app.db import get_db
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
import fastapi
from app.schemas import TagRead, TagCreate, TagAllDetail, TagUpdate

router = fastapi.APIRouter(prefix="/tags", tags=["tags"])


@router.post("", response_model=TagRead)
def create_tag(
    payload: TagCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tag_name = payload.name.replace(" ", "").lower()
    if db.scalar(
        select(Tag).where(Tag.user_id == current_user.id, Tag.name == tag_name)
    ):
        raise HTTPException(status_code=409, detail="Tag already exists")
    tag = Tag(user_id=current_user.id, name=tag_name)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    if payload.note_id:
        note = get_note_or_404(payload.note_id, db, current_user)
        note_tag = NoteTag(note_id=note.id, tag_id=tag.id)
        db.add(note_tag)
        db.commit()
    return tag


@router.get("", response_model=list[TagAllDetail])
def get_tags(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    results = db.execute(
        select(Tag, func.count(NoteTag.note_id).label("note_count"))
        .outerjoin(NoteTag, NoteTag.tag_id == Tag.id)
        .where(Tag.user_id == current_user.id)
        .group_by(Tag.id)
    ).all()

    return [TagAllDetail(**tag.__dict__, note_count=count) for tag, count in results]


@router.patch("/{tag_id}", response_model=TagRead)
def update_tag(
    tag_id,
    payload: TagUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tag = get_tag_or_404(tag_id, db, current_user)
    tag_name = payload.name.replace(" ", "").lower()
    if db.scalar(
        select(Tag).where(Tag.user_id == current_user.id, Tag.name == tag_name)
    ):
        raise HTTPException(status_code=409, detail="Tag already exists")
    tag.name = tag_name
    db.commit()
    db.refresh(tag)
    return tag


@router.delete("/{tag_id}", status_code=204)
def delete_tag(
    tag_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tag = get_tag_or_404(tag_id, db, current_user)
    db.execute(delete(NoteTag).where(NoteTag.tag_id == tag.id))
    db.delete(tag)
    db.commit()
