"""Medical Dictionary Agent for MediGuard Flow.

This module defines the DictionaryAgent class and the process_dictionary node
function which integrates local medical dictionary lookup into the LangGraph workflow.
"""

import logging
from typing import Dict, Any
from tools.dictionary_lookup import lookup_terms
from graph.state import MedicalState

# Configure logger
logger = logging.getLogger("DictionaryAgent")


class DictionaryAgent:
    """Agent responsible for identifying and simplifying medical terminology in clinical text."""

    def __init__(self) -> None:
        """Initializes the DictionaryAgent."""
        pass

    def execute(self, text: str) -> Dict[str, Any]:
        """Scans clinical text to resolve medical terms.

        Args:
            text: The clinical text report to scan.

        Returns:
            A dictionary containing:
                - "found_terms" (Dict[str, Dict[str, str]]): Mapping of matched terms to details.
                - "missing_terms" (List[str]): List of detected medical terms not in the dictionary.
        """
        logger.info("Executing medical term lookup on input text...")
        return lookup_terms(text)


def process_dictionary(state: MedicalState) -> MedicalState:
    """Node function to execute the dictionary lookup on the cleaned text in state.

    Args:
        state: The current shared workflow state.

    Returns:
        The updated workflow state with the medical dictionary findings and missing terms.
    """
    logger.info("[Dictionary Agent] Starting medical dictionary lookup...")
    
    # 1. Clean previous errors
    state["error"] = ""
    
    # 2. Extract and validate cleaned text
    cleaned_text = state.get("cleaned_text", "")
    if not cleaned_text or not cleaned_text.strip():
        err_msg = "Cleaned text input is empty. Skipping dictionary lookup."
        logger.warning(err_msg)
        state["medical_dictionary"] = {}
        state["missing_terms"] = []
        return state

    try:
        # 3. Instantiate dictionary agent and execute lookup
        agent = DictionaryAgent()
        lookup_result = agent.execute(cleaned_text)
        
        # 4. Store findings in state keys
        state["medical_dictionary"] = lookup_result.get("found_terms", {})
        state["missing_terms"] = lookup_result.get("missing_terms", [])
        
        logger.info(
            "[Dictionary Agent] Completed. Found %d terms, %d terms missing.",
            len(state["medical_dictionary"]),
            len(state["missing_terms"])
        )
    except Exception as e:
        err_msg = f"Dictionary Agent Error - {type(e).__name__}: {str(e)}"
        logger.error(err_msg, exc_info=True)
        state["error"] = err_msg
        state["medical_dictionary"] = {}
        state["missing_terms"] = []

    return state


if __name__ == "__main__":
    # Setup basic logging configuration for standalone run
    logging.basicConfig(level=logging.INFO)
    test_state: MedicalState = {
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
    result_state = process_dictionary(test_state)
    print("Found terms in dictionary:", list(result_state["medical_dictionary"].keys()))
    print("Missing terms count:", len(result_state["missing_terms"]))
    print("Error:", result_state.get("error"))
