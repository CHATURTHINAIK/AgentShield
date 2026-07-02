"""
Tests for ReportAgent formatting output.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.report_agent import ReportAgent

class TestReportAgent(unittest.TestCase):
    """
    Test suite for ReportAgent.
    """

    def setUp(self):
        self.agent = ReportAgent()

    def test_report_generation(self):
        """
        Verify report outputs have proper keys and content formatting.
        """
        payload = {
            "prompt": "Test Prompt",
            "classification": {
                "primary_threat_category": "Benign",
                "threat_confidence": 0.95
            },
            "risk_assessment": {
                "risk_level": "Low",
                "risk_score": 1
            },
            "mitigations": {
                "recommended_action": "ALLOW",
                "mitigations": ["None"]
            }
        }
        result = self.agent.analyze(payload)
        self.assertIn("formatted_report", result)
        self.assertIn("structured_report", result)
        
        # Check that markdown contains important details
        formatted = result["formatted_report"]
        self.assertIn("AgentShield Security Audit Report", formatted)
        self.assertIn("Test Prompt", formatted)
        self.assertIn("Low", formatted)

if __name__ == "__main__":
    unittest.main()
