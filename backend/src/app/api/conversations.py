
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db

from app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse,
    ConversationDetailResponse,
    ConversationListResponse,
    ConversationDeleteResponse
)

from app.services.conversation_service import (
    create_conversation,
    get_conversations,
    get_conversation,
    delete_conversation
)


router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"]
)


@router.post(
    "",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_conversation(
    request: ConversationCreate,
    db: Session = Depends(get_db)
):
    return create_conversation(
        db=db,
        title=request.title
    )


@router.get(
    "",
    response_model=ConversationListResponse
)
def list_all_conversations(
    db: Session = Depends(get_db)
):
    conversations = get_conversations(db)

    return {
        "total": len(conversations),
        "conversations": conversations
    }


@router.get(
    "/{conversation_id}",
    response_model=ConversationDetailResponse
)
def get_conversation_details(
    conversation_id: str,
    db: Session = Depends(get_db)
):
    conversation = get_conversation(
        db=db,
        conversation_id=conversation_id
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return conversation


@router.delete(
    "/{conversation_id}",
    response_model=ConversationDeleteResponse
)
def remove_conversation(
    conversation_id: str,
    db: Session = Depends(get_db)
):
    deleted = delete_conversation(
        db=db,
        conversation_id=conversation_id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "message": "Conversation deleted successfully.",
        "conversation_id": conversation_id
    }
