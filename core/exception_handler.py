from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from exceptions.rag_exceptions import RAGException
from core.logger import logger


def init_exception_handler(app: FastAPI):

    @app.exception_handler(RAGException)
    async def rag_exception_handler(request: Request, exc: RAGException):
        logger.error(f"RAG Exception on {request.url.path}: {exc.message}")
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.message, "status_code": exc.status_code}
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        logger.error(f"Unhandled Exception on {request.url.path}: {str(exc)}")
        return JSONResponse(
            status_code=500,
            content={"error": "An internal server error occurred.", "details": str(exc)}
        )