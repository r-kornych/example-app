from fastapi import APIRouter

from app.modules.review.routers.routes import review_items

router = APIRouter()

router.include_router(review_items.router, prefix="/review/items", tags=["Review"])
