from app.core.module import Module
from app.modules.processing.routers.api import router

module = Module(name="processing", router=router, depends_on=("rolls", "review"))
