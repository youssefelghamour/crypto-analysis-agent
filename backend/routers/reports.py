"""Report endpoints"""
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select

from database.models import Report
from database.session import SessionLocal


router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("")
def list_reports(user_id: str = Query(min_length=1)):
    """List all reports belonging to a user"""

    with SessionLocal() as db:
        reports = db.scalars(
            select(Report)
            .where(Report.user_id == user_id)
            .order_by(Report.created_at.desc())
        ).all()

        return [
            {
                "id": str(report.id),
                "title": report.title,
                "thread_id": report.thread_id,
                "prompt": report.prompt,
                "created_at": report.created_at,
            }
            for report in reports
        ]
    

@router.get("/{report_id}")
def get_report(
    report_id: UUID,
    user_id: str = Query(min_length=1),
):
    """Retrieve a report belonging to a user"""

    with SessionLocal() as db:
        report = db.scalar(
            select(Report).where(
                Report.id == report_id,
                Report.user_id == user_id,
            )
        )

        if report is None:
            raise HTTPException(
                status_code=404,
                detail="Report not found.",
            )

        return {
            "id": str(report.id),
            "title": report.title,
            "prompt": report.prompt,
            "report_data": report.report_data,
            "created_at": report.created_at,
        }