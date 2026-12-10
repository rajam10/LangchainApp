
from datetime import datetime, timezone
from uuid import uuid4
from app.services.approval_service import create_approval_request


from langchain.tools import tool


# Temporary in-memory storage
tasks = []


@tool
def create_task(
    title: str,
    description: str = "",
    due_date: str = ""
) -> str:
    """
    Create a task for the user.

    Use this tool when the user explicitly asks
    to create, add, or save a task.

    due_date should be an ISO date such as 2026-12-10
    when the user provides a date.
    Do not invent a due date.
    """

    title = title.strip()

    if not title:
        return "Task title cannot be empty."

    if len(title) > 200:
        return "Task title is too long."

    if len(description) > 2000:
        return "Task description is too long."

    if due_date:

        try:
            datetime.strptime(
                due_date,
                "%Y-%m-%d"
            )

        except ValueError:
            return "Invalid due date. Use YYYY-MM-DD."

    task = {
        "task_id": str(uuid4()),
        "title": title,
        "description": description,
        "due_date": due_date or None,
        "status": "pending",
        "created_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    tasks.append(task)

    return (
        "Task created successfully. "
        f"Task ID: {task['task_id']}. "
        f"Title: {task['title']}. "
        f"Status: {task['status']}."
    )



@tool
def list_tasks() -> str:
    """
    List the tasks currently stored in the application.

    Use this tool when the user asks to see,
    review, or list their created tasks.
    """

    if not tasks:
        return "There are currently no tasks."

    results = []

    for task in tasks:

        results.append(
            f"""
            Task ID: {task['task_id']}
            Title: {task['title']}
            Description: {task['description']}
            Due date: {task['due_date'] or 'Not specified'}
            Status: {task['status']}
            """
        )

    return "\n\n".join(results)

@tool
def request_task_deletion(task_id: str) -> str:
    """
    Request deletion of an existing task.

    This tool NEVER deletes a task directly.
    It creates a pending approval request.
    The task is deleted only after the user approves
    the request through the approval API.
    """

    task = next(
        (item for item in tasks if item["task_id"] == task_id),
        None
    )

    if task is None:
        return "Task not found. No deletion request was created."

    approval = create_approval_request(
        action_type="delete_task",
        payload={
            "task_id": task_id
        },
        description=(
            f"Delete task: {task['title']}"
        )
    )

    return (
        "Deletion approval requested successfully. "
        f"Approval ID: {approval['approval_id']}. "
        "The task has NOT been deleted. "
        "It will only be deleted after user approval."
    )
