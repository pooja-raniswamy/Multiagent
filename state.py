from langgraph.graph import MessagesState
from pydantic import BaseModel
from typing import Literal
class UWTeamState(MessagesState):
    next: str
    submission_text: str
    submission_type: str
    insured_name: str
    sum_insured: float
    occupation: str
    location: str

    # Boolean flags — supervisor uses these to track progress
    doc_analysis_complete: bool
    risk_assessment_complete: bool
    compliance_complete: bool

    # Risk fields
    occupancy_risk: str
    risk_score: float
    claims_history: str

    # Compliance fields
    irdai_flags: str
    sanctions_status: str
    peso_noc_status: str

    # Decision
    final_decision: str
    recommendation: str
    step_count: int
    

# Structured output — Claude returns exactly one of these
class SupervisorDecision(BaseModel):
    next: Literal["doc_analyst", "risk_assessor", "compliance_checker", "FINISH"]
    reason: str