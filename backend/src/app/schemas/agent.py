
from typing import List, Literal
from pydantic import BaseModel, Field


class AgentRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=5000
    )


class AgentResponse(BaseModel):
    message: str
    intent: Literal[
        "knowledge_search",
        "calculation",
        "task_creation",
        "task_listing",
        "task_deletion",
        "document_deletion",
        "general",
    ]
    requires_tool: bool
    answer: str
    tools_used: List[str] = Field(
        default_factory=list
    )

class AgentStreamRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=5000
    )

    conversation_id: str = Field(
        min_length=1,
        max_length=100
    )


class AgentBatchItem(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=5000
    )


class AgentBatchRequest(BaseModel):
    messages: list[AgentBatchItem] = Field(
        min_length=1,
        max_length=10
    )


class AgentBatchResult(BaseModel):
    message: str
    answer: str


class AgentBatchResponse(BaseModel):
    total: int
    results: list[AgentBatchResult]
