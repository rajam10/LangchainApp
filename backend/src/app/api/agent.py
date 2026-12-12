
import logging
from fastapi import APIRouter, HTTPException

from app.schemas.agent import (
    AgentRequest,
    AgentResponse,
    AgentStreamRequest
)

from app.services.agent_service import run_agent
from fastapi.responses import StreamingResponse
from app.services.streaming_service import stream_agent_response
from app.schemas.agent import (
    AgentBatchRequest,
    AgentBatchResponse
)

from app.services.batch_service import run_agent_batch

router = APIRouter(
    prefix="/agent",
    tags=["AI Agent"]
)
logger = logging.getLogger(__name__)

@router.post(
    "/run",
    response_model=AgentResponse
)
def run_agent_endpoint(request: AgentRequest):

    try:

        result = run_agent(request.message)

        return AgentResponse(
            message=request.message,
            intent=result["intent"],
            requires_tool=result["requires_tool"],
            answer=result["answer"],
            tools_used=result["tools_used"]
        )

    except Exception:
        logger.exception("AI agent execution failed")

        raise HTTPException(
            status_code=502,
            detail="The AI agent could not complete the request."
        )



@router.post("/stream")
async def stream_agent_endpoint(
    request: AgentStreamRequest
):
    return StreamingResponse(
        stream_agent_response(
            message=request.message,
            conversation_id=request.conversation_id
        ),
        media_type="text/plain; charset=utf-8",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        }
    )

# @router.post("/stream")
# async def stream_agent_endpoint(request: AgentRequest):

#     return StreamingResponse(
#         stream_agent_response(request.message),
#         media_type="text/plain; charset=utf-8",
#         headers={
#             "Cache-Control": "no-cache",
#             "X-Accel-Buffering": "no",
#         }
#     )



@router.post(
    "/batch",
    response_model=AgentBatchResponse
)
def execute_agent_batch(request: AgentBatchRequest):

    try:
        messages = [
            item.message
            for item in request.messages
        ]

        results = run_agent_batch(messages)

        return AgentBatchResponse(
            total=len(results),
            results=results
        )

    except Exception:
        logger.exception("Batch endpoint failed")

        raise HTTPException(
            status_code=502,
            detail="Unable to process the agent batch."
        )
