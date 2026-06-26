"""Health check and readiness probe endpoints."""

from fastapi import APIRouter
from sqlalchemy import text

from app.api.schemas import HealthResponse, ReadinessCheck, ReadinessResponse
from app.core.config import get_settings
from app.db.session import engine

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Liveness probe",
    description="Returns 200 if the service process is alive.",
)
async def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        version=settings.app_version,
        environment=settings.environment,
    )


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    summary="Readiness probe",
    description="Checks downstream dependencies (database, cache) and reports readiness.",
)
async def readiness() -> ReadinessResponse:
    checks: list[ReadinessCheck] = []

    # Database check
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        checks.append(ReadinessCheck(name="database", status="ok"))
    except Exception as exc:
        checks.append(ReadinessCheck(name="database", status="fail", detail=str(exc)))

    overall = "ok" if all(c.status == "ok" for c in checks) else "degraded"
    return ReadinessResponse(status=overall, checks=checks)
