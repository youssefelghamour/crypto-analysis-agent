"""Conversation endpoints"""
from fastapi import APIRouter, HTTPException, Query, Request
import json
from sqlalchemy import delete, select

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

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
    pending_activities = []
    for message in state.values.get("messages", []):
        if isinstance(message, HumanMessage):
            role = "user"

        elif isinstance(message, AIMessage):
            # Skip internal tool calls and empty assistant messages
            if message.tool_calls or not message.content:
                continue

            role = "assistant"

        else:
            continue

        if message.additional_kwargs.get("intent") == "report":
            message.content = json.loads(message.content)

        messages.append({
            "role": role,
            "content": message.content,
            "intent": message.additional_kwargs.get("intent"),
        })

        """ Include tool calls inthe response to diplsay in the activity
        if isinstance(message, HumanMessage):
            messages.append({
                "role": "user",
                "content": message.content,
            })

        elif isinstance(message, AIMessage):
            # Remember the tools requested by the assistant for each prompt
            for tool_call in message.tool_calls:
                pending_activities.append({
                    "id": tool_call["id"],
                    "name": tool_call["name"],
                    "status": "running",
                })

            # Only add assistant messages that contain an actual response
            if message.content:
                messages.append({
                    "role": "assistant",
                    "content": message.content,
                    "intent": message.additional_kwargs.get("intent"),
                    "activities": pending_activities,
                })

                pending_activities = []

        elif isinstance(message, ToolMessage):
            # Mark the matching tool as completed or failed
            for activity in pending_activities:
                if activity["id"] == message.tool_call_id:
                    activity["status"] = getattr(
                        message, "status", "success"
                    )
                    break
        """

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