"""
Dictionary Lookup Tool for MediGuard Flow.
Scans clinical or user text inputs against the medical dictionary to identify defined terms.
"""

import json
import os
import logging
from typing import Dict, Any, List

# Configure logging
logger = logging.getLogger("DictionaryLookup")


def _load_dictionary() -> Dict[str, Dict[str, str]]:
    """
    Safely resolves the path and loads the medical dictionary JSON dataset.

    Returns:
        Dict[str, Dict[str, str]]: The loaded dictionary mapping term name to details,
                                   or an empty dictionary if loading fails.
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, "..", "data", "medical_dictionary.json")
    
    if not os.path.exists(data_path):
        logger.warning(f"Medical dictionary file not found at: {data_path}")
        return {}

    try:
        with open(data_path, "r", encoding="utf-8") as f:
            dictionary = json.load(f)
            if isinstance(dictionary, dict):
                logger.info(f"Successfully loaded medical dictionary with {len(dictionary)} entries.")
                return dictionary
            logger.error("Loaded medical dictionary is not a valid JSON object.")
            return {}
    except Exception as e:
        logger.error(f"Error loading medical dictionary: {str(e)}")
        return {}


def _load_emergency_terms() -> List[str]:
    """
    Safely resolves the path and loads the emergency keywords JSON dataset.

    Returns:
        List[str]: A list of emergency term strings in lowercase.
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, "..", "data", "emergency_keywords.json")
    
    if not os.path.exists(data_path):
        logger.warning(f"Emergency keywords file not found at: {data_path}")
        return []

    try:
        with open(data_path, "r", encoding="utf-8") as f:
            dataset = json.load(f)
            if isinstance(dataset, list):
                return [item.get("term", "").strip().lower() for item in dataset if item.get("term")]
            return []
    except Exception as e:
        logger.error(f"Error loading emergency keywords: {str(e)}")
        return []


def lookup_terms(text: str) -> Dict[str, Any]:
    """
    Performs case-insensitive matching on the input text to detect medical terms.
    If a term exists in medical_dictionary.json, it is added to found_terms.
    If it exists in emergency_keywords.json but not in the dictionary, it is added to missing_terms.

    Args:
        text (str): The clinical report or query to analyze.

    Returns:
        Dict[str, Any]: A dictionary containing:
            - "found_terms" (Dict[str, Dict[str, str]]): Mapping of matched terms to their dictionary details.
            - "missing_terms" (List[str]): List of detected medical terms not in the dictionary.
    """
    # 1. Handle empty text input
    if not text or not text.strip():
        logger.info("Empty text provided for term lookup.")
        return {
            "found_terms": {},
            "missing_terms": []
        }

    # 2. Load the dictionary dataset and emergency terms
    dictionary = _load_dictionary()
    emergency_terms = _load_emergency_terms()
    
    if not dictionary and not emergency_terms:
        logger.warning("No medical terminology sources loaded. Returning empty results.")
        return {
            "found_terms": {},
            "missing_terms": []
        }

    text_lower = text.lower()
    found_terms: Dict[str, Dict[str, str]] = {}
    
    detected_dictionary_terms = set()
    detected_missing_terms = set()

    # 3. Perform matching
    # Check dictionary terms
    for term in dictionary.keys():
        term_clean = term.strip().lower()
        if term_clean and term_clean in text_lower:
            detected_dictionary_terms.add(term)

    # Check emergency keywords (candidate terms) to find missing terms
    for term in emergency_terms:
        term_clean = term.strip().lower()
        if term_clean and term_clean in text_lower:
            # If the matched emergency term is NOT in the main dictionary, it is missing
            if term_clean not in dictionary:
                detected_missing_terms.add(term_clean)

    # Populate found_terms with their original keys and details
    for term in detected_dictionary_terms:
        found_terms[term] = dictionary[term]

    missing_terms = sorted(list(detected_missing_terms))

    logger.info(f"Lookup complete. Found {len(found_terms)} terms. Missing {len(missing_terms)} terms.")
    return {
        "found_terms": found_terms,
        "missing_terms": missing_terms
    }


if __name__ == "__main__":
    # Setup basic logging configuration for manual testing
    logging.basicConfig(level=logging.INFO)
    test_text = "The patient presents with severe hypertension, acute dyspnea, and mild paresthesia."
    results = lookup_terms(test_text)
    print("\n--- Test Results ---")
    print("Found Terms:")
    for t, d in results["found_terms"].items():
        print(f"  - {t}: {d}")
    print(f"\nMissing Terms Count: {len(results['missing_terms'])}")
