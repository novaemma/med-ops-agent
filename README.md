# Med-Ops Agent: Privacy-First Clinical Shift Handover & Triage Assistant

![CI/CD Quality Gates](https://github.com)
![Python 3.11+](https://shields.io)
![MCP SDK v2](https://shields.io)
![LangGraph](https://shields.io)

An **Agentic AI decision-support prototype** built for inpatient nursing workflows (*Stationäre Pflege*). It transforms unstructured shift handover notes into structured, guideline-compliant clinical action plans while enforcing **DSGVO/GDPR data privacy**, **EHR allergy cross-checks via Model Context Protocol (MCP)**, and **Human-in-the-Loop (HITL)** safety checkpoints.

---

## Business Problem & Consulting Value
In hospital wards, shift handovers rely heavily on free-text notes under high time pressure. Automating triage with LLMs introduces three enterprise risks:
1. **Data Privacy (DSGVO / GDPR):** Patient names and medical records cannot be sent to external cloud APIs without anonymization or on-premise execution.
2. **Clinical Hallucinations & Contraindications:** An LLM must verify requested medications against real-time Electronic Health Record (EHR) allergies and hospital Standard Operating Procedures (SOPs).
3. **Accountability:** AI systems in healthcare must never execute high-stakes actions autonomously—a qualified nurse must review and approve recommendations.

---

## System Architecture

```mermaid
flowchart TD
    A[Unstructured Nursing Handover Note] --> B[Guardrail Node: Prompt Injection & DSGVO PII Masking]
    B --> C[Extractor Node: Pydantic Structured Output]
    C --> D{Context & Tool Execution}
    D -->|MCP v2 Tool Call| E[(Mock Hospital EHR Server: Allergies & Meds)]
    D -->|Semantic RAG| F[(ChromaDB Vector Store: Clinical SOPs)]
    E --> G[Clinical Reasoning Node: Contraindication & Triage Check]
    F --> G
    G --> H{Human-in-the-Loop Checkpoint}
    H -->|Approved by Nurse| I[Dispatch Escalation to Physician]
    H -->|Rejected by Nurse| J[Hold for Manual Review]
```

---

## Key Engineering Patterns Demonstrated
* **Stateful Multi-Agent Orchestration (`LangGraph`):** Deterministic state transitions with in-memory checkpointing (`MemorySaver`).
* **Model Context Protocol (`MCP v2`):** Standardized `MCPServer` exposing `get_patient_record` to decouple clinical reasoning from backend EHR data sources.
* **Context Engineering (`RAG`):** Markdown-header-aware chunking (`MarkdownHeaderTextSplitter`) indexed in `ChromaDB` using local embeddings (`nomic-embed-text`).
* **Guardrails & Structured Contracts (`Pydantic`):** Regex-based prompt injection filtering, automated patient surname redaction (`[REDACTED_NAME]`), and strict schema enforcement.
* **Human-in-the-Loop (`HITL`):** Execution pauses via `langgraph.types.interrupt()` prior to physician escalation, resuming only upon explicit human confirmation.
* **100% Local Execution (`Ollama`):** Runs offline with `qwen2.5:7b` for zero external data leakage.
* **Automated Quality Gates (`Pytest` & `GitHub Actions`):** Continuous integration pipeline verifying PII masking, prompt injection blocking, and MCP tool integrity on every push.

---

## Quickstart

### 1. Prerequisites
* Python 3.11+
* [Ollama](https://ollama.com) installed locally with the required models:
  ```bash
  ollama pull qwen2.5:7b
  ollama pull nomic-embed-text
  ```

### 2. Installation
```bash
git clone https://github.com
cd med-ops-agent

python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Run the Interactive HITL Demo
```bash
python main.py
```

### 4. Run Automated Tests
```bash
python -m pytest -v
```
