"""Medical Auditor Agent for MediGuard Flow.

This module defines the AuditorAgent class and the audit_translation node
function which checks the simplified medical translation against the original report.
"""

import os
import logging
import httpx
from typing import Dict, Any
from tools.llm import get_llm
from graph.state import MedicalState
from langchain_core.prompts import PromptTemplate

# Configure logging
logger = logging.getLogger("AuditorAgent")


class AuditorAgent:
    """Agent responsible for checking the simplified medical summary against the original source."""

    def __init__(self) -> None:
        """Initializes the AuditorAgent by loading the LLM and prompt template."""
        self.llm = get_llm(temperature=0.0)
        self.prompt_template = self._load_prompt()

    def _load_prompt(self) -> str:
        """Loads prompt instructions from prompts/auditor.md.

        Returns:
            The raw text content of the auditor prompt template.
        """
        current_dir = os.path.dirname(os.path.abspath(__file__))
        prompt_path = os.path.join(current_dir, "..", "prompts", "auditor.md")
        if os.path.exists(prompt_path):
            try:
                with open(prompt_path, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content:
                        return content
            except Exception as e:
                logger.error("Failed to read prompts/auditor.md: %s", e)
        logger.warning("Prompt file prompts/auditor.md not found or empty. Using default fallback prompt.")
        return (
            "You are an expert clinical reviewer. Compare the original medical report "
            "and the simplified report. Output PASS: <reason> or WARNING: <reason>."
        )

    def execute(self, original_text: str, simplified_report: str) -> str:
        """Compares original medical text and the simplified version for accuracy.

        Args:
            original_text: The raw source medical text.
            simplified_report: The simplified translation summary.

        Returns:
            The audit evaluation text response from the LLM.

        Raises:
            ValueError: If the LLM returns an empty response.
        """
        logger.info("Executing translation accuracy audit...")
        
        prompt = PromptTemplate.from_template(
            "{instructions}\n\nOriginal Medical Report:\n{original_text}\n\nSimplified Report:\n{simplified_report}"
        )
        chain = prompt | self.llm
        
        response = chain.invoke({
            "instructions": self.prompt_template,
            "original_text": original_text,
            "simplified_report": simplified_report
        })
        
        if response is None:
            raise ValueError("Ollama returned an empty response object.")
            
        if hasattr(response, "content"):
            result = response.content
        else:
            result = response
            
        if not result or not str(result).strip():
            raise ValueError("Ollama returned empty response content.")
            
        return str(result).strip()


def audit_translation(state: MedicalState) -> MedicalState:
    """Node function to audit the translation for medical accuracy and omissions.

    Args:
        state: The current shared workflow state.

    Returns:
        The updated workflow state with the audit report or error.
    """
    logger.info("[Auditor Agent] Starting translation audit...")
    
    # 1. Clean previous auditor errors
    state["error"] = ""
    
    # 2. Extract and validate input values
    cleaned_text = state.get("cleaned_text", "")
    simplified_report = state.get("simplified_report", "")
    
    if not cleaned_text or not cleaned_text.strip():
        err_msg = "Validation failed: Cleaned text input is empty."
        logger.warning(err_msg)
        state["error"] = err_msg
        return state
        
    if not simplified_report or not simplified_report.strip():
        err_msg = "Validation failed: Simplified report input is empty."
        logger.warning(err_msg)
        state["error"] = err_msg
        return state

    try:
        # 3. Instantiate auditor agent and execute verification
        agent = AuditorAgent()
        audit_result = agent.execute(cleaned_text.strip(), simplified_report.strip())
        
        # 4. Save audit outcome in state
        state["audit_report"] = audit_result
        logger.info("[Auditor Agent] Audit completed successfully.")
        
    except (httpx.ConnectError, httpx.ConnectTimeout, ConnectionRefusedError) as e:
        err_msg = f"Connection refused: Ollama may not be running. Error: {str(e)}"
        logger.error(err_msg)
        state["error"] = err_msg
    except httpx.TimeoutException as e:
        err_msg = f"Timeout: Ollama request timed out. Error: {str(e)}"
        logger.error(err_msg)
        state["error"] = err_msg
    except ValueError as e:
        err_msg = f"Invalid response: {str(e)}"
        logger.error(err_msg)
        state["error"] = err_msg
    except Exception as e:
        err_msg = f"Auditor Agent Error - {type(e).__name__}: {str(e)}"
        logger.error(err_msg, exc_info=True)
        state["error"] = err_msg

    return state


if __name__ == "__main__":
    # Test script verification
    logging.basicConfig(level=logging.INFO)
    test_state: MedicalState = {
        "raw_text": "Sample clinical input.",
        "cleaned_text": "Patient has mild hypertension and cephalalgia.",
        "emergency_detected": False,
        "emergency_terms": [],
        "simplified_report": "The patient has high blood pressure and a headache.",
        "medical_dictionary": {},
        "missing_terms": [],
        "audit_report": "",
        "disclaimer": "",
        "final_report": "",
        "error": ""
    }
    result_state = audit_translation(test_state)
    print("Execution output state audit_report:", result_state.get("audit_report"))
    print("Execution output state error:", result_state.get("error"))
