from fastapi import APIRouter

from app.modules.pricing.routers.routes import estimates, human_rates, llm_prices

router = APIRouter()

router.include_router(llm_prices.router, prefix="/pricing/llm-prices", tags=["Pricing"])

router.include_router(human_rates.router, prefix="/pricing/human-rates", tags=["Pricing"])

router.include_router(estimates.router, prefix="/pricing/estimates", tags=["Pricing"])
