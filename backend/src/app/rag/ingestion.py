
from pathlib import Path
from uuid import uuid4

from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    Docx2txtLoader
)

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

from app.rag.vector_store import vector_store


def load_document(file_path: str):

    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":

        loader = PyPDFLoader(file_path)

    elif extension == ".txt":

        loader = TextLoader(
            file_path,
            encoding="utf-8"
        )

    elif extension == ".docx":

        loader = Docx2txtLoader(file_path)

    else:

        raise ValueError("Unsupported file format")

    documents = loader.load()

    if not documents:
        raise ValueError("No content found in document")

    return documents


def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(

        chunk_size=1000,

        chunk_overlap=200,

        separators=["\n\n", "\n", " ", ""]
    )

    return splitter.split_documents(documents)


def ingest_document(
    file_path: str,
    original_filename: str,
    document_id: str
):

    # Step 1: Extract document text
    documents = load_document(file_path)

    # Step 2: Split into chunks
    chunks = split_documents(documents)

    if not chunks:
        raise ValueError("No text chunks generated")

    # Step 3: Add metadata
    for chunk in chunks:

        chunk.metadata["source"] = original_filename

        chunk.metadata["document_id"] = document_id

    # Step 4: Generate IDs for chunks
    chunk_ids = [
        str(uuid4()) for _ in chunks
    ]

    # Step 5: Generate embeddings and store in ChromaDB
    vector_store.add_documents(
        documents=chunks,
        ids=chunk_ids
    )

    return {
        "document_id": document_id,
        "filename": original_filename,
        "total_chunks": len(chunks)
    }
