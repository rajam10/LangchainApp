
from langchain_chroma import Chroma

from app.core.config import settings

from app.rag.embeddings import embeddings


vector_store = Chroma(
    collection_name=settings.CHROMA_COLLECTION,
    embedding_function=embeddings,
    persist_directory=settings.CHROMA_PATH
)
