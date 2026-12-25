from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from pypdf import PdfReader
from sqlalchemy.orm import Session

from smb_brain.db import get_db
from smb_brain.models import Document

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload")
def upload_document(file: UploadFile, db: Session = Depends(get_db)):
    # 1. only accept PDFs
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    # 2. extract text from every page
    reader = PdfReader(file.file)
    content = "\n".join(page.extract_text() or "" for page in reader.pages)

    # 3. build the row
    document = Document(
        title=Path(file.filename).stem,
        source="upload",
        filename=file.filename,
        content=content,
    )

    # 4. save it
    db.add(document)
    db.commit()
    db.refresh(document)

    return {
        "id": document.id,
        "title": document.title,
        "status": document.status,
        "characters": len(content),
    }
