from fastapi import FastAPI
from sqlalchemy import text

from smb_brain.db import engine
from smb_brain.routers import documents, questions

app = FastAPI(
    title="SMB Brain",
    version="0.1.0",
    description="Knowledge management layer for small businesses",
)

app.include_router(documents.router)
app.include_router(questions.router)


@app.get("/")
def read_root():
    return {"message": "SMB Brain is alive"}


@app.get("/health")
def health_check():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "healthy", "database": "healthy"}