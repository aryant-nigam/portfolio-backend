from pydantic import BaseModel, Field
from typing import Annotated

class RetrievalWeights(BaseModel):
    education: Annotated[float, Field(...,description="Weight for education retrieval", ge=0, le=1)]
    experience: Annotated[float, Field(..., description="Weight for experience retrieval", ge=0, le=1)] 
    skills: Annotated[float, Field(..., description="Weight for skills retrieval", ge=0, le=1)]
    projects: Annotated[float, Field(..., description="Weight for projects retrieval", ge=0, le=1)]
    recommendations: Annotated[float, Field(..., description="Weight for recommendations retrieval", ge=0, le=1)]