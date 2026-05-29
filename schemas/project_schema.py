from pydantic import  Field
from typing import Annotated

from schemas.rag_model import RAGModel

class Project(RAGModel):
    title: Annotated[str, Field(..., description="The title of the project")]
    description: Annotated[str, Field(..., description="A brief description of the project, highlighting its purpose, features, and technologies used")]
    stack: Annotated[str, Field(..., description="The technology stack used in the project (e.g., 'Python, React, AWS')")]
    tags: Annotated[list[str], Field(..., description="Keywords or categories associated with the project")]
    previewLink: Annotated[str, Field(..., description="Live demo or deployed project URL")]
    sourceLink: Annotated[str, Field(..., description="Source code repository URL (e.g., GitHub)")]

    def to_text(self) -> str:
        return (
            f"Project: {self.title}\n"
            f"Description: {self.description}\n\n"
            f"Tech Stack: {self.stack}\n\n"
            f"Tags: {', '.join(self.tags)}\n\n"
            f"Live Demo: {self.previewLink}\n"
            f"Source Code: {self.sourceLink}"
        )
    def get_metadata(self) -> dict:
        return {
            "type": "project",
            "name": self.title,
            "stack": self.stack.split(", ") if isinstance(self.stack, str) else self.stack,
            "tags": self.tags
        }