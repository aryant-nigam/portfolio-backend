from fastapi import FastAPI

from core.lifespan import lifespan
from core.settings import Settings
from core.logger import logger
from core.constants import Constants
from core.exception_handler import  init_exception_handler
from api.v1 import api_v1_router

def create_app() -> FastAPI:
    app = FastAPI(lifespan=lifespan)
    app.include_router(api_v1_router)
    init_exception_handler(app) 
    return app