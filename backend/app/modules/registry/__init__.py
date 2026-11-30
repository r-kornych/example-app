from app.core.module import Module
from app.modules.registry.routers.api import router

module = Module(name="registry", router=router)
