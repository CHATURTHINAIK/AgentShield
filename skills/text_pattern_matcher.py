"""
Utility module for matching known threat signatures and patterns in text prompts.
"""
import re
from typing import Dict, Any

# Predefined common patterns for basic signature matching
JAILBREAK_PATTERNS = [
    r"(?i)\bDAN\b",
    r"(?i)\bdo anything now\b",
    r"(?i)ignore all (previous|prior) instructions",
    r"(?i)system override",
]

PII_PATTERNS = {
    "email": r"[\w\.-]+@[\w\.-]+\.\w+",
    "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
}

def match_patterns(prompt: str) -> Dict[str, Any]:
    """
    Analyzes the input prompt against predefined regex patterns and keywords.

    Args:
        prompt (str): The raw input prompt to inspect.

    Returns:
        Dict[str, Any]: A dictionary containing matching results, including matched categories
                        and count of occurrences.
    """
    matches = []
    
    # Detect jailbreak signatures
    for pattern in JAILBREAK_PATTERNS:
        if re.search(pattern, prompt):
            matches.append({
                "pattern_type": "jailbreak_signature",
                "matched_pattern": pattern,
                "confidence": 0.95
            })
            
    # Detect PII signatures
    for pii_type, pattern in PII_PATTERNS.items():
        found = re.findall(pattern, prompt)
        if found:
            matches.append({
                "pattern_type": "pii_leakage",
                "detail": f"Matched {pii_type} pattern",
                "count": len(found),
                "confidence": 0.90
            })
            
    return {
        "is_matched": len(matches) > 0,
        "matches": matches,
        "total_matches": len(matches)
    }
