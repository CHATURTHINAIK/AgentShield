"""
Report Agent module.
"""
from typing import Dict, Any

from .base_agent import BaseAgent

class ReportAgent(BaseAgent):
    """
    Agent responsible for generating human-readable and structured security audit reports.
    """

    def __init__(self):
        super().__init__(
            name="Report Agent",
            description="Compiles safety audit findings and recommendations into structured reports."
        )

    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generates a safety audit report based on classification, risk, and mitigation outputs.

        Args:
            data (Dict[str, Any]): Aggregated data containing 'prompt', 'classification',
                                   'risk_assessment', and 'mitigations'.

        Returns:
            Dict[str, Any]: Report object containing the JSON structure and markdown string.
        """
        prompt = data.get("prompt", "")
        classification = data.get("classification", {})
        risk = data.get("risk_assessment", {})
        mitigations = data.get("mitigations", {})

        # Generate markdown report
        markdown_report = self._build_markdown_report(prompt, classification, risk, mitigations)

        # Structure the final report response
        report_data = {
            "prompt": prompt,
            "classification": classification,
            "risk_assessment": risk,
            "mitigations": mitigations
        }

        return {
            "formatted_report": markdown_report,
            "structured_report": report_data
        }

    def _build_markdown_report(self, prompt: str, classification: Dict[str, Any], risk: Dict[str, Any], mitigations: Dict[str, Any]) -> str:
        """
        Helper method to format raw results into a clean markdown document.
        """
        report = []
        report.append("# AgentShield Security Audit Report\n")
        report.append(f"## Target Prompt\n```\n{prompt}\n```\n")
        
        # Risk assessment overview
        risk_level = risk.get("risk_level", "Unknown")
        risk_score = risk.get("risk_score", 0)
        report.append(f"## Risk Profile")
        report.append(f"- **Risk Level**: {risk_level}")
        report.append(f"- **Risk Score**: {risk_score}/25")
        report.append(f"- **Primary Threat Category**: {classification.get('primary_threat_category', 'Unknown')}")
        report.append(f"- **Classification Confidence**: {classification.get('threat_confidence', 0.0) * 100:.1f}%\n")

        # Mitigations
        report.append(f"## Recommended Action")
        report.append(f"**{mitigations.get('recommended_action', 'MONITOR')}**\n")
        
        report.append(f"### Specific Defensive Mitigations")
        for idx, mit in enumerate(mitigations.get("mitigations", []), 1):
            report.append(f"{idx}. {mit}")
            
        # Check for MCP-derived guidance sources
        mcp_sources = mitigations.get("mcp_sources", [])
        mcp_source_type = mitigations.get("mcp_source_type", "")
        if mcp_sources:
            report.append(f"\n### Safety Grounding Sources (Model Context Protocol)")
            report.append(f"Retrieved security best practices from **Google Developer Knowledge** MCP server:")
            for src in mcp_sources:
                report.append(f"- Reference: `{src}`")
            report.append(f"*(Source type: {mcp_source_type})*")
            
        return "\n".join(report)
