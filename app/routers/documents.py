import os

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import ALLOWED_EXTENSIONS, MAX_UPLOAD_MB
from app.services import vectorstore
from app.services.chunking import chunk_pages
from app.services.embeddings import embed
from app.services.extract import extract_text

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", status_code=201)
def upload_document(file: UploadFile = File(...)):
    name = file.filename or ""
    ext = os.path.splitext(name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type '{ext or 'unknown'}'. Upload a PDF or .docx file.",
        )

    data = file.file.read()
    if not data:
        raise HTTPException(status_code=400, detail="The file is empty.")
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File is larger than {MAX_UPLOAD_MB} MB.")

    try:
        pages = extract_text(data, ext)
    except Exception:
        raise HTTPException(status_code=422, detail="Could not read this file. It may be corrupted.")

    chunks = chunk_pages(pages)
    if not chunks:
        raise HTTPException(
            status_code=422,
            detail="No text found. Scanned PDFs without a text layer are not supported.",
        )

    try:
        vectors = embed([text for _, text in chunks])
    except Exception:
        raise HTTPException(status_code=502, detail="Embedding service failed. Try again.")

    doc_id = vectorstore.next_doc_id()
    vectorstore.add_chunks(doc_id, name, chunks, vectors)
    return {"id": doc_id, "chunks": len(chunks)}


@router.get("")
def get_documents():
    return vectorstore.list_documents()