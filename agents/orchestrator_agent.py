"""
Orchestrator Agent module coordinating the multi-agent AI safety audit workflow.
"""
from typing import Dict, Any

from .base_agent import BaseAgent
from .classification_agent import ThreatClassificationAgent
from .risk_agent import RiskAssessmentAgent
from .mitigation_agent import MitigationAgent
from .report_agent import ReportAgent

class OrchestratorAgent(BaseAgent):
    """
    Coordinates execution of ThreatClassificationAgent, RiskAssessmentAgent,
    MitigationAgent, and ReportAgent to perform an end-to-end AI Safety audit.
    """

    def __init__(self):
        super().__init__(
            name="Orchestrator Agent",
            description="Orchestrates the prompt safety audit pipeline."
        )
        self.classification_agent = ThreatClassificationAgent()
        self.risk_agent = RiskAssessmentAgent()
        self.mitigation_agent = MitigationAgent()
        self.report_agent = ReportAgent()

    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Orchestrates the safety auditing steps for an incoming prompt.

        Args:
            data (Dict[str, Any]): Must contain 'prompt' key.

        Returns:
            Dict[str, Any]: Final safety audit report.
        """
        prompt = data.get("prompt", "")
        
        # 1. Classify Threat
        classification_results = self.classification_agent.analyze({"prompt": prompt})
        
        # 2. Assess Risk
        risk_results = self.risk_agent.analyze({
            "primary_threat_category": classification_results.get("primary_threat_category", "unknown"),
            "threat_confidence": classification_results.get("threat_confidence", 0.0)
        })
        
        # Query MCP security best practices if risk is High or Critical
        mcp_guidance = None
        risk_level = risk_results.get("risk_level", "Low")
        threat_cat = risk_results.get("threat_category", "unknown")
        if risk_level in ("High", "Critical"):
            from skills import query_mcp_guidance
            mcp_guidance = query_mcp_guidance(threat_cat)
            
        # 3. Generate Mitigations
        mitigation_results = self.mitigation_agent.analyze({
            "threat_category": threat_cat,
            "risk_level": risk_level,
            "mcp_guidance": mcp_guidance
        })
        
        # 4. Generate Report
        report_results = self.report_agent.analyze({
            "prompt": prompt,
            "classification": classification_results,
            "risk_assessment": risk_results,
            "mitigations": mitigation_results
        })
        
        return report_results
