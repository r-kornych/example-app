"""Guards module boundaries: removing or changing a module must not silently break another one."""

import ast
from pathlib import Path

import pytest
from alembic.config import Config

from app.core.db import Base
from app.core.models_loader import import_all_models
from app.modules_registry import INSTALLED_MODULES

BACKEND_ROOT = Path(__file__).resolve().parent.parent
APP_ROOT = BACKEND_ROOT / "app"
MODULES_ROOT = APP_ROOT / "modules"
PUBLIC_SUBMODULES = {"services", "schemas"}
MODULES_BY_NAME = {module.name: module for module in INSTALLED_MODULES}


def collect_imported_names(python_file: Path) -> list[str]:
    tree = ast.parse(python_file.read_text(), filename=str(python_file))
    imported_names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported_names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            imported_names.append(node.module)
    return imported_names


def test_every_module_package_is_registered() -> None:
    module_packages = {path.name for path in MODULES_ROOT.iterdir() if (path / "__init__.py").exists()}
    assert module_packages == set(MODULES_BY_NAME)


def test_core_does_not_import_modules() -> None:
    allowed_files = {APP_ROOT / "core" / "models_loader.py"}
    for python_file in (APP_ROOT / "core").rglob("*.py"):
        if python_file in allowed_files:
            continue
        for imported_name in collect_imported_names(python_file):
            assert not imported_name.startswith("app.modules"), f"{python_file} imports {imported_name}"


@pytest.mark.parametrize("module_name", sorted(MODULES_BY_NAME))
def test_module_imports_only_public_api_of_declared_dependencies(module_name: str) -> None:
    declared_dependencies = set(MODULES_BY_NAME[module_name].depends_on)
    for python_file in (MODULES_ROOT / module_name).rglob("*.py"):
        for imported_name in collect_imported_names(python_file):
            parts = imported_name.split(".")
            if parts[:2] != ["app", "modules"] or len(parts) < 3 or parts[2] == module_name:
                continue
            imported_module = parts[2]
            assert imported_module in declared_dependencies, (
                f"{python_file.relative_to(APP_ROOT)} imports '{imported_module}' "
                f"which is not in depends_on of '{module_name}'"
            )
            assert len(parts) >= 4 and parts[3] in PUBLIC_SUBMODULES, (
                f"{python_file.relative_to(APP_ROOT)} imports {imported_name}; "
                f"only {sorted(PUBLIC_SUBMODULES)} of another module are public"
            )


def test_dependencies_exist_and_have_no_cycles() -> None:
    visit_state: dict[str, str] = {}

    def visit(module_name: str, path: list[str]) -> None:
        if visit_state.get(module_name) == "done":
            return
        assert visit_state.get(module_name) != "in_progress", f"Dependency cycle: {' -> '.join([*path, module_name])}"
        visit_state[module_name] = "in_progress"
        for dependency in MODULES_BY_NAME[module_name].depends_on:
            assert dependency in MODULES_BY_NAME, f"'{module_name}' depends on unknown module '{dependency}'"
            visit(dependency, [*path, module_name])
        visit_state[module_name] = "done"

    for module_name in MODULES_BY_NAME:
        visit(module_name, [])


def test_tables_are_prefixed_with_owning_module_name() -> None:
    import_all_models()
    for mapper in Base.registry.mappers:
        model_class = mapper.class_
        owning_module = model_class.__module__.split(".")[2]
        table_name = model_class.__tablename__
        assert table_name.startswith(f"{owning_module}__"), f"{model_class.__name__}: '{table_name}'"


def owning_module_of_table(table_name: str) -> str:
    return table_name.split("__", 1)[0]


def test_foreign_keys_point_only_to_own_or_declared_dependency_tables() -> None:
    import_all_models()
    for table in Base.metadata.tables.values():
        owning_module = owning_module_of_table(table.name)
        allowed_modules = {owning_module, *MODULES_BY_NAME[owning_module].depends_on}
        for foreign_key in table.foreign_keys:
            referenced_module = owning_module_of_table(foreign_key.column.table.name)
            assert referenced_module in allowed_modules, (
                f"{table.name}.{foreign_key.parent.name} references {foreign_key.column.table.name}, "
                f"but '{referenced_module}' is not in depends_on of '{owning_module}'"
            )


ALLOWED_CROSS_MODULE_ON_DELETE = {None, "RESTRICT", "NO ACTION"}


def test_cross_module_foreign_keys_never_cascade() -> None:
    """Deleting a row must never silently delete or change rows owned by another module."""
    import_all_models()
    for table in Base.metadata.tables.values():
        owning_module = owning_module_of_table(table.name)
        for foreign_key in table.foreign_keys:
            referenced_module = owning_module_of_table(foreign_key.column.table.name)
            if referenced_module == owning_module:
                continue
            on_delete = foreign_key.ondelete.upper() if foreign_key.ondelete else None
            assert on_delete in ALLOWED_CROSS_MODULE_ON_DELETE, (
                f"{table.name}.{foreign_key.parent.name} -> {foreign_key.column.table.name} uses ON DELETE {on_delete}; "
                "use RESTRICT and delete child data explicitly"
            )


def test_every_module_with_tables_has_registered_migrations() -> None:
    import_all_models()
    alembic_config = Config(BACKEND_ROOT / "alembic.ini")
    version_locations = {Path(location).resolve() for location in alembic_config.get_version_locations_list()}
    modules_with_tables = {owning_module_of_table(table_name) for table_name in Base.metadata.tables}
    for module_name in modules_with_tables:
        migrations_path = (MODULES_ROOT / module_name / "migrations").resolve()
        assert migrations_path in version_locations, f"Add {migrations_path} to version_locations in alembic.ini"
    for location in version_locations:
        assert location.is_dir(), f"alembic.ini lists missing migrations folder {location}"


ROUTES_AGGREGATOR_FILE = "api.py"


def find_calls(python_file: Path, function_name: str) -> list[ast.Call]:
    tree = ast.parse(python_file.read_text(), filename=str(python_file))
    return [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and (getattr(node.func, "id", None) == function_name or getattr(node.func, "attr", None) == function_name)
    ]


def keyword_names(call: ast.Call) -> set[str]:
    return {keyword.arg for keyword in call.keywords if keyword.arg}


@pytest.mark.parametrize("module_name", sorted(MODULES_BY_NAME))
def test_module_has_routers_api_and_routes_folder(module_name: str) -> None:
    routers_dir = MODULES_ROOT / module_name / "routers"
    assert (routers_dir / ROUTES_AGGREGATOR_FILE).is_file()
    assert (routers_dir / "routes" / "__init__.py").is_file()
    stray_files = {path.name for path in routers_dir.glob("*.py")} - {"__init__.py", ROUTES_AGGREGATOR_FILE}
    assert not stray_files, f"Move {sorted(stray_files)} into {routers_dir.relative_to(APP_ROOT)}/routes/"


@pytest.mark.parametrize("module_name", sorted(MODULES_BY_NAME))
def test_urls_and_tags_are_set_only_in_routes_aggregator(module_name: str) -> None:
    for route_file in (MODULES_ROOT / module_name / "routers").rglob("*.py"):
        relative_path = route_file.relative_to(APP_ROOT)
        for router_call in find_calls(route_file, "APIRouter"):
            assert not keyword_names(router_call) & {"prefix", "tags"}, (
                f"{relative_path}: APIRouter() takes no prefix or tags; set them in routers/{ROUTES_AGGREGATOR_FILE}"
            )
        include_calls = find_calls(route_file, "include_router")
        if route_file.relative_to(MODULES_ROOT / module_name) != Path("routers", ROUTES_AGGREGATOR_FILE):
            assert not include_calls, f"{relative_path}: include routers only in routers/{ROUTES_AGGREGATOR_FILE}"
            continue
        for include_call in include_calls:
            assert {"prefix", "tags"} <= keyword_names(include_call), (
                f"{relative_path}: every include_router() needs prefix and tags"
            )


def test_no_duplicate_endpoints() -> None:
    from fastapi.routing import APIRoute

    from app.main import create_app

    seen_endpoints: set[tuple[str, str]] = set()
    for route in create_app().routes:
        if not isinstance(route, APIRoute):
            continue
        for method in route.methods:
            endpoint = (method, route.path)
            assert endpoint not in seen_endpoints, f"Endpoint {method} {route.path} is declared twice"
            seen_endpoints.add(endpoint)


def test_migration_depends_on_lists_only_nearest_revisions() -> None:
    """depends_on must not repeat a revision that another listed dependency already requires.

    Redundant entries leave overlapping rows in the version table after a downgrade and break 'upgrade heads'.
    """
    from alembic.script import ScriptDirectory

    script = ScriptDirectory.from_config(Config(BACKEND_ROOT / "alembic.ini"))
    for revision in script.walk_revisions():
        declared = revision.dependencies or ()
        dependencies = {declared} if isinstance(declared, str) else set(declared)
        for dependency in dependencies:
            other_dependencies = dependencies - {dependency}
            ancestors = {
                ancestor.revision
                for other in other_dependencies
                for ancestor in script.revision_map.iterate_revisions(other, "base")
            }
            assert dependency not in ancestors, (
                f"Migration {revision.revision} lists {dependency} in depends_on, "
                "but another dependency already requires it; keep only the nearest revision"
            )
