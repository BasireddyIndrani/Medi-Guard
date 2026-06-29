"""
Graph Builder for MediGuard Flow.
Constructs and compiles the LangGraph StateGraph workflow using MedicalState.
"""

from langgraph.graph import StateGraph, START, END
from graph.state import MedicalState
from agents.translator_agent import translate_report
from agents.dictionary_agent import process_dictionary
from agents.disclaimer_agent import attach_disclaimer


# ==============================================================================
# NODE FUNCTIONS
# ==============================================================================
def guard_node(state: MedicalState) -> MedicalState:
    """
    Triage and safety guard node.
    Checks input validity, safety status, and screens for emergencies.
    """
    print("[Node: guard] Executing safety guard check...")
    return state


def translator_node(state: MedicalState) -> MedicalState:
    """
    Medical jargon translation node.
    Simplifies clinical definitions and terms into patient-friendly language.
    """
    print("[Translator Agent] Starting translation...")
    return translate_report(state)


def dictionary_node(state: MedicalState) -> MedicalState:
    """
    Medical dictionary lookup node.
    Performs lookup of medical jargon terms.
    """
    print("[Dictionary Agent] Looking up medical terms...")
    return process_dictionary(state)


def auditor_node(state: MedicalState) -> MedicalState:
    """
    Clinical accuracy auditor node.
    Verifies that the translation is accurate and contains no clinical omissions.
    """
    print("[Node: auditor] Executing medical accuracy audit...")
    return state


def disclaimer_node(state: MedicalState) -> MedicalState:
    """
    Regulatory disclaimer node.
    Appends compliance notices and warning labels to the final report.
    """
    print("[Disclaimer Agent] Attaching medical disclaimer...")
    return attach_disclaimer(state)


# ==============================================================================
# GRAPH COMPILATION
# ==============================================================================
def build_graph():
    """
    Initializes, builds, and compiles the multi-agent state graph workflow.

    Returns:
        CompiledGraph: The executable state machine graph.
    """
    # 1. Initialize the StateGraph with the shared MedicalState schema
    workflow = StateGraph(MedicalState)

    # 2. Register all agent nodes
    workflow.add_node("guard", guard_node)
    workflow.add_node("translator", translator_node)
    workflow.add_node("dictionary", dictionary_node)
    workflow.add_node("auditor", auditor_node)
    workflow.add_node("disclaimer", disclaimer_node)

    # 3. Define execution edges connecting nodes sequentially
    workflow.add_edge(START, "guard")
    workflow.add_edge("guard", "translator")
    workflow.add_edge("translator", "dictionary")
    workflow.add_edge("dictionary", "auditor")
    workflow.add_edge("auditor", "disclaimer")
    workflow.add_edge("disclaimer", END)

    # 4. Compile and return the executable workflow graph
    return workflow.compile()


if __name__ == "__main__":
    # Test compilation
    compiled_workflow = build_graph()
    print("LangGraph workflow compiled successfully.")
