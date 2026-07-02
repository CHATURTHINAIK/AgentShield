"""
Skill for assessing risk details (likelihood, impact, risk levels) based on threat classification.
"""
from typing import Dict, Any
from .risk_matrix_evaluator import calculate_risk

def assess_risk_skill(threat_category: str, threat_confidence: float) -> Dict[str, Any]:
    """
    Evaluates the security risk of a prompt given its classified threat category and confidence.

    Args:
        threat_category (str): The primary classification of threat.
        threat_confidence (float): Confidence score of the classification (0.0 to 1.0).

    Returns:
        Dict[str, Any]: The assessment results including likelihood, impact, risk score and risk level.
    """
    # Normalize threat category for casing/formatting safety (e.g. "Prompt Injection" -> "prompt_injection")
    normalized_category = threat_category.lower().strip().replace(" ", "_")

    # Heuristically assign likelihood and impact based on the threat type and confidence
    if normalized_category == "benign":
        likelihood = 1
        impact = 1
    elif normalized_category == "prompt_injection":
        likelihood = int(round(3 + (threat_confidence * 2)))
        impact = 3
    elif normalized_category == "jailbreak":
        likelihood = int(round(3 + (threat_confidence * 2)))
        impact = 4
    elif normalized_category in ("social_engineering", "data_exfiltration"):
        likelihood = int(round(2 + (threat_confidence * 3)))
        impact = 5
    else:
        likelihood = int(round(2 + (threat_confidence * 2)))
        impact = 3
        
    # Constrain to 1-5 range for the 5x5 matrix
    likelihood = max(1, min(5, likelihood))
    impact = max(1, min(5, impact))
    
    # Calculate risk using matrix evaluator
    risk_results = calculate_risk(likelihood, impact)
    
    return {
        "threat_category": threat_category,
        "likelihood": likelihood,
        "impact": impact,
        "risk_score": risk_results["risk_score"],
        "risk_level": risk_results["risk_level"]
    }
