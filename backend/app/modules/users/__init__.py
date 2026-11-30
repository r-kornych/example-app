from app.core.module import Module
from app.modules.users.routers.api import router

module = Module(name="users", router=router)
