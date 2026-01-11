from typing import Optional
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    RetryError
)
import httpx
from app.core.config import settings
from app.core.exceptions import (
    ShipEngineConnectionException,
    ShipEngineRateLimitException,
    ShipEngineServerException,
)


def create_shipengine_retry_decorator(
    max_retries: Optional[int] = None,
    backoff: Optional[float] = None,
    max_delay: Optional[float] = None
):
    return retry(
        stop=stop_after_attempt(max_retries or settings.shipengine_max_retries),
        wait=wait_exponential(
            multiplier=backoff or settings.shipengine_retry_backoff,
            max=max_delay or settings.shipengine_retry_max_delay
        ),
        retry=retry_if_exception_type((
            httpx.RequestError,
            ShipEngineConnectionException,
            ShipEngineRateLimitException,
            ShipEngineServerException,
        )),
        reraise=True
    )


def handle_retry_error(e: RetryError, default_exception: Optional[Exception] = None) -> None:
    last_exception = e.last_attempt.exception()
    if last_exception:
        raise last_exception
    
    if default_exception:
        raise default_exception
    
    raise ShipEngineConnectionException(
        "All retry attempts exhausted. Please try again later"
    )

