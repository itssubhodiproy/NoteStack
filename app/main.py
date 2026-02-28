from app.db import Base, engine
from fastapi import FastAPI
from app.routers import auth, folders, notes
from fastapi.security import HTTPBearer

security = HTTPBearer()

app = FastAPI(title="NoteStack API")
Base.metadata.create_all(bind=engine)


@app.get("/")
def health_check():
    return {"status": "healthy"}


routers = [auth.router, folders.router, notes.router]

for router in routers:
    app.include_router(router, prefix="/api")
