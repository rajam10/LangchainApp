
from langchain.tools import tool

from app.rag.vector_store import vector_store
from app.services.approval_service import create_approval_request


@tool
def list_uploaded_documents() -> str:
    """
    List uploaded documents and their document IDs.

    Use this tool when the user asks to see their uploaded
    documents or wants to identify a document for deletion.
    """

    result = vector_store.get(include=["metadatas"])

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
                "filename": metadata.get("source", "Unknown"),
                "total_chunks": 0
            }

        grouped_documents[document_id]["total_chunks"] += 1

    if not grouped_documents:
        return "There are no uploaded documents."

    results = []

    for document in grouped_documents.values():
        results.append(
            f"Filename: {document['filename']}\n"
            f"Document ID: {document['document_id']}\n"
            f"Chunks: {document['total_chunks']}"
        )

    return "\n\n".join(results)


@tool
def request_document_deletion(document_id: str) -> str:
    """
    Request deletion of an uploaded document.

    This tool NEVER deletes the document directly.
    It creates a pending approval request.
    The document is deleted only after the user approves it.
    """

    result = vector_store.get(
        where={"document_id": document_id},
        include=["metadatas"]
    )

    metadatas = result.get("metadatas") or []

    if not metadatas:
        return "Document not found. No deletion request was created."

    filename = metadatas[0].get("source", "Unknown document")

    approval = create_approval_request(
        action_type="delete_document",
        payload={"document_id": document_id},
        description=f"Delete document: {filename}"
    )

    return (
        "Document deletion approval requested successfully. "
        f"Approval ID: {approval['approval_id']}. "
        "The document has NOT been deleted. "
        "It will only be deleted after user approval."
    )
