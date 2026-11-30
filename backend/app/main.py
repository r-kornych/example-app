from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi_pagination import add_pagination
from starlette.middleware.cors import CORSMiddleware

from app.core.db import DatabaseManager
from app.core.exceptions import BusinessError, business_exception_handler
from app.core.logger import logger, setup_logging
from app.core.settings import Settings, get_settings
from app.modules_registry import INSTALLED_MODULES


def build_lifespan(settings: Settings):
    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncGenerator[None]:
        await DatabaseManager.setup(settings)
        logger.info("Started with modules: {}", ", ".join(module.name for module in INSTALLED_MODULES))
        try:
            yield
        finally:
            await DatabaseManager.stop()

    return lifespan


def build_api_router(settings: Settings) -> APIRouter:
    api_router = APIRouter(prefix=settings.API_PREFIX)
    for module in INSTALLED_MODULES:
        api_router.include_router(module.router)
    return api_router


def add_cors(application: FastAPI, settings: Settings) -> None:
    """Allow only explicitly listed origins; credentials are never combined with a wildcard."""
    if not settings.CORS_ALLOWED_ORIGINS:
        return
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )


def create_app(settings: Settings | None = None) -> FastAPI:
    """Application factory: run with 'uvicorn app.main:create_app --factory'."""
    settings = settings or get_settings()
    setup_logging(settings)
    application = FastAPI(
        title="OCR Platform API",
        debug=settings.DEBUG,
        redirect_slashes=False,
        lifespan=build_lifespan(settings),
        exception_handlers={BusinessError: business_exception_handler},
    )
    application.state.settings = settings
    add_cors(application, settings)
    application.include_router(build_api_router(settings))
    add_pagination(application)

    @application.get("/health", tags=["Health"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return application
