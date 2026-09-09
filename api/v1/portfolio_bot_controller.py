from fastapi import APIRouter, Request, BackgroundTasks, status
from fastapi.responses import StreamingResponse

from schemas.rag_schema import (
    QueryRequest,
    QueryResponse,
    AsyncTaskResponse,
    TaskStatusResponse,
    RAGHealthResponse
)
from services.rag_service import RAGService

router = APIRouter(prefix="/pr-bot", tags=["Portfolio RAG Bot"])


def get_rag_service(request: Request) -> RAGService:
    service = getattr(request.app.state, "rag_service", None)
    if not service:
        rag = getattr(request.app.state, "rag", None)
        redis = getattr(request.app.state, "redis", None)
        service = RAGService(rag=rag, redis_client=redis)
        request.app.state.rag_service = service
    return service


@router.get("/health", response_model=RAGHealthResponse)
async def health_check(request: Request):
    """Health check endpoint evaluating RAG models, vector stores, and cache connectivity."""
    service = get_rag_service(request)
    return await service.get_health_status()


@router.post("/query", response_model=QueryResponse)
async def query_portfolio(request: Request, body: QueryRequest):
    """Executes a direct non-blocking RAG query and returns the answer with metadata."""
    service = get_rag_service(request)
    return await service.execute_query_async(body.query)


@router.post("/stream")
async def stream_portfolio_query(request: Request, body: QueryRequest):
    """Server-Sent Events (SSE) streaming endpoint for RAG query output tokens."""
    service = get_rag_service(request)

    async def event_generator():
        async for token in service.stream_query_async(body.query):
            yield f"data: {token}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.post("/query/async", response_model=AsyncTaskResponse, status_code=status.HTTP_202_ACCEPTED)
async def submit_query_background(
    request: Request,
    body: QueryRequest,
    background_tasks: BackgroundTasks
):
    """Submits a RAG query to be processed in the background and returns a task tracking URL."""
    service = get_rag_service(request)
    status_url_base = str(request.url_for("get_query_task_status", task_id="PLACEHOLDER")).replace("/PLACEHOLDER", "")
    task_res = await service.create_background_task(body.query, status_url_base)

    background_tasks.add_task(
        service.process_background_task,
        task_id=task_res.task_id,
        query=body.query
    )

    return task_res


@router.get("/query/status/{task_id}", response_model=TaskStatusResponse)
async def get_query_task_status(request: Request, task_id: str):
    """Polls the status and results of an asynchronous background RAG task."""
    service = get_rag_service(request)
    return await service.get_task_status(task_id)