from app.core.module import Module
from app.modules.rolls.routers.api import router

module = Module(
    name="rolls",
    router=router,
    depends_on=("projects", "profiles", "pricing"),
)
