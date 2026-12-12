from typing import List, Literal
from pydantic import BaseModel, Field


class HandoverExtraction(BaseModel):
    """Structured clinical data extracted from unstructured nursing handover notes."""
    patient_id: str = Field(description="Anonymized patient ID, e.g., PAT-001")
    room: str = Field(description="Room number, e.g., Zimmer 12")
    symptoms: List[str] = Field(description="List of reported symptoms or vital signs")
    requested_action: str = Field(description="Action or medication requested in the note")
    urgency: Literal["LOW", "MEDIUM", "HIGH"] = Field(
        description="Triage urgency level based on symptoms"
    )


class ClinicalRecommendation(BaseModel):
    """Final validated clinical action plan requiring human nurse approval."""
    urgency: Literal["LOW", "MEDIUM", "HIGH"]
    guideline_reference: str = Field(description="Relevant SOP ID from clinical guidelines")
    allergy_conflict: bool = Field(
        description="True if requested medication conflicts with patient allergies"
    )
    proposed_steps: List[str] = Field(description="Actionable steps for the nursing staff")
    escalate_to_doctor: bool = Field(description="True if immediate physician review is needed")
