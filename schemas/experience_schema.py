from pydantic import Field
from typing import Annotated
from schemas.rag_model import RAGModel

class Experience(RAGModel):
    organisation: Annotated[str, Field(..., description="The name of the company or organization where the experience took place")]
    role: Annotated[str, Field(..., description="The job title or role held during the experience")]
    start_date: Annotated[str, Field(..., description="The start date of the experience")]
    end_date: Annotated[str, Field(..., description="The end date of the experience, or 'Present' if currently ongoing")]
    bullets: Annotated[list[str], Field(..., description="Key responsibilities, achievements, and tasks performed during the experience")]
    skills: Annotated[list[str], Field(..., description="Skills utilized or developed during the experience")]

    def to_text(self) -> str:
        return (
            f"Experience:\n"
            f"Organisation: {self.organisation}\n"
            f"Role: {self.role}\n"
            f"Period: {self.start_date} to {self.end_date}\n\n"
            f"Responsibilities:\n- " + "\n- ".join(self.bullets) + "\n\n"
            f"Skills:\n- " + ", ".join(self.skills)
        )
    def get_metadata(self) -> dict:
        return {
            "type": "experience",
            "name": self.organisation,
            "organisation": self.organisation,
            "role": self.role,
            "start_date": self.start_date,
            "end_date": self.end_date
        }