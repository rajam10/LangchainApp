
import logging
from pathlib import Path

from app.core.config import settings
from app.db.database import SessionLocal
from app.models.document import Document
from app.rag.vector_store import vector_store
from app.rag.ingestion import ingest_document

logger = logging.getLogger(__name__)


def delete_document(document_id: str):
    """
    Delete a document from:
    1. ChromaDB
    2. Upload directory
    3. MySQL

    Attempts to restore the file and ChromaDB chunks if
    deletion fails before the MySQL record is committed.
    """

    db = SessionLocal()

    try:
        # Step 1: Find document metadata in MySQL.
        document = db.get(Document, document_id)

        if document is None:
            raise ValueError("Document not found.")

        original_filename = document.filename
        stored_filename = document.stored_filename

        file_path = Path(settings.UPLOAD_DIR) / stored_filename

        # Keep a copy for possible restoration.
        file_contents = (
            file_path.read_bytes()
            if file_path.is_file()
            else None
        )

        # Step 2: Find document chunks in ChromaDB.
        result = vector_store.get(
            where={"document_id": document_id},
            include=["metadatas"],
        )

        chunk_ids = result.get("ids") or []

        if file_contents is None and not chunk_ids:
            raise ValueError(
                "Document file and indexed chunks were not found."
            )

        # Step 3: Delete ChromaDB chunks.
        if chunk_ids:
            vector_store.delete(ids=chunk_ids)

        # Step 4: Delete original uploaded file.
        try:
            if file_path.is_file():
                file_path.unlink()

        except Exception:
            logger.exception(
                "Failed to delete uploaded file: %s",
                document_id,
            )

            # Restore chunks if file deletion failed.
            if file_contents is not None:
                try:
                    ingest_document(
                        file_path=str(file_path),
                        original_filename=original_filename,
                        document_id=document_id,
                    )
                except Exception:
                    logger.exception(
                        "Failed to restore ChromaDB chunks: %s",
                        document_id,
                    )

                    raise RuntimeError(
                        "File deletion failed and vector restoration failed."
                    )

            raise

        # Step 5: Delete MySQL metadata.
        try:
            db.delete(document)
            db.commit()

        except Exception:
            db.rollback()

            # Restore original file and vector chunks.
            try:
                if file_contents is not None:
                    file_path.parent.mkdir(
                        parents=True,
                        exist_ok=True,
                    )
                    file_path.write_bytes(file_contents)

                    ingest_document(
                        file_path=str(file_path),
                        original_filename=original_filename,
                        document_id=document_id,
                    )

            except Exception:
                logger.exception(
                    "Document restoration failed: %s",
                    document_id,
                )

                raise RuntimeError(
                    "Database deletion failed and document restoration failed."
                )

            raise

        return {
            "success": True,
            "document_id": document_id,
            "filename": original_filename,
            "deleted_chunks": len(chunk_ids),
            "message": "Document deleted successfully.",
        }

    finally:
        db.close()
