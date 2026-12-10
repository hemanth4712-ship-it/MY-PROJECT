from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.services.analytics_service import (
    export_operations_csv,
    export_operations_pdf,
    get_charts_data,
    get_overview_kpis,
)

router = APIRouter(prefix="/analytics", tags=["Analytics & Reports"])


@router.get("/overview")
def overview_kpis(
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    return get_overview_kpis(db)


@router.get("/charts")
def analytics_charts(
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    return get_charts_data(db)


@router.get("/export/csv")
def download_csv(
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    csv_text = export_operations_csv(db)
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="resq_ai_operations_report.csv"'},
    )


@router.get("/export/pdf")
def download_pdf(
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    pdf_bytes = export_operations_pdf(db)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="resq_ai_operations_report.pdf"'},
    )
