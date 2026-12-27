from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.routes import router as api_v1_router
from app.core.config import settings
from app.db.database import Base, SessionLocal, engine
from app.db.models import SyncRun
from app.services.aws.mock_provider import run_mock_sync


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    if settings.app_mode == "mock":
        db = SessionLocal()
        try:
            if db.query(SyncRun).first() is None:
                run_mock_sync(db, scenario="safe")
        finally:
            db.close()
    yield


app = FastAPI(
    title="AWS Billing & Cloud Monitoring Dashboard API",
    version="0.2.0",
    description="Local-first FinOps & AWS Free Tier monitoring API.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_v1_router)


@app.get("/api/v1/health")
def health_check() -> dict[str, str]:
    """Basic health check endpoint."""
    return {
        "status": "ok",
        "mode": settings.app_mode,
        "version": "0.2.0",
    }
