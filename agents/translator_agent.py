"""
Translator Agent for MediGuard Flow.
Translates complex clinical text and jargon into simplified patient-friendly language.
"""

import os
import logging
import httpx
from typing import Dict, Any
from tools.llm import get_llm
from graph.state import MedicalState
from langchain_core.prompts import PromptTemplate

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TranslatorAgent")


class TranslatorAgent:
    """Agent responsible for simplifying medical jargon into layperson terms using ChatOllama."""

    def __init__(self):
        """Initializes the TranslatorAgent, loading configured LLM and prompt template."""
        self.llm = get_llm(temperature=0.3)
        self.prompt_template = self._load_prompt()

    def _load_prompt(self) -> str:
        """Loads prompt instructions from prompts/translator.md."""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        prompt_path = os.path.join(current_dir, "..", "prompts", "translator.md")
        if os.path.exists(prompt_path):
            with open(prompt_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    return content
        logger.warning("Prompt file prompts/translator.md not found or empty. Using default fallback prompt.")
        return "You are an expert medical AI assistant. Convert complex medical reports into simple English."

    def execute(self, text: str) -> str:
        """
        Translates and simplifies complex medical terminology in text.

        Args:
            text (str): Raw clinical text/report content.

        Returns:
            str: Simplified patient-friendly medical explanation.
        """
        logger.info(f"Executing translation for input text of length {len(text)}...")
        
        prompt = PromptTemplate.from_template(
            "{instructions}\n\nMedical Report to Simplify:\n{text}"
        )
        chain = prompt | self.llm
        
        # Invoke the chain
        response = chain.invoke({
            "instructions": self.prompt_template,
            "text": text
        })
        
        if response is None:
            raise ValueError("Ollama returned an empty response object.")
            
        # Robustly handle both response.content (AIMessage) and response (string)
        if hasattr(response, "content"):
            result = response.content
        else:
            result = response
            
        if not result or not str(result).strip():
            raise ValueError("Ollama returned an empty response content.")
            
        return str(result).strip()


def translate_report(state: MedicalState) -> MedicalState:
    """
    Translates the clinical report in state["cleaned_text"] to simplified language.
    Guarantees no crashes by handling all validation, connection, and LLM exceptions.

    Args:
        state (MedicalState): The current shared workflow state.

    Returns:
        MedicalState: The updated workflow state.
    """
    logger.info("[Translator Agent] Starting translation...")
    
    # 1. Clean previous translator errors
    state["error"] = ""
    
    # 2. Extract and validate cleaned text
    cleaned_text = state.get("cleaned_text", "")
    if not cleaned_text or not cleaned_text.strip():
        err_msg = "Empty report: Cleaned text input is empty."
        logger.warning(err_msg)
        state["error"] = err_msg
        return state

    try:
        # 3. Instantiate translator agent
        agent = TranslatorAgent()
        
        # 4. Invoke LLM simplification
        simplified_result = agent.execute(cleaned_text.strip())
        
        # 5. Save output inside state["simplified_report"]
        state["simplified_report"] = simplified_result
        logger.info("[Translator Agent] Translation completed successfully.")
        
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
        err_msg = f"Translator Agent Error - {type(e).__name__}: {str(e)}"
        logger.error(err_msg, exc_info=True)
        state["error"] = err_msg

    return state


if __name__ == "__main__":
    # Test script verification
    test_state: MedicalState = {
        "raw_text": "Sample clinical input.",
        "cleaned_text": "Sample clinical input.",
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
    result_state = translate_report(test_state)
    print("Execution output state simplified_report:", result_state.get("simplified_report"))
    print("Execution output state error:", result_state.get("error"))
