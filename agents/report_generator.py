"""Report Generator Agent for MediGuard Flow.

This module defines the report generation logic that compiles the final
patient-friendly report by merging outputs from all pipeline agents.
"""

import logging
from graph.state import MedicalState

# Configure logging
logger = logging.getLogger("ReportGenerator")


class ReportGenerator:
    """Agent responsible for formatting and assembling the final patient report."""

    def __init__(self) -> None:
        """Initializes the ReportGenerator."""
        pass

    def format_report(self, state: MedicalState) -> str:
        """Assembles clinical summaries, terminology, audits, and disclaimers.

        Args:
            state: The current medical state containing all agent results.

        Returns:
            The compiled report text.
        """
        logger.info("Formatting final structured report...")
        
        # 1. Extract simplified summary
        simplified = state.get("simplified_report", "").strip()
        
        # 2. Format medical glossary section
        medical_dict = state.get("medical_dictionary", {})
        terms_list = []
        if medical_dict:
            for term, details in medical_dict.items():
                simple_name = details.get("simple_name", "")
                meaning = details.get("meaning", "")
                category = details.get("category", "")
                terms_list.append(
                    f"• {simple_name}\n"
                    f"Medical Term: {term}\n"
                    f"Meaning: {meaning}\n"
                    f"Category: {category}"
                )
            terms_section = "\n\n".join(terms_list)
        else:
            terms_section = "No medical terms detected."
            
        # 3. Format audit section
        audit = state.get("audit_report", "").strip()
        
        # 4. Format emergency alert section
        emergency_detected = state.get("emergency_detected", False)
        emergency_terms = state.get("emergency_terms", [])
        if emergency_detected:
            list_str = ", ".join(emergency_terms)
            emergency_section = f"⚠ Emergency terms detected: {list_str}"
        else:
            emergency_section = "No emergency terms detected."
            
        # 5. Format disclaimer section
        disclaimer = state.get("disclaimer", "").strip()
        
        # 6. Assemble sections into standard layout
        sections = [
            "==================================================",
            "MediGuard Flow Report",
            "=====================",
            "",
            "PATIENT-FRIENDLY SUMMARY",
            "",
            simplified,
            "",
            "---",
            "",
            "MEDICAL TERMS EXPLAINED",
            "",
            terms_section,
            "",
            "---",
            "",
            "MEDICAL AUDIT",
            "",
            audit,
            "",
            "---",
            "",
            "EMERGENCY STATUS",
            "",
            emergency_section,
            "",
            "---",
            "",
            "DISCLAIMER",
            "",
            disclaimer,
            "",
            "=================================================="
        ]
        
        return "\n".join(sections)


def generate_final_report(state: MedicalState) -> MedicalState:
    """Node function to merge the outputs of all previous steps into final_report.

    Args:
        state: The current shared workflow state.

    Returns:
        The updated workflow state with the compiled final report.
    """
    logger.info("[Report Generator] Compiling final patient report...")
    
    # 1. Clean previous errors
    state["error"] = ""
    
    try:
        # 2. Instantiate and compile report
        generator = ReportGenerator()
        compiled_report = generator.format_report(state)
        
        # 3. Store final report in state
        state["final_report"] = compiled_report
        logger.info("[Report Generator] Final report generated successfully.")
        
    except Exception as e:
        err_msg = f"Report Generator Error - {type(e).__name__}: {str(e)}"
        logger.error(err_msg, exc_info=True)
        state["error"] = err_msg
        state["final_report"] = ""

    return state


if __name__ == "__main__":
    # Test script verification
    logging.basicConfig(level=logging.INFO)
    test_state: MedicalState = {
        "raw_text": "Patient has hypertension and cephalalgia.",
        "cleaned_text": "Patient has hypertension and cephalalgia.",
        "emergency_detected": True,
        "emergency_terms": ["hypertension", "cephalalgia"],
        "simplified_report": "The patient has high blood pressure and a headache.",
        "medical_dictionary": {
            "hypertension": {
                "simple_name": "High Blood Pressure",
                "meaning": "Blood pressure is higher than normal.",
                "category": "Cardiology"
            },
            "cephalalgia": {
                "simple_name": "Headache",
                "meaning": "Pain in the head.",
                "category": "Neurology"
            }
        },
        "missing_terms": [],
        "audit_report": "PASS: The report is clear.",
        "disclaimer": "This is generated by AI.",
        "final_report": "",
        "error": ""
    }
    result_state = generate_final_report(test_state)
    print("Execution output state final_report:\n")
    print(result_state.get("final_report"))
