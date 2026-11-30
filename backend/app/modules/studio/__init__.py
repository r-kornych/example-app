from app.core.module import Module
from app.modules.studio.routers.api import router

module = Module(name="studio", router=router, depends_on=("profiles",))
