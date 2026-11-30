import inspect
import json
import traceback
from collections.abc import Callable
from functools import wraps
from pathlib import Path
from typing import Any, NoReturn

from fastapi import status
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.core.logger import logger


class ApplicationError(Exception):
    """Unexpected technical error. Logged with context, never shown to the client as is."""

    def __init__(self, message: str, *, extra: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        logger.error(message + (f"\n{extra}" if extra else ""))

    def __str__(self) -> str:
        return self.message


class BusinessError(Exception):
    """Expected business rule violation, returned to the client as {'message': ...}."""

    status_code: int = status.HTTP_400_BAD_REQUEST

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code

    def __str__(self) -> str:
        return self.message


class NotFoundError(BusinessError):
    status_code = status.HTTP_404_NOT_FOUND


class ConflictError(BusinessError):
    status_code = status.HTTP_409_CONFLICT


class PermissionDeniedError(BusinessError):
    status_code = status.HTTP_403_FORBIDDEN


FOREIGN_KEY_VIOLATION_SQLSTATE = "23503"


def is_foreign_key_violation(error: IntegrityError) -> bool:
    """True when a row is still referenced by another table (PostgreSQL RESTRICT / NO ACTION)."""
    return getattr(error.orig, "sqlstate", None) == FOREIGN_KEY_VIOLATION_SQLSTATE


def raise_business_error(message: str, *, status_code: int | None = None) -> NoReturn:
    raise BusinessError(message, status_code=status_code)


async def business_exception_handler(_request: Request, exc: BusinessError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"message": exc.message})


def _to_json(value: Any) -> str:
    if isinstance(value, BaseModel):
        return value.model_dump_json()
    return json.dumps(value, default=str)


def _describe_call(wrapped: Callable[..., Any], error: Exception, args: tuple, kwargs: dict) -> str | None:
    stack = traceback.extract_tb(error.__traceback__)
    if not stack:
        return None
    frame = stack[-1]
    file_path = Path(frame.filename)
    try:
        file_name = str(file_path.relative_to(Path.cwd()))
    except ValueError:
        file_name = str(file_path)
        if "site-packages" in file_name:
            file_name = "site-packages" + file_name.split("site-packages", 1)[-1]

    method_name = wrapped.__qualname__
    call_arguments = [_to_json(argument) for argument in args[1:]] if args else []
    call_arguments += [f"{key}: {_to_json(value)}" for key, value in kwargs.items()]
    return f"Call: {method_name} ({file_name}: {frame.lineno}).\nArgs: {', '.join(call_arguments)}"


def catch_errors[**ParamsT, ResultT](wrapped: Callable[ParamsT, ResultT]) -> Callable[ParamsT, ResultT]:
    """Log unexpected errors with call context; business errors pass through untouched."""

    if inspect.iscoroutinefunction(wrapped):

        @wraps(wrapped)
        async def async_wrapper(*args: ParamsT.args, **kwargs: ParamsT.kwargs) -> ResultT:
            try:
                return await wrapped(*args, **kwargs)
            except BusinessError:
                raise
            except Exception as error:
                ApplicationError(f"{type(error).__name__}: {error}", extra=_describe_call(wrapped, error, args, kwargs))
                raise

        return async_wrapper

    @wraps(wrapped)
    def sync_wrapper(*args: ParamsT.args, **kwargs: ParamsT.kwargs) -> ResultT:
        try:
            return wrapped(*args, **kwargs)
        except BusinessError:
            raise
        except Exception as error:
            ApplicationError(f"{type(error).__name__}: {error}", extra=_describe_call(wrapped, error, args, kwargs))
            raise

    return sync_wrapper
