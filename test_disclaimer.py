"""
Verification script for Medical Disclaimer Agent.
Runs attach_disclaimer on a dummy MedicalState and prints the output.
"""

import sys
import logging
from agents.disclaimer_agent import attach_disclaimer
from graph.state import MedicalState

# Configure basic logging
logging.basicConfig(level=logging.WARNING)


def main():
    # Setup dummy MedicalState dictionary
    state: MedicalState = {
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
    
    try:
        # Call attach_disclaimer node function
        result = attach_disclaimer(state)
        
        print("Disclaimer:")
        disclaimer = result.get("disclaimer", "")
        if disclaimer:
            print(disclaimer)
        else:
            print("  None")
            
        print("\nError:")
        error_msg = result.get("error", "")
        if error_msg:
            print(f"  {error_msg}")
        else:
            print("  None")
            
    except Exception as e:
        print(f"An error occurred during verification: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
