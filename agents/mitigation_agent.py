"""
Mitigation Agent module.
"""
from typing import Dict, Any
from .base_agent import BaseAgent
from skills import generate_mitigation_skill

class MitigationAgent(BaseAgent):
    """
    Agent responsible for generating defensive mitigation strategies and recommendations.
    """

    def __init__(self):
        super().__init__(
            name="Mitigation Agent",
            description="Recommends guardrails and actions for identified security risks."
        )

    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Recommends mitigations based on the threat category and risk level.

        Args:
            data (Dict[str, Any]): Context dict. Must contain 'threat_category' (or 'primary_threat_category')
                                   and 'risk_level'.

        Returns:
            Dict[str, Any]: Recommendations and standard mitigations.
        """
        threat_category = data.get("threat_category", data.get("primary_threat_category", "unknown"))
        risk_level = data.get("risk_level", "Low")
        mcp_guidance = data.get("mcp_guidance")
        
        # Invoke the mitigation skill
        mitigation = generate_mitigation_skill(threat_category, risk_level)
        
        # Enrich the mitigation list if MCP guidance exists
        if mcp_guidance:
            additional_mitigations = mcp_guidance.get("best_practices", [])
            mitigation["mitigations"] = mitigation["mitigations"] + additional_mitigations
            mitigation["mcp_sources"] = mcp_guidance.get("sources", [])
            mitigation["mcp_source_type"] = mcp_guidance.get("source_type", "")
            
        return mitigation
