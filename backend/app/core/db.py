from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends
from sqlalchemy import MetaData
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.settings import Settings

naming_convention = {
    "all_column_names": lambda constraint, _table: "_".join(
        [column.name for column in constraint.columns.values()],
    ),
    "ix": "ix__%(table_name)s__%(all_column_names)s",
    "uq": "uq__%(table_name)s__%(all_column_names)s",
    "ck": "ck__%(table_name)s__%(constraint_name)s",
    "fk": "fk__%(table_name)s__%(all_column_names)s__%(referred_table_name)s",
    "pk": "pk__%(table_name)s",
}


class Base(DeclarativeBase):
    """Base class for all ORM models of every module."""

    metadata = MetaData(naming_convention=naming_convention)


class DatabaseManager:
    """Manager for a single async database engine and sessionmaker."""

    engine = None
    session_maker: async_sessionmaker[AsyncSession] | None = None

    @classmethod
    async def setup(cls, settings: Settings, *, echo: bool = False) -> None:
        cls.engine = create_async_engine(
            settings.DATABASE_URL,
            connect_args={"server_settings": {"options": "-c timezone=UTC"}},
            echo=echo,
        )
        cls.session_maker = async_sessionmaker(bind=cls.engine, class_=AsyncSession, expire_on_commit=False)

    @classmethod
    async def stop(cls) -> None:
        if cls.engine is not None:
            await cls.engine.dispose()
            cls.engine = None
            cls.session_maker = None


@asynccontextmanager
async def session_scope() -> AsyncGenerator[AsyncSession]:
    """Unit of work: commit once if the block succeeds, roll back on any error.

    Services never commit; whoever opens the scope (an HTTP request, a scheduled job) owns the transaction.
    """
    if DatabaseManager.session_maker is None:
        msg = "Database engine is not initialized. Call DatabaseManager.setup() first."
        raise RuntimeError(msg)

    session = DatabaseManager.session_maker()
    try:
        yield session
        await session.commit()
    except BaseException:
        await session.rollback()
        raise
    finally:
        await session.close()


async def get_db() -> AsyncGenerator[AsyncSession]:
    """FastAPI dependency: one unit of work per request, shared by all services of that request."""
    async with session_scope() as session:
        yield session


# scope="function" commits before the response is sent, so a failed commit never returns a success status
DbSession = Annotated[AsyncSession, Depends(get_db, scope="function")]
