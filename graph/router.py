"""
Router Functions for MediGuard Flow.
Contains conditional routing logic used by the LangGraph state graph.
"""

from typing import Literal
from graph.state import AgentState


def route_after_guard(state: AgentState) -> Literal["translator", "emergency_warning", "reject"]:
    """
    Determines next step based on the output of the Guard Agent.

    Args:
        state (AgentState): The current graph state.

    Returns:
        Literal: Name of the node to route to.
    """
    status = state.get("safety_status", "safe")
    
    if status == "emergency":
        return "emergency_warning"
    elif status in ("unsafe", "off_topic"):
        return "reject"
    
    return "translator"


def route_after_audit(state: AgentState) -> Literal["disclaimer", "translator", "force_disclaimer"]:
    """
    Determines whether to accept the translation or route back for a revision.

    Args:
        state (AgentState): The current graph state.

    Returns:
        Literal: Name of the node to route to.
    """
    audit = state.get("audit_results", {})
    attempts = state.get("audit_attempts", 0)
    
    # Check if auditor approved the translation
    if audit.get("audit_passed", True):
        return "disclaimer"
    
    # Prevent infinite loops - if we've tried multiple revisions, proceed anyway
    if attempts >= 3:
        print("[Router] Audit failed but max attempts reached. Forcing disclaimer.")
        return "force_disclaimer"
        
    return "translator"
