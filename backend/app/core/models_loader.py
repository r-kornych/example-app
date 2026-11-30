import importlib
import importlib.util

from app.modules_registry import INSTALLED_MODULES


def import_all_models() -> None:
    """Import 'models' of every installed module so Base.metadata knows all tables."""
    for module in INSTALLED_MODULES:
        models_path = f"app.modules.{module.name}.models"
        if importlib.util.find_spec(models_path) is not None:
            importlib.import_module(models_path)
