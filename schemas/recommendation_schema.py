from pydantic import  Field
from typing import Annotated

from schemas.rag_model import RAGModel

class Recommendation(RAGModel):
    recommended_by: Annotated[str, Field(..., description="The name of the person providing the recommendation")]
    relationship: Annotated[str, Field(..., description="How this person knows you (e.g., Manager, Colleague)")]
    recommendation: Annotated[str, Field(..., description="Full testimonial or recommendation text")]
    profile_link: Annotated[str, Field(..., description="LinkedIn or personal profile link of the recommender")]

    def to_text(self) -> str:
        return (
            f"Recommendation from {self.recommended_by}\n"
            f"Relationship: {self.relationship}\n\n"
            f"Testimonial:\n{self.recommendation}\n\n"
            f"Profile: {self.profile_link}"
        )
        
    def get_metadata(self) -> dict:
        return {
            "type": "recommendation",
            "name": self.recommended_by,
            "recommended_by": self.recommended_by,
            "relationship": self.relationship,
            "profile_link": self.profile_link
        }