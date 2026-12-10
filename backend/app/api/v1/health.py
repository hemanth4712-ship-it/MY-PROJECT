from datetime import datetime, timezone

from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check() -> dict:
    """Return service health, configuration mode, and UTC timestamp."""
    settings = get_settings()
    return {
        "status": "healthy",
        "service": settings.app_name,
        "environment": settings.app_env,
        "database_backend": "sqlite" if settings.is_sqlite else "postgresql",
        "ai_provider_configured": bool(settings.gemini_api_key),
        "weather_feed_configured": bool(settings.openweather_api_key),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
