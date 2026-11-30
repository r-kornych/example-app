from app.core.module import Module
from app.modules.projects.routers.api import router

module = Module(name="projects", router=router)
