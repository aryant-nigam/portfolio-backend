class RAGException(Exception):
    """Base exception for RAG system errors."""
    def __init__(self, message: str, status_code: int = 500):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class TaskNotFoundException(RAGException):
    """Raised when a requested background task is not found."""
    def __init__(self, task_id: str):
        super().__init__(f"Task with ID '{task_id}' was not found.", status_code=404)
        self.task_id = task_id


class RAGExecutionError(RAGException):
    """Raised when an error occurs during RAG retrieval or generation."""
    def __init__(self, message: str):
        super().__init__(f"RAG execution error: {message}", status_code=500)


class RAGInitializationError(RAGException):
    """Raised when RAG system fails to initialize."""
    def __init__(self, message: str):
        super().__init__(f"RAG initialization error: {message}", status_code=500)
