from datetime import datetime, timezone
from threading import Lock
from uuid import uuid4


# Temporary in-memory approval storage
approval_requests = []

approval_lock = Lock()


def create_approval_request(
    action_type: str,
    payload: dict,
    description: str
):
    approval = {
        "approval_id": str(uuid4()),
        "action_type": action_type,
        "payload": payload,
        "description": description,
        "status": "pending",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "resolved_at": None,
        "execution_result": None
    }

    with approval_lock:
        approval_requests.append(approval)

    return approval


def get_pending_approvals():
    with approval_lock:
        return [
            approval.copy()
            for approval in approval_requests
            if approval["status"] == "pending"
        ]


def get_approval(approval_id: str):
    with approval_lock:
        for approval in approval_requests:
            if approval["approval_id"] == approval_id:
                return approval.copy()

    return None


def reject_approval(approval_id: str):
    with approval_lock:
        for approval in approval_requests:
            if approval["approval_id"] == approval_id:
                if approval["status"] != "pending":
                    raise ValueError(
                        "This approval request has already been resolved."
                    )

                approval["status"] = "rejected"
                approval["resolved_at"] = (
                    datetime.now(timezone.utc).isoformat()
                )

                return approval.copy()

    raise ValueError("Approval request not found.")


def approve_task_deletion(approval_id: str):
    with approval_lock:
        approval = next(
            (
                item for item in approval_requests
                if item["approval_id"] == approval_id
            ),
            None
        )

        if approval is None:
            raise ValueError("Approval request not found.")

        if approval["status"] != "pending":
            raise ValueError(
                "This approval request has already been resolved."
            )

        if approval["action_type"] != "delete_task":
            raise ValueError("Unsupported approval action.")

        task_id = approval["payload"].get("task_id")

        # Import at execution time to avoid circular imports.
        from app.tools.task_tool import tasks

        task = next(
            (item for item in tasks if item["task_id"] == task_id),
            None
        )

        if task is None:
            raise ValueError("The requested task no longer exists.")

        tasks.remove(task)

        approval["status"] = "approved"
        approval["resolved_at"] = (
            datetime.now(timezone.utc).isoformat()
        )
        approval["execution_result"] = (
            f"Task '{task['title']}' was deleted successfully."
        )

        return approval.copy()


def approve_task_deletion(approval_id: str):
    with approval_lock:
        approval = next(
            (
                item for item in approval_requests
                if item["approval_id"] == approval_id
            ),
            None
        )

        if approval is None:
            raise ValueError("Approval request not found.")

        if approval["status"] != "pending":
            raise ValueError(
                "This approval request has already been resolved."
            )

        action_type = approval["action_type"]

        # Existing task deletion
        if action_type == "delete_task":
            task_id = approval["payload"].get("task_id")

            from app.tools.task_tool import tasks

            task = next(
                (item for item in tasks if item["task_id"] == task_id),
                None
            )

            if task is None:
                raise ValueError("The requested task no longer exists.")

            tasks.remove(task)

            execution_result = (
                f"Task '{task['title']}' was deleted successfully."
            )

        # New document deletion
        elif action_type == "delete_document":
            document_id = approval["payload"].get("document_id")

            if not document_id:
                raise ValueError("Document ID is missing.")

            from app.services.document_service import delete_document

            result = delete_document(document_id)

            execution_result = result["message"]

        else:
            raise ValueError("Unsupported approval action.")

        approval["status"] = "approved"
        approval["resolved_at"] = datetime.now(timezone.utc).isoformat()
        approval["execution_result"] = execution_result

        return approval.copy()
