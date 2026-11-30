from importlib.metadata import entry_points

from ocr_pipeline.contracts import ReadStrategy

STRATEGY_ENTRY_POINT_GROUP = "ocr.strategies"


class StrategyNotFoundError(Exception):
    pass


def discover_strategies() -> dict[str, type]:
    """Strategies are plug-ins registered under the 'ocr.strategies' entry point group, built-in or separate packages."""
    return {entry_point.name: entry_point.load() for entry_point in entry_points(group=STRATEGY_ENTRY_POINT_GROUP)}


def load_strategy(name: str, version: str) -> ReadStrategy:
    """Return the pinned strategy. The installed version must match the pin exactly; there is no 'latest'."""
    strategy_class = discover_strategies().get(name)
    if strategy_class is None:
        msg = f"Strategy '{name}' is not installed"
        raise StrategyNotFoundError(msg)
    strategy = strategy_class()
    if strategy.version != version:
        msg = f"Strategy '{name}' is installed at {strategy.version}, but the profile pins {version}"
        raise StrategyNotFoundError(msg)
    return strategy
