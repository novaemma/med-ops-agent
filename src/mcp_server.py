from mcp.server.mcpserver import MCPServer

# Initialize a standardized Model Context Protocol (MCP) server (MCP SDK v2)
mcp = MCPServer("Hospital-EHR-Connector")

# Mock Electronic Health Record (EHR) database
MOCK_EHR_DB = {
    "PAT-001": {
        "room": "Zimmer 12",
        "age": 68,
        "allergies": ["Paracetamol", "Penicillin"],
        "active_medications": ["Ramipril 5mg", "Metformin 500mg"],
        "conditions": ["Hypertonie", "Diabetes Typ 2"],
    },
    "PAT-002": {
        "room": "Zimmer 04",
        "age": 45,
        "allergies": [],
        "active_medications": ["Ibuprofen 400mg b. Bed."],
        "conditions": ["Post-OP Knie-TEP"],
    },
}

@mcp.tool()
def get_patient_record(patient_id: str) -> dict:
    """
    Fetch patient allergies, active medications, and pre-existing conditions
    from the hospital EHR system by anonymized patient_id (e.g., PAT-001).
    """
    record = MOCK_EHR_DB.get(patient_id.upper())
    if not record:
        return {"error": f"No EHR record found for patient_id '{patient_id}'."}
    return {"patient_id": patient_id.upper(), **record}

if __name__ == "__main__":
    # Runs the MCP server over standard stdio transport
    mcp.run()
