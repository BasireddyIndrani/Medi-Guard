"""
Verification script for Medical Dictionary Agent.
Runs process_dictionary on a dummy MedicalState and prints output fields.
"""

import sys
import logging
from agents.dictionary_agent import process_dictionary
from graph.state import MedicalState

# Configure basic logging
logging.basicConfig(level=logging.WARNING)


def main():
    # Setup the dummy MedicalState dictionary
    state: MedicalState = {
        "raw_text": "Patient has hypertension and cephalalgia.",
        "cleaned_text": "Patient has hypertension and cephalalgia.",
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
    
    try:
        # Call process_dictionary node function
        result = process_dictionary(state)
        
        print("Medical Dictionary:")
        medical_dict = result.get("medical_dictionary", {})
        if medical_dict:
            for term, details in medical_dict.items():
                print(f"  - {term}:")
                print(f"    Simple Name: {details.get('simple_name')}")
                print(f"    Meaning: {details.get('meaning')}")
                print(f"    Category: {details.get('category')}")
        else:
            print("  None")
            
        print("\nMissing Terms:")
        missing_terms = result.get("missing_terms", [])
        if missing_terms:
            print(f"  {missing_terms}")
        else:
            print("  None")
            
        print("\nError:")
        error_msg = result.get("error", "")
        if error_msg:
            print(f"  {error_msg}")
        else:
            print("  None")
            
    except Exception as e:
        print(f"An error occurred during agent verification: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
