from app.core.module import Module
from app.modules.review.routers.api import router

module = Module(name="review", router=router, depends_on=("projects", "rolls"))
