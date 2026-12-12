
from langchain.tools import tool

from app.db.database import SessionLocal
from app.models.document import Document
from app.services.approval_service import create_approval_request


@tool
def list_uploaded_documents() -> str:
    """
    List uploaded documents and their document IDs.

    Use this tool when the user asks to see their uploaded
    documents or wants to identify a document for deletion.
    """

    db = SessionLocal()

    try:
        documents = (
            db.query(Document)
            .order_by(Document.created_at.desc())
            .all()
        )

        if not documents:
            return "There are no uploaded documents."

        results = []

        for document in documents:
            results.append(
                f"Filename: {document.filename}\n"
                f"Document ID: {document.id}\n"
                f"Chunks: {document.total_chunks}\n"
                f"Status: {document.status}"
            )

        return "\n\n".join(results)

    except Exception:
        return "Unable to retrieve uploaded documents."

    finally:
        db.close()


@tool
def request_document_deletion(document_id: str) -> str:
    """
    Request deletion of an uploaded document.

    This tool NEVER deletes the document directly.
    It creates a pending approval request.
    The document is deleted only after the user approves it.
    """

    db = SessionLocal()

    try:
        document = db.get(Document, document_id)

        if document is None:
            return "Document not found. No deletion request was created."

        filename = document.filename

    except Exception:
        return "Unable to retrieve document details."

    finally:
        db.close()

    try:
        approval = create_approval_request(
            action_type="delete_document",
            payload={"document_id": document_id},
            description=f"Delete document: {filename}",
        )

        return (
            "Document deletion approval requested successfully. "
            f"Approval ID: {approval['approval_id']}. "
            "The document has NOT been deleted. "
            "It will only be deleted after user approval."
        )

    except Exception:
        return "Failed to create document deletion approval request."
