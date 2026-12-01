"""Conversation endpoints"""
from fastapi import APIRouter, HTTPException, Query, Request
from sqlalchemy import delete, select

from langchain_core.messages import HumanMessage, AIMessage

from database.models import Conversation, Report
from database.session import SessionLocal


router = APIRouter(prefix="/conversations", tags=["Conversations"])


@router.get("")
def list_conversations(user_id: str = Query(min_length=1)):
    """List conversations belonging to a user"""

    with SessionLocal() as db:
        conversations = db.scalars(
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
        ).all()

        return conversations


@router.get("/{thread_id}")
def get_conversation(
    thread_id: str,
    request: Request,
    user_id: str = Query(min_length=1),
):
    """Retrieve one conversation with its messages & reports from LangGraph checkpoints"""

    with SessionLocal() as db:
        conversation = db.scalar(
            select(Conversation).where(
                Conversation.thread_id == thread_id,
                Conversation.user_id == user_id,
            )
        )

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found.",
            )

    # Retrieve the conversation's latest state from LangGraph using its thread_id
    state = request.app.state.agent.get_state(
        {"configurable": {"thread_id": thread_id}}
    )

    messages = []

    # Convert messages into the format expected by the frontend
    for message in state.values.get("messages", []):
        if isinstance(message, HumanMessage):
            role = "user"
        elif isinstance(message, AIMessage):
            role = "assistant"
        else:
            continue

        messages.append({
            "role": role,
            "content": message.content,
        })

    return {"thread_id": thread_id, "messages": messages}


@router.delete("/{thread_id}")
def delete_conversation(
    thread_id: str,
    request: Request,
    user_id: str = Query(min_length=1),
):
    """Delete a conversation, its reports, and its LangGraph checkpoints"""

    with SessionLocal() as db:
        conversation = db.scalar(
            select(Conversation).where(
                Conversation.thread_id == thread_id,
                Conversation.user_id == user_id,
            )
        )

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found.",
            )

        # Delete LangGraph checkpoint data for this thread
        request.app.state.checkpointer.delete_thread(thread_id)

        # Delete associated reports and conversation metadata
        db.execute(
            delete(Report).where(Report.thread_id == thread_id)
        )
        db.delete(conversation)
        db.commit()

        return {"message": "Conversation deleted."}