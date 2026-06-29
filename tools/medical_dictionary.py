"""
Medical Dictionary Lookup Tool for MediGuard Flow.
Loads local medical terminology definitions from a JSON file to help identify and translate jargon.
"""

import json
import os
from typing import Dict, Optional


class MedicalDictionaryTool:
    """Tool to search and retrieve simplified translations of complex medical terms."""

    def __init__(self, data_path: Optional[str] = None):
        if data_path is None:
            # Resolve default path relative to project structure
            current_dir = os.path.dirname(os.path.abspath(__file__))
            data_path = os.path.join(current_dir, "..", "data", "medical_dictionary.json")

        self.data_path = os.path.abspath(data_path)
        self.dictionary: Dict[str, str] = self._load_dictionary()

    def _load_dictionary(self) -> Dict[str, str]:
        """Loads dictionary mapping from JSON file."""
        if not os.path.exists(self.data_path):
            # Fallback placeholder dict
            return {
                "myocardial infarction": "heart attack",
                "hypertension": "high blood pressure"
            }
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def lookup(self, term: str) -> Optional[str]:
        """
        Looks up a specific term and returns its simplified definition.

        Args:
            term (str): The medical term (case-insensitive).

        Returns:
            Optional[str]: Simplified definition or None if not found.
        """
        return self.dictionary.get(term.lower().strip())

    def find_jargon_in_text(self, text: str) -> Dict[str, str]:
        """
        Scans input text for any known complex jargon terms.

        Args:
            text (str): The clinical text to inspect.

        Returns:
            Dict[str, str]: Map of detected medical terms to simplified definitions.
        """
        matches = {}
        normalized_text = text.lower()
        for term, simple in self.dictionary.items():
            if term in normalized_text:
                matches[term] = simple
        return matches


if __name__ == "__main__":
    tool = MedicalDictionaryTool()
    print("Medical Dictionary initialized. Size:", len(tool.dictionary))
