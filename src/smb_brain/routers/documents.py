from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from pypdf import PdfReader
from sqlalchemy import select
from sqlalchemy.orm import Session

from smb_brain.chunking import chunk_text
from smb_brain.db import get_db
from smb_brain.embeddings import embed_documents
from smb_brain.models import Chunk, Document

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload")
def upload_document(file: UploadFile, db: Session = Depends(get_db)):
    # 1. only accept PDFs
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    # 2. extract text from every page
    reader = PdfReader(file.file)
    content = "\n".join(page.extract_text() or "" for page in reader.pages)

    if not content.strip():
        raise HTTPException(
            status_code=422,
            detail="No text found in this PDF. It may be a scanned image; scanned PDFs aren't supported yet.",
        )

    # 3. build the row
    document = Document(
        title=Path(file.filename).stem,
        source="upload",
        filename=file.filename,
        content=content,
    )

    # 4. split into chunks and embed them all in one Voyage call
    pieces = chunk_text(content)
    vectors = embed_documents(pieces)

    document.chunks = [
        Chunk(chunk_index=i, content=piece, embedding=vector)
        for i, (piece, vector) in enumerate(zip(pieces, vectors))
    ]
    document.status = "ready"

    # 5. save it
    db.add(document)
    db.commit()
    db.refresh(document)

    return {
        "id": document.id,
        "title": document.title,
        "status": document.status,
        "characters": len(content),
        "chunks": len(pieces),
    }


@router.get("")
def list_documents(db: Session = Depends(get_db)):
    query = select(Document).order_by(Document.created_at.desc())  # newest first
    documents = db.scalars(query).all()

    return [
        {
            "id": doc.id,
            "title": doc.title,
            "source": doc.source,
            "status": doc.status,
            "created_at": doc.created_at,
        }
        for doc in documents
    ]


@router.get("/{document_id}")
def get_document(document_id: int, db: Session = Depends(get_db)):
    document = db.get(Document, document_id)

    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    return {
        "id": document.id,
        "title": document.title,
        "filename": document.filename,
        "status": document.status,
        "content": document.content,
    }


