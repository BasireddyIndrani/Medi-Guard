# Import translate_report from agents.translator_agent
from agents.translator_agent import translate_report
# Import MedicalState
from graph.state import MedicalState


def main():
    # Create a dummy MedicalState with sample text
    state: MedicalState = {
        "raw_text": "Patient presents with acute cephalalgia and uncontrolled hypertension.",
        "cleaned_text": "Patient presents with acute cephalalgia and uncontrolled hypertension.",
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

    # Call translate_report(state)
    result = translate_report(state)

    # Print Simplified Report and Error
    print("Simplified Report:")
    print(result.get("simplified_report"))
    print("\nError:")
    print(result.get("error"))


if __name__ == "__main__":
    main()
