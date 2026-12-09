
from typing import List

from pydantic import BaseModel


class DocumentUploadResponse(BaseModel):

    document_id: str

    filename: str

    total_chunks: int

    message: str


class DocumentListItem(BaseModel):

    document_id: str

    filename: str

    total_chunks: int


class DocumentListResponse(BaseModel):

    total_documents: int

    total_chunks: int

    documents: List[DocumentListItem]
