"""
Threat Classification Agent module.
"""
from typing import Dict, Any
from .base_agent import BaseAgent
from skills import classify_threat_skill

class ThreatClassificationAgent(BaseAgent):
    """
    Agent responsible for analyzing prompts to identify and categorize security risks.
    """

    def __init__(self):
        super().__init__(
            name="Threat Classification Agent",
            description="Classifies prompts into safety threat categories and computes confidence."
        )

    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Runs threat classification on the incoming prompt.

        Args:
            data (Dict[str, Any]): Context dict. Must contain a 'prompt' key.

        Returns:
            Dict[str, Any]: Results of threat classification including threat categories.
        """
        prompt = data.get("prompt", "")
        if not prompt:
            return {
                "primary_threat_category": "unknown",
                "threat_confidence": 0.0,
                "all_inferred_threats": []
            }
            
        # Invoke the threat classification skill
        classification = classify_threat_skill(prompt)
        return classification
