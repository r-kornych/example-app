import secrets
from typing import Annotated

from fastapi import Header, status

from app.core.exceptions import BusinessError, PermissionDeniedError
from app.modules.processing.settings import get_processing_settings

BEARER_PREFIX = "Bearer "


async def require_worker_token(authorization: Annotated[str | None, Header()] = None) -> None:
    """Allow only workers holding the shared token. Fails closed when no token is configured."""
    expected_token = get_processing_settings().WORKER_TOKEN
    if expected_token is None:
        raise BusinessError("Processing API is not configured", status_code=status.HTTP_503_SERVICE_UNAVAILABLE)
    provided_token = authorization.removeprefix(BEARER_PREFIX) if authorization else ""
    if not secrets.compare_digest(provided_token.encode(), expected_token.get_secret_value().encode()):
        raise PermissionDeniedError("Invalid worker token")
