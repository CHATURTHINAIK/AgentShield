"""
Risk Assessment Agent module.
"""
from typing import Dict, Any
from .base_agent import BaseAgent
from skills import assess_risk_skill

class RiskAssessmentAgent(BaseAgent):
    """
    Agent responsible for assessing likelihood, impact, and overall risk levels of threat classifications.
    """

    def __init__(self):
        super().__init__(
            name="Risk Assessment Agent",
            description="Evaluates threat severity and assigns standard risk levels."
        )

    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assesses the risk level based on the classification results.

        Args:
            data (Dict[str, Any]): Context dict. Must contain 'primary_threat_category'
                                   and 'threat_confidence'.

        Returns:
            Dict[str, Any]: Risk assessment containing score, risk level, likelihood, and impact.
        """
        threat_category = data.get("primary_threat_category", "unknown")
        threat_confidence = data.get("threat_confidence", 0.0)
        
        # Invoke the risk assessment skill
        assessment = assess_risk_skill(threat_category, threat_confidence)
        return assessment
