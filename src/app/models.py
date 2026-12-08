from pydantic import BaseModel, Field
from typing import Optional, Any

class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=1000)

class ChatResponse(BaseModel):
    session_id: str
    intent: str
    manuscript_id: Optional[str] = None
    response: str
    action_status: str
    current_state: Optional[str] = None
    data: Optional[dict[str, Any]] = None

class ManuscriptCreate(BaseModel):
    manuscript_id: str
    title: str = "Untitled Rare Manuscript"
    collection: str = "Synthetic Collection"

class ConditionCreate(BaseModel):
    manuscript_id: str
    description: str
    severity: str = "moderate"
    assessed_by: str = "Synthetic Conservator"

class TreatmentPlanCreate(BaseModel):
    manuscript_id: str
    description: str
