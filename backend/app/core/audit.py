from typing import Any, Optional

from sqlalchemy.orm import Session

from app.models.system import AuditLog
from app.models.user import User


def write_audit_log(
    db: Session,
    *,
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    user: Optional[User] = None,
    details: Optional[dict[str, Any]] = None,
    ip_address: str = "127.0.0.1",
) -> AuditLog:
    """Record an immutable audit trail entry for security and governance."""
    entry = AuditLog(
        user_id=user.id if user else None,
        actor_email=user.email if user else "system",
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id is not None else None,
        details_json=details or {},
        ip_address=ip_address,
    )
    db.add(entry)
    return entry
