
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from datetime import datetime, timezone
from uuid import uuid4


from app.models.conversation import Conversation
from app.models.message import Message

def create_conversation(
    db: Session,
    title: str = "New conversation"
):
    conversation = Conversation(
        id=str(uuid4()),
        title=title
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


def get_conversations(db: Session):
    statement = (
        select(Conversation)
        .order_by(Conversation.updated_at.desc())
    )

    return list(db.scalars(statement).all())


def get_conversation(
    db: Session,
    conversation_id: str
):
    statement = (
        select(Conversation)
        .options(selectinload(Conversation.messages))
        .where(Conversation.id == conversation_id)
    )

    return db.scalar(statement)


def delete_conversation(
    db: Session,
    conversation_id: str
):
    conversation = db.get(
        Conversation,
        conversation_id
    )

    if conversation is None:
        return False

    db.delete(conversation)
    db.commit()

    return True


def add_message(db, conversation_id, role, content):
    conversation = db.get(Conversation, conversation_id)

    if conversation is None:
        raise ValueError("Conversation not found.")

    message = Message(
        id=str(uuid4()),
        conversation_id=conversation_id,
        role=role,
        content=content,
    )

    # Automatically generate a title from the first user message.
    if role == "user" and conversation.title == "New conversation":
        title = " ".join(content.split())

        if len(title) > 50:
            title = title[:47].rstrip() + "..."

        conversation.title = title

    conversation.updated_at = datetime.utcnow()

    db.add(message)
    db.commit()
    db.refresh(message)

    return message


# def add_message(
#     db: Session,
#     conversation_id: str,
#     role: str,
#     content: str
# ):
#     conversation = db.get(Conversation, conversation_id)

#     if conversation is None:
#         raise ValueError("Conversation not found.")

#     message = Message(
#         id=str(uuid4()),
#         conversation_id=conversation_id,
#         role=role,
#         content=content
#     )

#     conversation.updated_at = datetime.now(timezone.utc)

#     db.add(message)
#     db.commit()
#     db.refresh(message)

#     return message


def get_conversation_messages(
    db: Session,
    conversation_id: str
):
    statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
    )

    return list(db.scalars(statement).all())
