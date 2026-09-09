import time
import json
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, AsyncGenerator

from utils.portfolio_rag import PortfolioRAG
from core.constants import TaskStatus
from core.logger import logger
from exceptions.rag_exceptions import TaskNotFoundException, RAGExecutionError
from schemas.rag_schema import (
    QueryResponse,
    AsyncTaskResponse,
    TaskStatusResponse,
    RAGHealthResponse
)


class RAGService:
    def __init__(self, rag: PortfolioRAG, redis_client=None):
        self.rag = rag
        self.redis = redis_client
        self._memory_tasks: Dict[str, Dict[str, Any]] = {}

    async def execute_query_async(self, query: str) -> QueryResponse:
        """Executes a direct non-blocking RAG query and returns the answer with execution metadata."""
        start_time = time.perf_counter()
        try:
            answer = await self.rag.aquery_portfolio(query)
            duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
            return QueryResponse(
                query=query,
                answer=answer,
                execution_time_ms=duration_ms
            )
        except Exception as e:
            logger.error(f"Error executing RAG query '{query}': {str(e)}")
            raise RAGExecutionError(str(e))

    async def stream_query_async(self, query: str) -> AsyncGenerator[str, None]:
        """Streams tokens from RAG generation as Server-Sent Events or text stream."""
        try:
            async for token in self.rag.astream_query_portfolio(query):
                yield token
        except Exception as e:
            logger.error(f"Error streaming RAG response for query '{query}': {str(e)}")
            yield f"\n[Error: {str(e)}]"

    async def _save_task_state(self, task_id: str, state: Dict[str, Any]):
        """Persists task state to Redis if available, with in-memory fallback."""
        serialized = json.dumps(state)
        if self.redis:
            try:
                await self.redis.set(f"rag_task:{task_id}", serialized, ex=3600) # expire in 1 hour
                return
            except Exception as e:
                logger.warning(f"Redis write error for task {task_id}, using in-memory store: {e}")
        self._memory_tasks[task_id] = state

    async def _get_task_state(self, task_id: str) -> Dict[str, Any] | None:
        """Retrieves task state from Redis or in-memory fallback."""
        if self.redis:
            try:
                data = await self.redis.get(f"rag_task:{task_id}")
                if data:
                    if isinstance(data, bytes):
                        data = data.decode("utf-8")
                    return json.loads(data)
            except Exception as e:
                logger.warning(f"Redis read error for task {task_id}, checking in-memory store: {e}")
        return self._memory_tasks.get(task_id)

    async def create_background_task(self, query: str, base_status_url: str) -> AsyncTaskResponse:
        """Creates a new background task entry in PENDING state."""
        task_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        status_url = f"{base_status_url.rstrip('/')}/{task_id}"

        state = {
            "task_id": task_id,
            "status": TaskStatus.PENDING.value,
            "query": query,
            "result": None,
            "error": None,
            "execution_time_ms": None,
            "created_at": created_at
        }
        await self._save_task_state(task_id, state)

        return AsyncTaskResponse(
            task_id=task_id,
            status=TaskStatus.PENDING,
            status_url=status_url,
            created_at=created_at
        )

    async def process_background_task(self, task_id: str, query: str):
        """Worker method executed in FastAPI background task."""
        state = await self._get_task_state(task_id) or {
            "task_id": task_id,
            "query": query,
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        state["status"] = TaskStatus.PROCESSING.value
        await self._save_task_state(task_id, state)

        start_time = time.perf_counter()
        try:
            answer = await self.rag.aquery_portfolio(query)
            duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
            state["status"] = TaskStatus.COMPLETED.value
            state["result"] = answer
            state["execution_time_ms"] = duration_ms
            logger.info(f"Task {task_id} completed successfully in {duration_ms}ms")
        except Exception as e:
            logger.error(f"Task {task_id} failed with error: {str(e)}")
            state["status"] = TaskStatus.FAILED.value
            state["error"] = str(e)
            state["execution_time_ms"] = round((time.perf_counter() - start_time) * 1000, 2)

        await self._save_task_state(task_id, state)

    async def get_task_status(self, task_id: str) -> TaskStatusResponse:
        """Retrieves status and result of a background task."""
        state = await self._get_task_state(task_id)
        if not state:
            raise TaskNotFoundException(task_id)

        return TaskStatusResponse(
            task_id=state["task_id"],
            status=TaskStatus(state["status"]),
            query=state["query"],
            result=state.get("result"),
            error=state.get("error"),
            execution_time_ms=state.get("execution_time_ms")
        )

    async def get_health_status(self) -> RAGHealthResponse:
        """Evaluates health of vector stores, LLM model, and Redis."""
        vector_collections = list(self.rag.vector_stores.keys()) if self.rag.vector_stores else []
        models_ready = bool(self.rag.chat_model and self.rag.embedding_model)

        redis_ok = False
        if self.redis:
            try:
                redis_ok = await self.redis.ping()
            except Exception:
                redis_ok = False

        status = "ok" if models_ready and vector_collections else "degraded"

        return RAGHealthResponse(
            status=status,
            vector_stores_loaded=vector_collections,
            models_initialized=models_ready,
            redis_connected=redis_ok
        )
