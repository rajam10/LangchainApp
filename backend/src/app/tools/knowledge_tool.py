
from langchain.tools import tool

from app.rag.retriever import retrieve_documents


@tool
def search_knowledge_base(question: str) -> str:
    """
    Search the user's uploaded documents.

    Use this tool when the user asks questions about
    their uploaded files, project documentation,
    stored knowledge, or document contents.
    """

    documents = retrieve_documents(
        question=question,
        k=4
    )

    if not documents:
        return "No relevant information was found in the knowledge base."

    results = []

    for index, document in enumerate(documents, start=1):

        filename = document.metadata.get(
            "source",
            "Unknown document"
        )

        page = document.metadata.get("page")

        page_label = (
            f", page {int(page) + 1}"
            if page is not None
            else ""
        )

        results.append(
            f"""
            Result {index}
            Source: {filename}{page_label}
            Content: {document.page_content}
            """
        )

    return "\n\n".join(results)
