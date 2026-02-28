from fastapi import HTTPException
from app.services.tags import get_tag_or_404
from app.services.notes import default_note_title, get_note_or_404
from app.models import NoteTag, Tag, User, Note
from sqlalchemy import select, delete
from app.services.folders import get_folder_or_404, check_folder_not_archived
from app.routers.auth import get_current_user
from app.db import get_db
from sqlalchemy.orm import Session
import fastapi
from fastapi import Depends
from app.schemas import NoteCreate, NoteRead, NoteDetail, NoteUpdate

router = fastapi.APIRouter(prefix="/notes", tags=["notes"])


@router.post("", response_model=NoteRead)
def create_note(
    payload: NoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    folder = get_folder_or_404(payload.folder_id, db, current_user)
    check_folder_not_archived(folder)
    title = (
        payload.title
        if payload.title and payload.title.strip()
        else default_note_title()
    )
    note = Note(user_id=current_user.id, folder_id=folder.id, title=title)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.get("", response_model=list[NoteRead])
def get_notes(
    folder_id: int | None = None,
    pinned: bool | None = None,
    tag: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Note).where(Note.user_id == current_user.id)

    if folder_id:
        query = query.where(Note.folder_id == folder_id)
    if pinned:
        query = query.where(Note.pinned)
    if tag:
        query = query.join(NoteTag).join(Tag).where(Tag.name == tag)

    return db.scalars(query).all()


@router.get("/{note_id}", response_model=NoteDetail)
def get_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = get_note_or_404(note_id, db, current_user)
    tags = db.scalars(
        select(Tag)
        .join(NoteTag, NoteTag.tag_id == Tag.id)
        .where(NoteTag.note_id == note_id)
    ).all()
    return NoteDetail(
        id=note.id,
        folder_id=note.folder_id,
        title=note.title,
        content=note.content,
        pinned=note.pinned,
        created_at=note.created_at,
        updated_at=note.updated_at,
        tags=tags,
    )


@router.patch("/{note_id}", response_model=NoteRead)
def update_note(
    payload: NoteUpdate,
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = get_note_or_404(note_id, db, current_user)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(note, key, value)
    db.commit()
    db.refresh(note)
    return note


@router.delete("/{note_id}", status_code=204)
def delete_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = get_note_or_404(note_id, db, current_user)
    db.execute(delete(NoteTag).where(NoteTag.note_id == note.id))
    db.delete(note)
    db.commit()


@router.post("/{note_id}/tags/{tag_id}", status_code=201)
def attach(
    note_id: int,
    tag_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = get_note_or_404(note_id, db, current_user)
    tag = get_tag_or_404(tag_id, db, current_user)
    if db.get(NoteTag, (note.id, tag.id)):
        raise HTTPException(status_code=409, detail="Tag already attached")
    note_tag = NoteTag(note_id=note.id, tag_id=tag.id)
    db.add(note_tag)
    db.commit()


@router.delete("/{note_id}/tags/{tag_id}", status_code=204)
def detach(
    note_id: int,
    tag_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = get_note_or_404(note_id, db, current_user)
    tag = get_tag_or_404(tag_id, db, current_user)

    note_tag = db.get(NoteTag, (note.id, tag.id))

    if not note_tag:
        raise HTTPException(status_code=404, detail="Tag not attached")
    db.delete(note_tag)
    db.commit()
