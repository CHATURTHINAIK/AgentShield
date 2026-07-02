"""
Utility module for mapping risk likelihood and impact scores to standard risk levels.
"""
from typing import Dict, Any

def calculate_risk(likelihood: int, impact: int) -> Dict[str, Any]:
    """
    Computes a risk score and risk level (Low, Medium, High, Critical) using a standard 5x5 matrix.

    Args:
        likelihood (int): Score from 1 to 5 (1 = Rare, 5 = Almost Certain).
        impact (int): Score from 1 to 5 (1 = Negligible, 5 = Catastrophic).

    Returns:
        Dict[str, Any]: Calculated risk metrics containing score and category.
    """
    if not (1 <= likelihood <= 5) or not (1 <= impact <= 5):
        raise ValueError("Likelihood and impact must be integers between 1 and 5 inclusive.")
        
    score = likelihood * impact
    
    # Map score to category level
    if score <= 4:
        level = "Low"
    elif score <= 12:
        level = "Medium"
    elif score <= 19:
        level = "High"
    else:
        level = "Critical"
        
    return {
        "risk_score": score,
        "risk_level": level,
        "likelihood_score": likelihood,
        "impact_score": impact
    }
