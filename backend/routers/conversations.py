"""Conversation endpoints"""
from fastapi import APIRouter, HTTPException, Query, Request
from sqlalchemy import delete, select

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
    user_id: str = Query(min_length=1),
):
    """Retrieve one conversation with its reports"""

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

        return {
            "thread_id": conversation.thread_id,
            "user_id": conversation.user_id,
            "title": conversation.title,
            "created_at": conversation.created_at,
            "updated_at": conversation.updated_at,
            "reports": [
                {
                    "id": str(report.id),
                    "title": report.title,
                    "prompt": report.prompt,
                    "created_at": report.created_at,
                }
                for report in conversation.reports
            ],
        }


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