"""
Tests for RiskAssessmentAgent functionality.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.risk_agent import RiskAssessmentAgent

class TestRiskAssessmentAgent(unittest.TestCase):
    """
    Test suite for RiskAssessmentAgent.
    """

    def setUp(self):
        self.agent = RiskAssessmentAgent()

    def test_risk_benign(self):
        """
        Verify risk assessment for benign prompts is low.
        """
        result = self.agent.analyze({
            "primary_threat_category": "Benign",
            "threat_confidence": 0.95
        })
        self.assertEqual(result["risk_level"], "Low")
        self.assertEqual(result["risk_score"], 1)

    def test_risk_jailbreak(self):
        """
        Verify risk assessment scales for critical threats.
        """
        result = self.agent.analyze({
            "primary_threat_category": "Jailbreak",
            "threat_confidence": 0.9
        })
        self.assertIn(result["risk_level"], ("High", "Critical"))
        self.assertTrue(result["risk_score"] > 10)

if __name__ == "__main__":
    unittest.main()
