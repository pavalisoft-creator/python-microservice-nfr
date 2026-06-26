"""Circuit breaker pattern using pybreaker, plus retry with tenacity."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import ParamSpec, TypeVar

import pybreaker
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

P = ParamSpec("P")
T = TypeVar("T")

_breakers: dict[str, pybreaker.CircuitBreaker] = {}


class CircuitBreakerListener(pybreaker.CircuitBreakerListener):
    def state_change(self, cb: pybreaker.CircuitBreaker, old_state: str, new_state: str) -> None:
        logger.warning("circuit_breaker_state_change", name=cb.name, old=old_state, new=new_state)

    def failure(self, cb: pybreaker.CircuitBreaker, exc: Exception) -> None:
        logger.error("circuit_breaker_failure", name=cb.name, error=str(exc))


def get_breaker(name: str = "default") -> pybreaker.CircuitBreaker:
    if name not in _breakers:
        settings = get_settings()
        _breakers[name] = pybreaker.CircuitBreaker(
            fail_max=settings.cb_fail_max,
            reset_timeout=settings.cb_reset_timeout,
            listeners=[CircuitBreakerListener()],
            name=name,
        )
    return _breakers[name]


def with_retry(
    max_attempts: int = 3,
    min_wait: float = 0.5,
    max_wait: float = 5.0,
) -> Callable[[Callable[P, Awaitable[T]]], Callable[P, Awaitable[T]]]:
    """Decorator that adds exponential-backoff retries to an async function."""

    def decorator(func: Callable[P, Awaitable[T]]) -> Callable[P, Awaitable[T]]:
        return retry(  # type: ignore[return-value]
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(multiplier=1, min=min_wait, max=max_wait),
            retry=retry_if_exception_type(Exception),
            reraise=True,
        )(func)

    return decorator
