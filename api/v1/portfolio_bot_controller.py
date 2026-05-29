from fastapi.routing import APIRouter

router = APIRouter(prefix="/pr-bot")

@router.get("/health")
async def health_check():
    return {"status": "ok"}