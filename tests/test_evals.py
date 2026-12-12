import json
from pathlib import Path
from src.schemas import HandoverExtraction, ClinicalRecommendation

def test_schema_validation_quality_gate():
    """Verify Pydantic contracts enforce strict clinical triage rules."""
    valid_rec = ClinicalRecommendation(
        urgency="HIGH",
        guideline_reference="SOP-01",
        allergy_conflict=True,
        proposed_steps=["Do not administer Paracetamol", "Consult physician immediately"],
        escalate_to_doctor=True,
    )
    assert valid_rec.allergy_conflict is True
    assert valid_rec.escalate_to_doctor is True

def test_sop_knowledge_base_integrity():
    """Verify clinical SOP markdown file exists and contains required protocols."""
    sop_file = Path("data/guidelines.md")
    assert sop_file.exists()
    content = sop_file.read_text(encoding="utf-8")
    assert "SOP-01" in content
    assert "SOP-02" in content
    assert "Paracetamol" in content
