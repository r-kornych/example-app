from app.core.module import Module
from app.modules.profiles.routers.api import router

module = Module(name="profiles", router=router, depends_on=("projects",))
