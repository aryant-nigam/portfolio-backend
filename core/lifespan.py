from contextlib import asynccontextmanager
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as redis

from utils.portfolio_rag import PortfolioRAG
from core.logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting up application...")
    
    logger.info("Initializing MongoDB client...")
    app.state.mongo = AsyncIOMotorClient(
        "mongodb://localhost:27017"
    )

    logger.info("Initializing Redis client...")
    app.state.redis = redis.Redis(
        host="localhost",
        port=6379
    )

    logger.info("Initializing RAG system...")
    app.state.rag = PortfolioRAG()
    app.state.rag.init_rag_system()

    logger.info("Startup complete")

    yield

    # Cleanup
    app.state.mongo.close()
    await app.state.redis.close()

    logger.info("Shutdown complete")

