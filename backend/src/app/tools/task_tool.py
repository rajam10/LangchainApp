
from datetime import date
from uuid import uuid4

from langchain.tools import tool

from app.db.database import SessionLocal
from app.models.task import Task
from app.services.approval_service import create_approval_request


@tool
def create_task(title: str, description: str = "", due_date: str = "") -> str:
    """
    Create a task for the user.
    Use this tool when the user explicitly asks to create, add, or save a task.
    due_date should be an ISO date such as 2026-12-10 when the user provides a date.
    Do not invent a due date.
    """
    title = title.strip()

    if not title:
        return "Task title cannot be empty."

    if len(title) > 200:
        return "Task title is too long."

    if len(description) > 2000:
        return "Task description is too long."

    parsed_due_date = None

    if due_date:
        try:
            parsed_due_date = date.fromisoformat(due_date)
        except ValueError:
            return "Invalid due date. Use YYYY-MM-DD."

    db = SessionLocal()

    try:
        task = Task(
            id=str(uuid4()),
            title=title,
            description=description,
            due_date=parsed_due_date,
            status="pending",
        )

        db.add(task)
        db.commit()
        db.refresh(task)

        due_date_text = (
            task.due_date.isoformat()
            if task.due_date
            else "Not specified"
        )

        return (
            "Task created successfully.\n"
            f"Task ID: {task.id}\n"
            f"Title: {task.title}\n"
            f"Status: {task.status}\n"
            f"Due date: {due_date_text}"
        )

    except Exception:
        db.rollback()
        return "Failed to create the task. Please try again."

    finally:
        db.close()


@tool
def list_tasks() -> str:
    """List all tasks created by the user."""

    db = SessionLocal()

    try:
        tasks = (
            db.query(Task)
            .order_by(Task.created_at.desc())
            .all()
        )

        if not tasks:
            return "There are currently no tasks."

        results = []

        for task in tasks:
            due_date_text = (
                task.due_date.isoformat()
                if task.due_date
                else "Not specified"
            )

            results.append(
                f"Task ID: {task.id}\n"
                f"Title: {task.title}\n"
                f"Description: {task.description or 'No description'}\n"
                f"Due date: {due_date_text}\n"
                f"Status: {task.status}"
            )

        return "\n\n".join(results)

    except Exception:
        return "Failed to retrieve tasks. Please try again."

    finally:
        db.close()


@tool
def request_task_deletion(task_id: str) -> str:
    """
    Request deletion of an existing task.
    Never delete a task directly. Deletion requires user approval.
    """

    db = SessionLocal()

    try:
        task = db.get(Task, task_id)

        if task is None:
            return "Task not found. No deletion request was created."

        task_title = task.title

    except Exception:
        return "Failed to retrieve the task. Please try again."

    finally:
        db.close()

    try:
        approval = create_approval_request(
            action_type="delete_task",
            payload={"task_id": task_id},
            description=f"Delete task: {task_title}",
        )

        return (
            "Deletion approval requested successfully.\n"
            f"Approval ID: {approval['approval_id']}\n"
            f"Task: {task_title}\n"
            "The task has NOT been deleted. "
            "It will only be deleted after approval."
        )

    except Exception:
        return "Failed to create the deletion approval request."
