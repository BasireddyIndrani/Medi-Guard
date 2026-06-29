"""
Emergency Checker Tool for MediGuard Flow.
Scans clinical or user text inputs against high-risk emergency terms/phrases.
"""

import json
import os
from typing import Dict, Any, List


def _load_emergency_dataset() -> List[Dict[str, Any]]:
    """
    Safely resolves the path and loads the emergency keywords JSON dataset.

    Returns:
        List[Dict[str, Any]]: The loaded keyword records, or an empty list if loading fails.
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, "..", "data", "emergency_keywords.json")
    
    if not os.path.exists(data_path):
        return []

    try:
        with open(data_path, "r", encoding="utf-8") as f:
            dataset = json.load(f)
            if isinstance(dataset, list):
                return dataset
            return []
    except Exception:
        return []


def detect_emergency_terms(text: str) -> Dict[str, Any]:
    """
    Performs case-insensitive matching on the input text to detect emergency medical terms.

    Args:
        text (str): The clinical report or query to analyze.

    Returns:
        Dict[str, Any]: A dictionary containing:
            - "emergency_detected" (bool): True if at least one emergency term was matched.
            - "matched_terms" (List[str]): List of matched keyword names without duplicates.
            - "highest_severity" (str): The highest severity found among matches ("High", "Medium", "Low", or "").
            - "categories" (List[str]): Unique categories identified in the matched terms.
    """
    # 1. Handle empty text input
    if not text or not text.strip():
        return {
            "emergency_detected": False,
            "matched_terms": [],
            "highest_severity": "",
            "categories": []
        }

    # 2. Handle missing or failed dataset
    dataset = _load_emergency_dataset()
    if not dataset:
        return {
            "emergency_detected": False,
            "matched_terms": [],
            "highest_severity": "",
            "categories": []
        }

    text_lower = text.lower()
    matched_terms: List[str] = []
    categories: List[str] = []
    highest_severity = ""
    
    # Severity ranking dictionary to compare levels
    severity_ranks = {"High": 3, "Medium": 2, "Low": 1, "": 0}
    highest_rank = 0

    # 3. Perform matching and statistics collection
    for item in dataset:
        term = item.get("term", "").strip()
        if not term:
            continue
        
        term_lower = term.lower()
        
        # Check if the term exists in the normalized input text
        if term_lower in text_lower:
            if term not in matched_terms:
                matched_terms.append(term)
                
                # Check and update highest severity
                sev = item.get("severity", "")
                rank = severity_ranks.get(sev, 0)
                if rank > highest_rank:
                    highest_rank = rank
                    highest_severity = sev
                
                # Append category if it's new
                cat = item.get("category", "")
                if cat and cat not in categories:
                    categories.append(cat)

    return {
        "emergency_detected": len(matched_terms) > 0,
        "matched_terms": matched_terms,
        "highest_severity": highest_severity,
        "categories": categories
    }


# ==============================================================================
# CLASS WRAPPER FOR BACKWARD COMPATIBILITY
# ==============================================================================
class EmergencyCheckerTool:
    """Tool to check input for immediate high-risk medical emergency terminology."""

    def __init__(self, data_path: str = None):
        pass

    def check_for_emergencies(self, text: str) -> List[str]:
        """Backward compatible check method returning matched term names."""
        res = detect_emergency_terms(text)
        return res["matched_terms"]


if __name__ == "__main__":
    # Test script verification
    test_phrase = "Patient was rushed with severe chest pain and heart attack."
    results = detect_emergency_terms(test_phrase)
    print("Test Results:", results)
