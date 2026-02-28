from fastapi import HTTPException
from app.models import User, Note
from sqlalchemy.orm import Session
from datetime import datetime, UTC


def default_note_title():
    return f"Untitled Note {datetime.now(UTC).strftime('%d %b %H:%M')}"


def get_note_or_404(note_id: int, db: Session, current_user: User) -> Note:
    note = db.get(Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    if note.user_id != current_user.id:
        raise HTTPException(status_code=401, detail="Unauthorised access")
    return note
