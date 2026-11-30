from app.core.module import Module
from app.modules.pricing.routers.api import router

module = Module(name="pricing", router=router)
