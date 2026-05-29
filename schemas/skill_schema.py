from pydantic import  Field
from typing import Annotated

from schemas.rag_model import RAGModel

class Skill(RAGModel):
    name: Annotated[str, Field(..., description="Skill or technology name")]
    desc: Annotated[str, Field(..., description="Brief explanation of the skill")]
    usedIn: Annotated[list[str], Field(..., description="Projects or experiences where the skill was used")]

    def to_text(self) -> str:
        return (
            f"Skill: {self.name}\n"
            f"Description: {self.desc}\n\n"
            f"Applied In:\n- " + "\n- ".join(self.usedIn)
        )
    def get_metadata(self) -> dict:
        return {
            "type": "skill",
            "name": self.name,
        }