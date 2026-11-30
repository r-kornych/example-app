from datetime import date

import pytest
from pydantic import ValidationError
from sqlalchemy import select

from app.modules.projects.filters import ProjectFilter
from app.modules.projects.models import ProjectModel


def test_filter_builds_where_and_order_clauses() -> None:
    filters = ProjectFilter(search="acme", deadline__gte=date(2026, 1, 1), order_by=["-name", "deadline"])
    query_sql = str(filters.sort(filters.filter(select(ProjectModel))))
    assert "lower(projects__project.name) LIKE lower(:name_1)" in query_sql
    assert "projects__project.deadline >= :deadline_1" in query_sql
    assert "ORDER BY projects__project.name DESC, projects__project.deadline ASC" in query_sql


def test_filter_uses_default_ordering() -> None:
    assert ProjectFilter().ordering_values == ["-created_at"]


def test_filter_rejects_unknown_ordering_field() -> None:
    with pytest.raises(ValidationError):
        ProjectFilter(order_by=["unknown_field"])
