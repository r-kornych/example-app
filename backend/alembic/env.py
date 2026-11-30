from logging.config import fileConfig

from alembic import context
from alembic.operations import ops
from alembic.script import ScriptDirectory
from alembic.util import CommandError
import sqlalchemy as sa
from sqlalchemy import engine_from_config, pool

from app.core.db import Base
from app.core.models_loader import import_all_models
from app.core.settings import get_settings

import_all_models()
settings = get_settings()

config = context.config
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL.replace("+asyncpg", "+psycopg"))

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata
VERSION_TABLE = f"{settings.SERVICE_NAME}__alembic_version"
TARGET_MODULE = context.get_x_argument(as_dictionary=True).get("module")


def include_object(database_object, name, type_, reflected, compare_to) -> bool:
    """With '-x module=<name>' autogenerate sees only tables of that module, so changes of others never leak in."""
    if TARGET_MODULE is None:
        return True
    table_name = name if type_ == "table" else getattr(getattr(database_object, "table", None), "name", "")
    return table_name.startswith(f"{TARGET_MODULE}__")


def referenced_tables(operations: list) -> set[str]:
    tables = set()
    for operation in operations:
        if isinstance(operation, ops.ModifyTableOps):
            tables |= referenced_tables(operation.ops)
        elif isinstance(operation, ops.CreateTableOp):
            tables |= {
                foreign_key.target_fullname.split(".")[0]
                for column in operation.columns
                if isinstance(column, sa.Column)
                for foreign_key in column.foreign_keys
            }
            tables |= {
                element.target_fullname.split(".")[0]
                for constraint in operation.columns
                if isinstance(constraint, sa.ForeignKeyConstraint)
                for element in constraint.elements
            }
        elif isinstance(operation, ops.CreateForeignKeyOp):
            tables.add(operation.referent_table)
    return tables


def fill_cross_module_depends_on(_context, revision, directives) -> None:
    """Set depends_on of a new migration to the nearest revisions of the modules its foreign keys point to."""
    if TARGET_MODULE is None or not directives or directives[0].depends_on:
        return
    migration_script = directives[0]
    referenced_modules = {
        table.split("__", 1)[0] for table in referenced_tables(migration_script.upgrade_ops.ops)
    } - {TARGET_MODULE}
    if not referenced_modules:
        return

    script_directory = ScriptDirectory.from_config(config)
    revision_map = script_directory.revision_map
    candidate_heads = set()
    for module_name in sorted(referenced_modules):
        try:
            candidate_heads.add(script_directory.get_revision(f"{module_name}@head").revision)
        except CommandError as error:
            msg = f"Module '{module_name}' has no migrations yet; create them before referencing its tables"
            raise RuntimeError(msg) from error

    already_required = set()
    own_heads = [head for head in migration_script.head.split(",") if head != "base"] if migration_script.head else []
    for own_head in own_heads:
        already_required |= {item.revision for item in revision_map.iterate_revisions(own_head, "base")}

    nearest_heads = set()
    for head in candidate_heads - already_required:
        other_heads = candidate_heads - {head}
        ancestors_of_others = {
            item.revision for other in other_heads for item in revision_map.iterate_revisions(other, "base")
        }
        if head not in ancestors_of_others:
            nearest_heads.add(head)
    if nearest_heads:
        migration_script.depends_on = sorted(nearest_heads)[0] if len(nearest_heads) == 1 else sorted(nearest_heads)


def run_migrations_offline() -> None:
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        version_table=VERSION_TABLE,
        include_object=include_object,
        compare_type=True,
        process_revision_directives=fill_cross_module_depends_on,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            version_table=VERSION_TABLE,
            include_object=include_object,
            compare_type=True,
            process_revision_directives=fill_cross_module_depends_on,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
