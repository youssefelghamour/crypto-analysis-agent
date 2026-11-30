"""Database persistence operations for agent interactions"""
from uuid import uuid4
from sqlalchemy import func, select
from database.models import Conversation, Report
from database.session import SessionLocal


def get_conversation_title(response, intent):
    """Extract a conversation/report title from the generated response"""

    # If the agent response is the report construct its title form the coin name
    if intent == "report" and isinstance(response, dict):
        coin_name = response.get("coin_name")
        if coin_name:
            return f"{coin_name} Market Report"

    # If the the response is text discussion the LLM usually adds a title in the first line
    if isinstance(response, str) and response.strip():
        first_line = response.strip().splitlines()[0].strip()
        # Remove common Markdown heading and bold formatting and use the first line as title
        title = first_line.lstrip("# ").strip("*").strip()

        if title:
            return title

    return "New Conversation"


def resolve_thread_id(thread_id, user_id):
    """Validate an existing conversation or generate a new thread ID"""

    with SessionLocal() as db:
        if thread_id:
            conversation = db.scalar(
                select(Conversation).where(
                    Conversation.thread_id == thread_id
                )
            )

            if conversation:
                # Make sure the current user is the owner of the conversation
                if conversation.user_id != user_id:
                    return None, False

                return thread_id, False

        return str(uuid4()), True


def persist_agent_result(
    user_id,
    thread_id,
    message,
    intent,
    response,
    is_new,
):
    """Persist conversation metadata and generated reports"""

    with SessionLocal() as db:
        # Create a new conversation in db
        if is_new:
            conversation = Conversation(
                thread_id=thread_id,
                user_id=user_id,
                title=get_conversation_title(response, intent),
            )
            db.add(conversation)
        else:
            # Update an existing conversation's udpated_at field
            conversation = db.scalar(
                select(Conversation).where(
                    Conversation.thread_id == thread_id,
                    Conversation.user_id == user_id,
                )
            )

            if conversation is None:
                raise ValueError("Conversation no longer exists.")

            conversation.updated_at = func.now()

        report_id = None
        # Create a new instance of the report response in the database
        if intent == "report" and isinstance(response, dict):
            report = Report(
                user_id=user_id,
                thread_id=thread_id,
                title=get_conversation_title(response, intent),
                prompt=message,
                report_data=response,
            )
            db.add(report)
            db.flush()
            report_id = str(report.id)

        db.commit()

        return report_id
