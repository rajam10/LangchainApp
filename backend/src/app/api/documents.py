
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException
)

from app.rag.vector_store import vector_store

from app.core.config import settings

from app.rag.ingestion import ingest_document

from app.schemas.document import (
    DocumentListItem,
    DocumentUploadResponse,
    DocumentListResponse
)

router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


ALLOWED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".docx"
}

MAX_FILE_SIZE = 20 * 1024 * 1024


@router.post(
    "/upload",
    response_model=DocumentUploadResponse
)
def upload_document(
    file: UploadFile = File(...)
):

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="Filename is required"
        )

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:

        raise HTTPException(
            status_code=400,
            detail="Only PDF, TXT and DOCX files are supported"
        )

    contents = file.file.read(MAX_FILE_SIZE + 1)

    if not contents:

        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(contents) > MAX_FILE_SIZE:

        raise HTTPException(
            status_code=413,
            detail="File size cannot exceed 20 MB"
        )

    document_id = str(uuid4())

    upload_directory = Path(settings.UPLOAD_DIR)

    upload_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    # Generate a safe server-side filename
    stored_filename = f"{document_id}{extension}"

    file_path = upload_directory / stored_filename

    try:

        # Save uploaded file
        file_path.write_bytes(contents)

        # Process and store document in ChromaDB
        result = ingest_document(
            file_path=str(file_path),
            original_filename=file.filename,
            document_id=document_id
        )

        return DocumentUploadResponse(
            document_id=result["document_id"],
            filename=result["filename"],
            total_chunks=result["total_chunks"],
            message="Document uploaded and indexed successfully"
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(error)}"
        )

    finally:

        file.file.close()



@router.get(
    "",
    response_model=DocumentListResponse
)
def list_documents():

    try:

        result = vector_store.get(
            include=["metadatas"]
        )

        grouped_documents = {}

        metadatas = result.get("metadatas") or []

        for metadata in metadatas:

            if not metadata:
                continue

            document_id = metadata.get("document_id")

            if not document_id:
                continue

            if document_id not in grouped_documents:

                grouped_documents[document_id] = {
                    "document_id": document_id,
                    "filename": metadata.get(
                        "source",
                        "Unknown document"
                    ),
                    "total_chunks": 0
                }

            grouped_documents[document_id][
                "total_chunks"
            ] += 1

        documents = list(
            grouped_documents.values()
        )

        return DocumentListResponse(

            total_documents=len(documents),

            total_chunks=sum(
                item["total_chunks"]
                for item in documents
            ),

            documents=documents
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to list documents: {str(error)}"
        )
