from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from smb_brain.db import get_db
from smb_brain.embeddings import embed_query
from smb_brain.models import Chunk

router = APIRouter(prefix="/questions", tags=["questions"])


class SearchRequest(BaseModel):
    question: str
    top_k: int = 3


@router.post("/search")
def search(request: SearchRequest, db: Session = Depends(get_db)):
    query_vector = embed_query(request.question)

    distance = Chunk.embedding.cosine_distance(query_vector)
    query = select(Chunk, distance.label("distance")).order_by(distance).limit(request.top_k)
    rows = db.execute(query).all()

    return [
        {
            "document_title": chunk.document.title,
            "chunk_index": chunk.chunk_index,
            "similarity": round(1 - dist, 3),
            "content": chunk.content,
        }
        for chunk, dist in rows
    ]