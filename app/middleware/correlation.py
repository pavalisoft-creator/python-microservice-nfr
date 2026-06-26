"""Middleware that extracts or generates a correlation ID for every request."""

import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.core.logging import correlation_id_ctx

HEADER = "X-Correlation-ID"


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        cid = request.headers.get(HEADER, uuid.uuid4().hex)
        correlation_id_ctx.set(cid)
        response = await call_next(request)
        response.headers[HEADER] = cid
        return response
