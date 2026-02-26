from app.db import Base, engine
from fastapi import FastAPI

app = FastAPI()
Base.metadata.create_all(bind=engine)


@app.get("/")
def health_check():
    return {"status": "healthy"}
