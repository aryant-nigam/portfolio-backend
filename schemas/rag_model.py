from pydantic import BaseModel
from abc import ABC, abstractmethod

class RAGModel(ABC, BaseModel):
    
    @abstractmethod
    def to_text(self):
        pass
    
    @abstractmethod
    def get_metadata(self):
        pass