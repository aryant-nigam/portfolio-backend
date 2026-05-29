from fastapi.routing import APIRouter
from  api.v1.portfolio_bot_controller import router as portfolio_bot_router

api_v1_router = APIRouter(prefix="/v1")
api_v1_router.include_router(portfolio_bot_router)
