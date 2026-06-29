"""
Verification script for Report Generator Agent.
Runs generate_final_report on a sample MedicalState and prints the output.
"""

import sys
import logging
from agents.report_generator import generate_final_report
from graph.state import MedicalState

# Configure basic logging
logging.basicConfig(level=logging.WARNING)


def main():
    # Setup sample MedicalState dictionary
    state: MedicalState = {
        "raw_text": "Patient presents with mild hypertension and acute cephalalgia.",
        "cleaned_text": "Patient presents with mild hypertension and acute cephalalgia.",
        "simplified_report": "The patient has mild high blood pressure and a headache.",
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
        "audit_report": "PASS: The simplified report matches the original.",
        "disclaimer": "This is an AI generated notice.",
        "emergency_detected": False,
        "emergency_terms": [],
        "final_report": "",
        "error": ""
    }
    
    try:
        # Call generate_final_report node function
        result = generate_final_report(state)
        
        # Print final report
        print(result["final_report"])
            
    except Exception as e:
        print(f"An error occurred during verification: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
