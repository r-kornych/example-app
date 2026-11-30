from collections.abc import Sequence
from typing import Any
from uuid import UUID

from fastapi_filter.contrib.sqlalchemy import Filter
from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import apaginate
from sqlalchemy import Delete, Insert, Select, Update, and_, asc, delete, desc, func, insert, inspect, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import Base

FilterParams = dict[str, Any | tuple[str, Any]]
OrderParams = dict[str, str]


class SQLAlchemyRepository[ModelT: Base]:
    """Base CRUD repository with filtering, ordering and pagination."""

    model: type[ModelT]

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self._has_preloads: bool | None = None

    @property
    def has_preloads(self) -> bool:
        """Check whether the model has eagerly loaded relationships."""
        if self._has_preloads is None:
            mapper = inspect(self.model)
            self._has_preloads = any(
                relationship.lazy in ("joined", "selectin", "subquery", "immediate")
                for relationship in mapper.relationships
            )
        return self._has_preloads

    def _build_where_clause(self, *, filter_params: FilterParams) -> list:
        where_clause = []
        for field_name, field_value in filter_params.items():
            column = getattr(self.model, field_name)
            if isinstance(field_value, tuple | list):
                operator, *values = field_value
            else:
                operator = "eq"
                values = [field_value]

            operator = operator.lower()
            if operator == "eq":
                where_clause.append(column == values[0])
            elif operator == "!eq":
                where_clause.append(column != values[0])
            elif operator == "gt":
                where_clause.append(column > values[0])
            elif operator == "ge":
                where_clause.append(column >= values[0])
            elif operator == "lt":
                where_clause.append(column < values[0])
            elif operator == "le":
                where_clause.append(column <= values[0])
            elif operator == "in":
                where_clause.append(column.in_(values[0]))
            elif operator == "!in":
                where_clause.append(~column.in_(values[0]))
            elif operator == "like":
                where_clause.append(column.like(values[0]))
            elif operator == "!like":
                where_clause.append(~column.like(values[0]))
            elif operator == "ilike":
                where_clause.append(column.ilike(values[0]))
            elif operator == "!ilike":
                where_clause.append(~column.ilike(values[0]))
            elif operator == "between":
                where_clause.append(column.between(values[0], values[1]))
            elif operator == "!between":
                where_clause.append(~column.between(values[0], values[1]))
            elif operator == "null":
                where_clause.append(column.is_(None))
            elif operator == "!null":
                where_clause.append(column.is_not(None))
            else:
                msg = f"Unknown operator '{operator}'"
                raise ValueError(msg)

        return where_clause

    def _build_order_clause(self, *, order_params: OrderParams) -> list:
        order_clause = []
        for field_name, direction in order_params.items():
            column = getattr(self.model, field_name, None)
            if column is None:
                msg = f"Unknown column '{field_name}'"
                raise ValueError(msg)
            is_descending = direction.lower() == "desc" or direction == "-"
            order_clause.append(desc(column) if is_descending else asc(column))
        return order_clause

    def _init_query(
        self,
        *,
        filter_params: FilterParams | None = None,
        order_params: OrderParams | None = None,
        operation: Select | Insert | Update | Delete | None = None,
    ) -> Select | Insert | Update | Delete:
        where_clause = self._build_where_clause(filter_params=filter_params or {})
        order_clause = self._build_order_clause(order_params=order_params or {})

        query = operation if operation is not None else select(self.model)
        if where_clause:
            query = query.where(and_(*where_clause))
        if order_clause:
            query = query.order_by(*order_clause)
        return query

    async def count_all(self, *, filter_params: FilterParams | None = None) -> int:
        operation = select(func.count()).select_from(self.model)
        query = self._init_query(filter_params=filter_params, operation=operation)
        result = await self.db.execute(query)
        return result.scalar()

    async def get_one(self, *, filter_params: FilterParams | None = None) -> ModelT | None:
        query = self._init_query(filter_params=filter_params)
        result = await self.db.execute(query)
        return result.scalars().one_or_none()

    async def get_by_id(self, *, id: int | str | UUID) -> ModelT | None:
        return await self.get_one(filter_params={"id": id})

    async def get_all(
        self,
        *,
        filter_params: FilterParams | None = None,
        order_params: OrderParams | None = None,
    ) -> Sequence[ModelT]:
        query = self._init_query(filter_params=filter_params, order_params=order_params)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_paginated(self, *, filters: Filter) -> Page[ModelT]:
        """Return one page using 'page' and 'size' params of the current request."""
        query = filters.sort(filters.filter(select(self.model)))
        return await apaginate(self.db, query)

    async def create(self, *, values: dict[str, Any]) -> ModelT:
        if self.has_preloads:
            query = insert(self.model).values(**values).returning(self.model.id)
            result = await self.db.execute(query)
            return await self.get_by_id(id=result.scalar_one())

        query = insert(self.model).values(**values).returning(self.model)
        result = await self.db.execute(query)
        return result.scalar_one()

    async def bulk_create(self, *, values: list[dict[str, Any]], return_created: bool = False) -> Sequence[ModelT]:
        query = insert(self.model).values(values)
        if return_created:
            query = query.returning(self.model)
        result = await self.db.execute(query)
        return result.scalars().all() if return_created else []

    async def update_all(self, *, values: dict[str, Any], filter_params: FilterParams | None = None) -> int:
        operation = update(self.model).values(**values)
        query = self._init_query(filter_params=filter_params, operation=operation)
        result = await self.db.execute(query)
        return result.rowcount

    async def update_by_id(self, *, id: int | str | UUID, values: dict[str, Any]) -> ModelT | None:
        if self.has_preloads:
            query = update(self.model).where(self.model.id == id).values(**values).returning(self.model.id)
            result = await self.db.execute(query)
            updated_id = result.scalar_one_or_none()
            return await self.get_by_id(id=updated_id) if updated_id is not None else None

        query = (
            update(self.model)
            .where(self.model.id == id)
            .values(**values)
            .returning(self.model)
            .execution_options(populate_existing=True)
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def delete_all(self, *, filter_params: FilterParams | None = None) -> int:
        operation = delete(self.model)
        query = self._init_query(filter_params=filter_params, operation=operation)
        result = await self.db.execute(query)
        return result.rowcount

    async def delete_by_id(self, *, id: int | str | UUID) -> ModelT | None:
        query = delete(self.model).where(self.model.id == id).returning(self.model)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
