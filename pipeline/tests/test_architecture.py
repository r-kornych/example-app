"""Guards the boundaries the architecture depends on."""

import ast
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent / "src" / "ocr_pipeline"


def imported_names(python_file: Path) -> list[str]:
    tree = ast.parse(python_file.read_text(), filename=str(python_file))
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.append(node.module)
    return names


def internal_imports(folder: Path) -> list[tuple[Path, str]]:
    return [
        (python_file, name)
        for python_file in folder.rglob("*.py")
        for name in imported_names(python_file)
        if name.startswith("ocr_pipeline")
    ]


def test_pipeline_never_imports_the_api_codebase() -> None:
    for python_file in PACKAGE_ROOT.rglob("*.py"):
        for name in imported_names(python_file):
            assert not name.startswith("app."), f"{python_file} imports {name}: workers share data, never code"


def test_contracts_depend_on_nothing_internal() -> None:
    for python_file, name in internal_imports(PACKAGE_ROOT / "contracts"):
        assert name.startswith("ocr_pipeline.contracts"), f"{python_file} imports {name}"


def test_strategies_import_only_the_public_contract() -> None:
    for python_file, name in internal_imports(PACKAGE_ROOT / "strategies"):
        allowed = name == "ocr_pipeline.contracts" or name.startswith(
            f"ocr_pipeline.strategies.{python_file.parent.name}"
        )
        assert allowed, f"{python_file} imports {name}; strategies may use only ocr_pipeline.contracts"


def test_runner_does_not_import_concrete_strategies() -> None:
    for python_file, name in internal_imports(PACKAGE_ROOT / "runner"):
        assert not name.startswith("ocr_pipeline.strategies"), f"{python_file} imports {name}; use the registry"
