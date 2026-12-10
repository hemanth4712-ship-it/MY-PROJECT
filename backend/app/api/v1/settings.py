from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.system import AuditLog
from app.models.user import User
from app.schemas.operations import AuditLogOut

router = APIRouter(prefix="/settings", tags=["Settings & Audit"])


@router.get("/system")
def get_system_status(
    _user: User = Depends(get_current_user),
) -> dict:
    settings = get_settings()
    return {
        "app_name": settings.app_name,
        "environment": settings.app_env,
        "database_backend": "sqlite" if settings.is_sqlite else "postgresql",
        "gemini_configured": bool(settings.gemini_api_key),
        "gemini_model": settings.gemini_model,
        "openweather_configured": bool(settings.openweather_api_key),
        "osrm_base_url": settings.osrm_base_url,
        "rate_limit_rpm": settings.rate_limit_requests_per_minute,
        "human_approval_required": True,
    }


@router.get("/audit-logs", response_model=list[AuditLogOut])
def list_audit_logs(
    limit: int = Query(default=100, le=300),
    _user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> list[AuditLog]:
    return db.query(AuditLog).order_by(AuditLog.id.desc()).limit(limit).all()
