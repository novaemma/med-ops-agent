import os
from typing import TypedDict, Optional
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt, Command

from src.schemas import HandoverExtraction, ClinicalRecommendation
from src.guardrails import validate_and_sanitize_input
from src.rag import retrieve_clinical_guidelines
from src.mcp_server import get_patient_record

load_dotenv()

BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "qwen2.5:7b")

# Initialize local LLM with temperature=0 for deterministic clinical reasoning
llm = ChatOllama(base_url=BASE_URL, model=CHAT_MODEL, temperature=0)


class ClinicalAgentState(TypedDict):
    raw_note: str
    patient_id: str
    sanitized_note: Optional[str]
    extraction: Optional[HandoverExtraction]
    ehr_data: Optional[dict]
    retrieved_sops: Optional[str]
    recommendation: Optional[ClinicalRecommendation]
    human_approved: Optional[bool]
    final_status: Optional[str]


def guardrail_node(state: ClinicalAgentState) -> dict:
    """Step 1: Validate against prompt injection and mask patient names (DSGVO)."""
    clean_text = validate_and_sanitize_input(state["raw_note"])
    return {"sanitized_note": clean_text}


def extraction_node(state: ClinicalAgentState) -> dict:
    """Step 2: Extract structured symptoms and requested actions using Pydantic."""
    structured_llm = llm.with_structured_output(HandoverExtraction)
    prompt = (
        f"Extract clinical handover details from this anonymized nursing note. "
        f"Use patient_id '{state['patient_id']}'.\n\n"
        f"Note: {state['sanitized_note']}"
    )
    result = structured_llm.invoke(prompt)
    return {"extraction": result}


def context_and_mcp_node(state: ClinicalAgentState) -> dict:
    """Step 3: Query MCP EHR server for allergies and retrieve clinical SOPs via RAG."""
    ehr_record = get_patient_record(state["patient_id"])
    symptoms_query = ", ".join(state["extraction"].symptoms)
    sops = retrieve_clinical_guidelines(symptoms_query, k=2)
    return {"ehr_data": ehr_record, "retrieved_sops": sops}


def clinical_reasoning_node(state: ClinicalAgentState) -> dict:
    """Step 4: Cross-check requested actions against EHR allergies & SOP guidelines."""
    reasoning_llm = llm.with_structured_output(ClinicalRecommendation)
    prompt = f"""
    You are a clinical decision-support assistant for nursing staff in Germany.
    Analyze the handover extraction, patient EHR record, and hospital SOPs.
    CRITICAL SAFETY RULE: Check if the requested medication conflicts with the patient's allergies in the EHR!
    If there is an allergy conflict, set allergy_conflict=True, warn against giving the drug, and recommend an alternative or physician consultation.

    Handover Extraction: {state['extraction'].model_dump_json()}
    Patient EHR (via MCP): {state['ehr_data']}
    Hospital SOPs (via RAG): {state['retrieved_sops']}
    """
    recommendation = reasoning_llm.invoke(prompt)
    return {"recommendation": recommendation}


def human_approval_node(state: ClinicalAgentState) -> dict:
    """Step 5: Human-in-the-Loop (HITL) checkpoint before executing clinical escalation."""
    decision = interrupt(
        {
            "message": "HUMAN-IN-THE-LOOP APPROVAL REQUIRED",
            "proposed_plan": state["recommendation"].model_dump(),
        }
    )
    approved = decision.get("approved", False)
    status = (
        "APPROVED & DISPATCHED TO PHYSICIAN"
        if approved
        else "REJECTED BY NURSE - HELD FOR MANUAL REVIEW"
    )
    return {"human_approved": approved, "final_status": status}


def build_clinical_graph():
    """Compiles the LangGraph workflow with in-memory checkpointing for HITL interrupts."""
    builder = StateGraph(ClinicalAgentState)

    builder.add_node("guardrails", guardrail_node)
    builder.add_node("extract", extraction_node)
    builder.add_node("fetch_context", context_and_mcp_node)
    builder.add_node("reason", clinical_reasoning_node)
    builder.add_node("human_review", human_approval_node)

    builder.add_edge(START, "guardrails")
    builder.add_edge("guardrails", "extract")
    builder.add_edge("extract", "fetch_context")
    builder.add_edge("fetch_context", "reason")
    builder.add_edge("reason", "human_review")
    builder.add_edge("human_review", END)

    memory = MemorySaver()
    return builder.compile(checkpointer=memory)
