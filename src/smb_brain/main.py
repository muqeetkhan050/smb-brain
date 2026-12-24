from fastapi import FastAPI
from sqlalchemy import text
from smb_brain.db import engine


app = FastAPI(
    title="SMB Brain",
    version="0.1.0",
    description="Knowledge management layer for small businesses",
)


@app.get("/")
def read_root():
    return {"message": "SMB Brain is alive"}


@app.get("/health")
def health_check():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "healthy", "database": "healthy"}