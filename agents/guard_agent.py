"""
Guard Agent for MediGuard Flow.
Runs safety analysis by scanning patient records for emergency terms.
"""

from graph.state import MedicalState
from tools.emergency_checker import detect_emergency_terms


def run_guard_agent(state: MedicalState) -> MedicalState:
    """
    Executes safety triage checking on the cleaned text in MedicalState.

    Args:
        state (MedicalState): The current shared workflow state.

    Returns:
        MedicalState: The updated workflow state with emergency analysis results.
    """
    # 1. Read input text from the state
    cleaned_text = state.get("cleaned_text", "")

    # 2. Call the emergency checker function
    results = detect_emergency_terms(cleaned_text)

    # 3. Update state with evaluation outcomes
    state["emergency_detected"] = results["emergency_detected"]
    state["emergency_terms"] = results["matched_terms"]

    # 4. Print safety logs to stdout
    print(f"Emergency detected: {state['emergency_detected']}")
    print("\nMatched terms:")
    if state["emergency_terms"]:
        for term in state["emergency_terms"]:
            print(f"- {term}")
    else:
        print("None")

    # 5. Return the updated state
    return state


class GuardAgent:
    """Class wrapper for the Guard Agent safety analysis node (backward compatibility)."""

    def __init__(self):
        pass

    def run(self, state: MedicalState) -> MedicalState:
        """Runs the guard agent safety scan."""
        return run_guard_agent(state)
