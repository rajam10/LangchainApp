
from typing import Any, Optional
from pydantic import BaseModel


class ApprovalResponse(BaseModel):
    approval_id: str
    action_type: str
    payload: dict[str, Any]
    description: str
    status: str
    created_at: str
    resolved_at: Optional[str] = None
    execution_result: Optional[str] = None


class PendingApprovalResponse(BaseModel):
    total: int
    approvals: list[ApprovalResponse]
