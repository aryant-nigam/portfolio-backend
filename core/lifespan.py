import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
import redis.asyncio as redis

from utils.portfolio_rag import PortfolioRAG
from core.settings import Settings
from core.logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting up application...")
    settings = Settings()

    logger.info("Initializing Redis client...")
    try:
        app.state.redis = redis.from_url(settings.REDIS_URL, socket_connect_timeout=2)
    except Exception as e:
        logger.warning(f"Could not connect to Redis: {e}")
        app.state.redis = None

    logger.info("Initializing RAG system...")
    app.state.rag = PortfolioRAG()
    await asyncio.to_thread(app.state.rag.init_rag_system, force_rebuild=True)

    from services.rag_service import RAGService
    app.state.rag_service = RAGService(rag=app.state.rag, redis_client=app.state.redis)

    logger.info("Startup complete")

    yield

    # Cleanup
    if getattr(app.state, "redis", None):
        try:
            await app.state.redis.aclose()
        except Exception as e:
            logger.warning(f"Error closing Redis connection: {e}")

    logger.info("Shutdown complete")


