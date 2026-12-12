
import logging
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
)
from sqlalchemy import select

from app.db.database import SessionLocal
from app.models.document import Document
from app.core.config import settings
from app.db.database import SessionLocal
from app.models.document import Document
from app.rag.ingestion import ingest_document
# from app.rag.vector_store import vector_store
from app.schemas.document import (
    DocumentUploadResponse,
    DocumentListItem,
    DocumentListResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".docx",
}

MAX_FILE_SIZE = 20 * 1024 * 1024


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
)
def upload_document(
    file: UploadFile = File(...),
):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required",
        )

    if len(file.filename) > 255:
        raise HTTPException(
            status_code=400,
            detail="Filename cannot exceed 255 characters",
        )

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, TXT and DOCX files are supported",
        )

    contents = file.file.read(MAX_FILE_SIZE + 1)

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty",
        )

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size cannot exceed 20 MB",
        )

    document_id = str(uuid4())
    stored_filename = f"{document_id}{extension}"

    upload_directory = Path(settings.UPLOAD_DIR)
    upload_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_path = upload_directory / stored_filename

    db = SessionLocal()

    try:
        # Step 1: Save the original uploaded file.
        file_path.write_bytes(contents)

        # Step 2: Register document metadata in MySQL.
        document = Document(
            id=document_id,
            filename=file.filename,
            stored_filename=stored_filename,
            file_type=extension.lstrip("."),
            file_size=len(contents),
            total_chunks=0,
            status="processing",
        )

        db.add(document)
        db.commit()

        # Step 3: Extract, split and index the document.
        result = ingest_document(
            file_path=str(file_path),
            original_filename=file.filename,
            document_id=document_id,
        )

        # Step 4: Update metadata after successful indexing.
        document = db.get(Document, document_id)

        if document is None:
            raise RuntimeError(
                "Document metadata was not found after ingestion."
            )

        document.total_chunks = result["total_chunks"]
        document.status = "indexed"

        db.commit()

        return DocumentUploadResponse(
            document_id=document_id,
            filename=file.filename,
            total_chunks=result["total_chunks"],
            message="Document uploaded and indexed successfully",
        )

    except ValueError as error:
        db.rollback()

        _cleanup_failed_upload(
            db=db,
            document_id=document_id,
            file_path=file_path,
        )

        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception as error:
        db.rollback()

        logger.exception(
            "Document upload failed: %s",
            document_id,
        )

        _cleanup_failed_upload(
            db=db,
            document_id=document_id,
            file_path=file_path,
        )

        raise HTTPException(
            status_code=500,
            detail="Document processing failed. Please try again.",
        )

    finally:
        db.close()
        file.file.close()


@router.get(
    "",
    response_model=DocumentListResponse,
)
def list_documents():
    db = SessionLocal()

    try:
        statement = (
            select(Document)
            .order_by(Document.created_at.desc())
        )

        records = db.scalars(statement).all()

        documents = [
            DocumentListItem(
                document_id=document.id,
                filename=document.filename,
                total_chunks=document.total_chunks,
            )
            for document in records
        ]

        return DocumentListResponse(
            total_documents=len(documents),
            total_chunks=sum(
                document.total_chunks
                for document in documents
            ),
            documents=documents,
        )

    except Exception:
        logger.exception("Unable to list documents")

        raise HTTPException(
            status_code=500,
            detail="Unable to list documents.",
        )

    finally:
        db.close()




def _cleanup_failed_upload(
    db,
    document_id: str,
    file_path: Path,
):
    """Remove incomplete metadata, file and any partially indexed chunks."""

    try:
        document = db.get(Document, document_id)

        if document is not None:
            db.delete(document)
            db.commit()

    except Exception:
        db.rollback()
        logger.exception(
            "Failed to clean document metadata: %s",
            document_id,
        )

    try:
        result = vector_store.get(
            where={"document_id": document_id},
            include=["metadatas"],
        )

        chunk_ids = result.get("ids") or []

        if chunk_ids:
            vector_store.delete(ids=chunk_ids)

    except Exception:
        logger.exception(
            "Failed to clean ChromaDB chunks: %s",
            document_id,
        )

    try:
        if file_path.exists():
            file_path.unlink()

    except Exception:
        logger.exception(
            "Failed to clean uploaded file: %s",
            document_id,
        )
