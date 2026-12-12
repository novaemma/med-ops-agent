import json
from langgraph.types import Command
from src.graph import build_clinical_graph

def run_demo():
    app = build_clinical_graph()
    config = {"configurable": {"thread_id": "shift-handover-001"}}

    # Realistic German nursing handover note for PAT-001 (who has a Paracetamol allergy in MCP!)
    sample_note = (
        "Patient Müller, Zimmer 12, hat seit heute Morgen 39.2 Fieber, Schüttelfrost "
        "und klagt über Schmerzen beim Atmen. Bitte Paracetamol 1000mg geben und Arzt informieren."
    )

    print("\n--- 1. STARTING CLINICAL TRIAGE AGENT ---")
    print(f"Raw Input: {sample_note}\n")

    # Run until the Human-in-the-Loop interrupt
    for event in app.stream(
        {"raw_note": sample_note, "patient_id": "PAT-001"},
        config=config,
        stream_mode="updates",
    ):
        for node_name, output in event.items():
            print(f"[Node Executed: {node_name}]")
            if node_name == "guardrails":
                print(f"  -> Sanitized (DSGVO): {output['sanitized_note']}")
            elif node_name == "fetch_context":
                print(f"  -> MCP EHR Allergies: {output['ehr_data'].get('allergies')}")

    # Inspect the paused state at the HITL checkpoint
    snapshot = app.get_state(config)
    interrupt_payload = snapshot.tasks[0].interrupts[0].value

    print("\n--- 2. PAUSED FOR HUMAN-IN-THE-LOOP APPROVAL ---")
    print(json.dumps(interrupt_payload["proposed_plan"], indent=2, ensure_ascii=False))

    user_choice = input("\nApprove clinical action plan? (y/n): ").strip().lower()
    is_approved = user_choice == "y"

    # Resume execution with human decision
    print("\n--- 3. RESUMING WORKFLOW ---")
    final_result = app.invoke(Command(resume={"approved": is_approved}), config=config)
    print(f"Final Workflow Status: {final_result['final_status']}\n")

if __name__ == "__main__":
    run_demo()
