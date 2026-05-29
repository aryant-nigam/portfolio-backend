from pydantic import Field
from typing import Annotated

from schemas.rag_model import RAGModel

class Education(RAGModel):
    institution: Annotated[str, Field(..., description="The name of the educational institution attended")]
    degree: Annotated[str, Field(..., description="The degree or qualification obtained (e.g., 'B-Tech', 'MSc', 'PhD')")]
    field: Annotated[str, Field(..., description="The field of study or major (e.g., 'Computer Science', 'Electrical Engineering')")]
    start_date: Annotated[str, Field(..., description="The start date of the education period")]
    end_date: Annotated[str, Field(..., description="The end date of the education period, or 'Present' if currently ongoing")]
    location: Annotated[str, Field(..., description="The location of the educational institution (e.g., 'Punjab, India')")]
    cgpa: Annotated[str, Field(..., description="The cumulative grade point average or final grade achieved (e.g., '8.93')")]
    highlights: Annotated[list[str], Field(..., description="A list of key highlights or achievements during the education period, such as relevant coursework, projects, research work, or extracurricular activities")]
    skills: Annotated[list[str], Field(..., description="A list of relevant skills acquired or developed during the education period that are applicable to your expertise and projects")]

    def to_text(self) -> str:
        return (
            f"Institution: {self.institution}\n"
            f"Degree: {self.degree}\n"
            f"Field: {self.field}\n"
            f"Period: {self.start_date} to {self.end_date}\n"
            f"Location: {self.location}\n"
            f"CGPA: {self.cgpa}\n\n"
            f"Highlights:\n- " + "\n- ".join(self.highlights) + "\n\n"
            f"Skills:\n- " + ", ".join(self.skills)
        )
    def get_metadata(self) -> dict:
        return {
            "type": "education",
            "institution": self.institution,
            "degree": self.degree,
            "field": self.field,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "location": self.location
        }