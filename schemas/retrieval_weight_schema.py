from pydantic import BaseModel, Field
from typing import Annotated, Dict

class RetrievalWeights(BaseModel):
    education: Annotated[float, Field(..., description="Weight for education retrieval (0 to 1)", ge=0, le=1)]
    experience: Annotated[float, Field(..., description="Weight for experience retrieval (0 to 1)", ge=0, le=1)]
    skills: Annotated[float, Field(..., description="Weight for skills retrieval (0 to 1)", ge=0, le=1)]
    projects: Annotated[float, Field(..., description="Weight for projects retrieval (0 to 1)", ge=0, le=1)]
    recommendations: Annotated[float, Field(..., description="Weight for recommendations retrieval (0 to 1)", ge=0, le=1)]
    
    overall_reasoning: Annotated[str, Field(..., description="High-level reasoning explaining why these specific weights were assigned based on query intent")]
    section_intents: Annotated[Dict[str, str], Field(..., description="Dictionary mapping section names ('skills', 'projects', 'experience', 'education', 'recommendations') to what specific details/context should be extracted from that section")]