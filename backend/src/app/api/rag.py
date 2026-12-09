
from fastapi import APIRouter, HTTPException

from app.services.rag_service import ask_documents

from app.schemas.rag import (
    RAGQueryRequest,
    RAGQueryResponse
)

from app.core.config import settings


router = APIRouter(
    prefix="/rag",
    tags=["RAG"]
)


@router.post(
    "/query",
    response_model=RAGQueryResponse
)
def query_documents(request: RAGQueryRequest):

    try:

        result = ask_documents(request.question)

        return RAGQueryResponse(

            question=request.question,

            answer=result["answer"],

            model=settings.GEMINI_MODEL,

            sources=result["sources"]
        )

    except Exception as error:

        raise HTTPException(
            status_code=502,
            detail=f"RAG request failed: {str(error)}"
        )
