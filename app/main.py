"""FastAPI application factory with all NFR middleware and routes wired up."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from sqlalchemy import text

from app.api import auth, health, items
from app.api.schemas import ErrorResponse
from app.core.config import get_settings
from app.core.logging import get_logger, setup_logging
from app.db.session import engine
from app.middleware.correlation import CorrelationIdMiddleware
from app.middleware.request_logging import RequestLoggingMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.models.base import Base

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Startup/shutdown lifecycle — create tables and verify connectivity."""
    settings = get_settings()
    setup_logging(log_level=settings.log_level, json_output=settings.environment != "development")
    logger.info("app_startup", version=settings.app_version, env=settings.environment)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(text("SELECT 1"))
    logger.info("database_ready")

    yield

    await engine.dispose()
    logger.info("app_shutdown")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Python microservice demonstrating comprehensive Non-Functional Requirements (NFRs): "
            "structured logging, correlation IDs, health checks, Prometheus metrics, "
            "rate limiting, circuit breaker, JWT auth, caching, connection pooling, "
            "security headers, and Kubernetes-ready deployment."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # --- Rate Limiter ---
    if settings.rate_limit_enabled:
        limiter = Limiter(key_func=get_remote_address, default_limits=[settings.rate_limit_default])
        app.state.limiter = limiter
        app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    # --- Prometheus Metrics ---
    if settings.metrics_enabled:
        from prometheus_fastapi_instrumentator import Instrumentator

        Instrumentator(
            should_group_status_codes=True,
            should_ignore_untemplated=True,
            excluded_handlers=["/health", "/ready", "/metrics"],
        ).instrument(app).expose(app, endpoint="/metrics", include_in_schema=True)

    # --- CORS ---
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # --- Custom Middleware (order matters: outermost first) ---
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(CorrelationIdMiddleware)

    # --- Exception Handlers ---
    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        from app.core.logging import get_correlation_id

        logger.exception("unhandled_exception", path=request.url.path, error=str(exc))
        return JSONResponse(
            status_code=500,
            content=ErrorResponse(
                detail="Internal server error",
                correlation_id=get_correlation_id(),
            ).model_dump(),
        )

    # --- Routes ---
    app.include_router(health.router)
    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(items.router, prefix="/api/v1")

    return app


app = create_app()
