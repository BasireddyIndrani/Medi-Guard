"""
MediGuard Flow Graph Verification Test
Executes the Compiled LangGraph Workflow locally with a mock state.
"""

from graph.builder import build_graph


def main():
    # 1. Compile the StateGraph workflow
    print("--- 1. Building LangGraph Workflow ---")
    graph = build_graph()
    print("Graph built and compiled successfully.\n")

    # 2. Setup initial MedicalState with dummy values
    print("--- 2. Setting Up Mock Initial State ---")
    initial_state = {
        "raw_text": "Patient presents with mild hypertension and acute cephalalgia.",
        "cleaned_text": "Patient presents with mild hypertension and acute cephalalgia.",
        "emergency_detected": False,
        "emergency_terms": [],
        "simplified_report": "",
        "medical_dictionary": {},
        "missing_terms": [],
        "audit_report": "",
        "disclaimer": "",
        "final_report": "",
        "error": ""
    }
    print(f"Initial State Input: {initial_state}\n")

    # 3. Execute the graph workflow
    print("--- 3. Running LangGraph Workflow Execution ---")
    # Each node function will print a message showing which node is executing
    final_state = graph.invoke(initial_state)
    print("Workflow execution completed.\n")

    # 4. Display the resulting final state
    print("--- 4. Final State Results ---")
    for key, value in final_state.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
