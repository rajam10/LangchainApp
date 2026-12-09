
from fastapi import APIRouter, HTTPException

from app.core.llm import llm
from app.core.config import settings

from app.schemas.chat import (
    ChatRequest,
    ChatResponse
)


router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):

    try:

        # Send the user message to Ollama through LangChain
        response = await llm.ainvoke(
            request.message
        )

        # Extract the generated response
        content = response.content

        if isinstance(content, str):
            answer = content
        else:
            answer = "\n".join(
                block["text"]
                for block in content
                if isinstance(block, dict) and block.get("type") == "text"
            )

        return ChatResponse(
            question=request.message,
            answer=answer,
            model=settings.GEMINI_MODEL
        )

    except Exception as error:

        raise HTTPException(
            status_code=502,
            detail=f"LLM request failed: {str(error)}"
        )
