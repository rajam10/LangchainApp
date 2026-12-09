
from typing import Optional, List

from pydantic import BaseModel, Field


class RAGQueryRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=5000
    )


class DocumentSource(BaseModel):

    filename: str

    page: Optional[int] = None

    excerpt: str


class RAGQueryResponse(BaseModel):

    question: str

    answer: str

    model: str

    sources: List[DocumentSource]
