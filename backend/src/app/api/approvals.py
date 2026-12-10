
import logging

from fastapi import APIRouter, HTTPException

from app.schemas.approval import (
    ApprovalResponse,
    PendingApprovalResponse
)

from app.services.approval_service import (
    get_pending_approvals,
    approve_task_deletion,
    reject_approval
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/approvals",
    tags=["Approvals"]
)


@router.get(
    "/pending",
    response_model=PendingApprovalResponse
)
def list_pending_approvals():

    approvals = get_pending_approvals()

    return {
        "total": len(approvals),
        "approvals": approvals
    }


@router.post(
    "/{approval_id}/approve",
    response_model=ApprovalResponse
)
def approve_request(approval_id: str):

    try:
        approval = approve_task_deletion(approval_id)
        return approval

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    except Exception:
        logger.exception("Approval execution failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to execute the approved action."
        )


@router.post(
    "/{approval_id}/reject",
    response_model=ApprovalResponse
)
def reject_request(approval_id: str):

    try:
        approval = reject_approval(approval_id)
        return approval

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    except Exception:
        logger.exception("Approval rejection failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to reject the approval request."
        )
