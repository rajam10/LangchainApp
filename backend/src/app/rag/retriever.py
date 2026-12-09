
from app.rag.vector_store import vector_store


def retrieve_documents(
    question: str,
    k: int = 4
):

    documents = vector_store.similarity_search(
        query=question,
        k=k
    )

    return documents
