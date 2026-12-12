
from pathlib import Path

from app.core.config import settings
from app.rag.vector_store import vector_store
from app.rag.ingestion import ingest_document


ALLOWED_EXTENSIONS = {".pdf", ".txt", ".docx"}


def delete_document(document_id: str):
    upload_directory = Path(settings.UPLOAD_DIR)

    # Find the original uploaded file using its document ID.
    file_path = None

    for extension in ALLOWED_EXTENSIONS:
        candidate = upload_directory / f"{document_id}{extension}"

        if candidate.is_file():
            file_path = candidate
            break

    # Find all ChromaDB chunks belonging to this document.
    result = vector_store.get(
        where={"document_id": document_id},
        include=["metadatas"]
    )

    chunk_ids = result.get("ids") or []
    metadatas = result.get("metadatas") or []

    if file_path is None and not chunk_ids:
        raise ValueError("Document not found.")

    original_filename = (
        metadatas[0].get("source", "Unknown document")
        if metadatas else "Unknown document"
    )

    # Delete vector chunks first.
    if chunk_ids:
        vector_store.delete(ids=chunk_ids)

    # Delete the original uploaded file.
    try:
        if file_path is not None:
            file_path.unlink()

    except Exception:
        # Attempt to restore the vector chunks if file deletion fails.
        if file_path is not None and file_path.exists():
            try:
                ingest_document(
                    file_path=str(file_path),
                    original_filename=original_filename,
                    document_id=document_id
                )
            except Exception:
                raise RuntimeError(
                    "File deletion failed and vector restoration also failed."
                )

        raise

    return {
        "document_id": document_id,
        "filename": original_filename,
        "deleted_chunks": len(chunk_ids),
        "message": "Document deleted successfully."
    }
