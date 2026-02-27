from app.services.folders import create_folder_service
from dotenv import load_dotenv
from sqlalchemy import select
from app.schemas import UserAuth, UserResponse, TokenResponse
from sqlalchemy.orm import Session
from fastapi import APIRouter, HTTPException, Depends
from app.db import get_db
from app.models import User
import bcrypt as Bcrypt
import jwt as JWT
from datetime import datetime, timedelta, UTC
import os
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "sample-secret-key")

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse)
def register(payload: UserAuth, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == payload.email)):
        raise HTTPException(status_code=409, detail="User already exists")

    hashed_password = Bcrypt.hashpw(
        payload.password.encode("utf-8"), Bcrypt.gensalt()
    ).decode("utf-8")

    user = User(email=payload.email, password=hashed_password)

    db.add(user)
    db.commit()
    db.refresh(user)

    create_folder_service(db, user.id, "General", True)
    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: UserAuth, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email))

    if not user or not Bcrypt.checkpw(
        payload.password.encode("utf-8"), user.password.encode("utf-8")
    ):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = JWT.encode(
        {"user_id": user.id, "exp": datetime.now(UTC) + timedelta(days=7)},
        SECRET_KEY,
        algorithm="HS256",
    )

    return TokenResponse(token=token, token_type="bearer")


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    try:
        token = credentials.credentials
        payload = JWT.decode(
            token.replace("Bearer ", ""), SECRET_KEY, algorithms=["HS256"]
        )
        user = db.get(User, payload["user_id"])
        if not user:
            raise HTTPException(status_code=401)
        return user
    except JWT.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
