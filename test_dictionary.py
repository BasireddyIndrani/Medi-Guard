"""
Verification script for Medical Dictionary Lookup functionality.
Runs lookup_terms on test text and prints found/missing terms.
"""

import sys
import logging
from tools.dictionary_lookup import lookup_terms

# Configure basic logging
logging.basicConfig(level=logging.WARNING)


def main():
    test_phrase = "Patient has hypertension and cephalalgia."
    print(f"Testing lookup_terms with text: \"{test_phrase}\"\n")
    
    try:
        results = lookup_terms(test_phrase)
        
        print("Found Terms:")
        found_terms = results.get("found_terms", {})
        if found_terms:
            for term, details in found_terms.items():
                print(f"  - {term}:")
                print(f"    Simple Name: {details.get('simple_name')}")
                print(f"    Meaning: {details.get('meaning')}")
                print(f"    Category: {details.get('category')}")
        else:
            print("  None")
            
        print("\nMissing Terms:")
        missing_terms = results.get("missing_terms", [])
        if missing_terms:
            print(f"  Total missing terms count: {len(missing_terms)}")
            print(f"  Sample missing terms: {', '.join(missing_terms[:10])}...")
        else:
            print("  None")
            
    except Exception as e:
        print(f"An error occurred during verification: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
