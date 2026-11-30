"""Single place where modules are switched on. Removing a module = delete its line and its package."""

from app.core.module import Module
from app.modules.pricing import module as pricing_module
from app.modules.processing import module as processing_module
from app.modules.profiles import module as profiles_module
from app.modules.projects import module as projects_module
from app.modules.registry import module as registry_module
from app.modules.review import module as review_module
from app.modules.rolls import module as rolls_module
from app.modules.studio import module as studio_module
from app.modules.users import module as users_module

INSTALLED_MODULES: list[Module] = [
    users_module,
    projects_module,
    profiles_module,
    pricing_module,
    rolls_module,
    studio_module,
    review_module,
    registry_module,
    processing_module,
]
