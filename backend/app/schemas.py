from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class HazardType(str, Enum):
    WILDFIRE = "wildfire"
    FLOOD = "flood"
    HEAT = "extreme_heat"


class ScenarioRequest(BaseModel):
    hazard: HazardType
    severity: float = Field(ge=0.0, le=1.0, description="Normalized severity between 0 and 1")
    location: str = Field(default="Demo Town", description="Friendly location name")
    population: int = Field(default=50000, gt=0)


class RiskSignal(BaseModel):
    name: str
    level: str
    score: float
    detail: str


class ResourceNeed(BaseModel):
    category: str
    quantity: int
    notes: Optional[str] = None


class ActionItem(BaseModel):
    role: str
    summary: str
    checklist: List[str]


class MessageDraft(BaseModel):
    audience: str
    channel: str
    body: str


class VolunteerAssignment(BaseModel):
    volunteer_id: str
    skills: List[str]
    task: str
    eta_minutes: int


class ScenarioResponse(BaseModel):
    hazard: HazardType
    location: str
    severity: float
    timestamp: str
    risk_summary: List[RiskSignal]
    resource_needs: List[ResourceNeed]
    action_plan: List[ActionItem]
    communication: List[MessageDraft]
    volunteer_assignments: List[VolunteerAssignment]
