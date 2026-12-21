from fastapi import FastAPI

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
    return {"status": "healthy"}