
from datetime import datetime
from uuid import uuid4

from sqlalchemy import select

from app.db.database import SessionLocal
from app.models.approval import ApprovalRequest


def _approval_to_dict(approval: ApprovalRequest) -> dict:
    """Convert a SQLAlchemy approval model into the existing API response format."""

    return {
        "approval_id": approval.id,
        "action_type": approval.action_type,
        "payload": approval.payload,
        "description": approval.description,
        "status": approval.status,
        "created_at": approval.created_at.isoformat(),
        "resolved_at": (
            approval.resolved_at.isoformat()
            if approval.resolved_at
            else None
        ),
        "execution_result": approval.execution_result,
    }


def create_approval_request(
    action_type: str,
    payload: dict,
    description: str,
) -> dict:
    """Create and persist a new approval request."""

    db = SessionLocal()

    try:
        approval = ApprovalRequest(
            id=str(uuid4()),
            action_type=action_type,
            payload=payload,
            description=description,
            status="pending",
        )

        db.add(approval)
        db.commit()
        db.refresh(approval)

        return _approval_to_dict(approval)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_pending_approvals() -> list[dict]:
    """Return all pending approval requests."""

    db = SessionLocal()

    try:
        statement = (
            select(ApprovalRequest)
            .where(ApprovalRequest.status == "pending")
            .order_by(ApprovalRequest.created_at.desc())
        )

        approvals = db.scalars(statement).all()

        return [_approval_to_dict(item) for item in approvals]

    finally:
        db.close()


def get_approval(approval_id: str) -> dict | None:
    """Retrieve an approval request by ID."""

    db = SessionLocal()

    try:
        approval = db.get(ApprovalRequest, approval_id)

        if approval is None:
            return None

        return _approval_to_dict(approval)

    finally:
        db.close()


def reject_approval(approval_id: str) -> dict:
    """Reject a pending approval request."""

    db = SessionLocal()

    try:
        statement = (
            select(ApprovalRequest)
            .where(ApprovalRequest.id == approval_id)
            .with_for_update()
        )

        approval = db.scalar(statement)

        if approval is None:
            raise ValueError("Approval request not found.")

        if approval.status != "pending":
            raise ValueError(
                f"Approval request is already {approval.status}."
            )

        approval.status = "rejected"
        approval.resolved_at = datetime.utcnow()
        approval.execution_result = "Request rejected by user."

        db.commit()
        db.refresh(approval)

        return _approval_to_dict(approval)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def approve_task_deletion(approval_id: str) -> dict:
    """
    Approve and execute a supported deletion request.

    Supports:
    - delete_task
    - delete_document

    The approval is marked approved only after execution succeeds.
    """

    db = SessionLocal()

    try:
        statement = (
            select(ApprovalRequest)
            .where(ApprovalRequest.id == approval_id)
            .with_for_update()
        )

        approval = db.scalar(statement)

        if approval is None:
            raise ValueError("Approval request not found.")

        if approval.status != "pending":
            raise ValueError(
                f"Approval request is already {approval.status}."
            )

        if approval.action_type == "delete_task":
            from app.models.task import Task

            task_id = approval.payload.get("task_id")

            if not task_id:
                raise ValueError("Task ID is missing from approval payload.")

            task = db.get(Task, task_id)

            if task is None:
                raise ValueError("Task no longer exists.")

            task_title = task.title

            db.delete(task)

            execution_result = (
                f"Task '{task_title}' deleted successfully."
            )

        elif approval.action_type == "delete_document":
            document_id = approval.payload.get("document_id")

            if not document_id:
                raise ValueError(
                    "Document ID is missing from approval payload."
                )

            from app.services.document_service import delete_document

            result = delete_document(document_id)

            if not result or result.get("success") is False:
                raise ValueError(
                    (result or {}).get(
                        "message",
                        "Document deletion failed."
                    )
                )

            execution_result = result.get(
                "message",
                "Document deleted successfully."
            )

        else:
            raise ValueError(
                f"Unsupported approval action: {approval.action_type}"
            )

        approval.status = "approved"
        approval.resolved_at = datetime.utcnow()
        approval.execution_result = execution_result

        db.commit()
        db.refresh(approval)

        return _approval_to_dict(approval)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
