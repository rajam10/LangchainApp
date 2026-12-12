
from typing import Literal
from pydantic import BaseModel, Field


class AgentOutput(BaseModel):
    intent: Literal[
        "knowledge_search",
        "calculation",
        "task_creation",
        "task_listing",
        "task_deletion",
        "document_deletion",
        "general"
    ] = Field(
        description="The user's request category"
    )

    requires_tool: bool = Field(
        description="Whether the agent needed to use a tool"
    )

    response: str = Field(
        description="The final response to display to the user"
    )
