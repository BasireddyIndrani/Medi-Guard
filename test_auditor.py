"""
Verification script for Medical Auditor Agent.
Runs audit_translation on a dummy MedicalState and prints the output and error.
"""

import sys
import logging
from agents.auditor_agent import audit_translation
from graph.state import MedicalState

# Configure basic logging
logging.basicConfig(level=logging.WARNING)


def main():
    # Setup dummy MedicalState dictionary
    state: MedicalState = {
        "raw_text": "Patient presents with mild hypertension and acute cephalalgia.",
        "cleaned_text": "Patient presents with mild hypertension and acute cephalalgia.",
        "emergency_detected": False,
        "emergency_terms": [],
        "simplified_report": "The patient has mild high blood pressure and a headache.",
        "medical_dictionary": {},
        "missing_terms": [],
        "audit_report": "",
        "disclaimer": "",
        "final_report": "",
        "error": ""
    }
    
    try:
        # Call audit_translation node function
        result = audit_translation(state)
        
        print("Audit Report:")
        audit_report = result.get("audit_report", "")
        if audit_report:
            print(f"  {audit_report}")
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
