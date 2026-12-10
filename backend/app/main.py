from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.core.rate_limit import RateLimitMiddleware
from app.seed import seed_database


def init_db_and_seed() -> None:
    """Create tables if needed and ensure initial operational baseline is seeded."""
    import app.models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db_and_seed()
    yield


def create_app() -> FastAPI:
    """Instantiate and configure the RESQ AI FastAPI application."""
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        description="Autonomous Emergency Response & Intelligent Supply Chain Swarm API",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    application.add_middleware(RateLimitMiddleware, requests_per_minute=settings.rate_limit_requests_per_minute)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(api_router, prefix=settings.api_v1_prefix)
    return application


app = create_app()
