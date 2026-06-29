"""Disclaimer Agent for MediGuard Flow.

This module defines the DisclaimerAgent class and the attach_disclaimer node
function which appends standard medical and legal disclaimers to the finalized state.
"""

import os
import logging
from graph.state import MedicalState

# Configure logging
logger = logging.getLogger("DisclaimerAgent")


class DisclaimerAgent:
    """Agent responsible for reading and providing the standard medical disclaimer."""

    def __init__(self) -> None:
        """Initializes the DisclaimerAgent."""
        pass

    def get_disclaimer(self) -> str:
        """Loads the medical disclaimer from prompts/disclaimer.md.

        Returns:
            The disclaimer text string.

        Raises:
            FileNotFoundError: If the disclaimer file does not exist.
            ValueError: If the disclaimer file is empty.
            IOError: If reading the disclaimer file fails.
        """
        current_dir = os.path.dirname(os.path.abspath(__file__))
        prompt_path = os.path.join(current_dir, "..", "prompts", "disclaimer.md")
        
        if not os.path.exists(prompt_path):
            raise FileNotFoundError(f"Disclaimer file not found at: {prompt_path}")

        try:
            with open(prompt_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
            if not content:
                raise ValueError("Disclaimer file is empty.")
            return content
          
        except Exception as e:
            if isinstance(e, (FileNotFoundError, ValueError)):
                raise
            raise IOError(f"Failed to read disclaimer file: {str(e)}") from e


def attach_disclaimer(state: MedicalState) -> MedicalState:
    """Node function to load and attach the standard disclaimer to the MedicalState.

    Args:
        state: The current shared workflow state.

    Returns:
        The updated workflow state with disclaimer attached.
    """
    logger.info("[Disclaimer Agent] Attaching medical disclaimer...")
    
    # 1. Clean previous errors
    state["error"] = ""
    
    try:
        # 2. Instantiate disclaimer agent and retrieve text
        agent = DisclaimerAgent()
        disclaimer_text = agent.get_disclaimer()
        
        # 3. Store the disclaimer in the state
        state["disclaimer"] = disclaimer_text
        logger.info("[Disclaimer Agent] Disclaimer attached successfully.")
        
    except Exception as e:
        err_msg = f"Disclaimer Agent Error - {type(e).__name__}: {str(e)}"
        logger.error(err_msg, exc_info=True)
        state["error"] = err_msg
        state["disclaimer"] = ""

    return state


if __name__ == "__main__":
    # Test script verification
    logging.basicConfig(level=logging.INFO)
    test_state: MedicalState = {
        "raw_text": "Sample clinical input.",
        "cleaned_text": "Patient has mild hypertension.",
        "emergency_detected": False,
        "emergency_terms": [],
        "simplified_report": "The patient has mild high blood pressure.",
        "medical_dictionary": {},
        "missing_terms": [],
        "audit_report": "",
        "disclaimer": "",
        "final_report": "",
        "error": ""
    }
    result_state = attach_disclaimer(test_state)
    print("Execution output state disclaimer:\n", result_state.get("disclaimer"))
    print("Execution output state error:", result_state.get("error"))
