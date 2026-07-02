"""
Tests for MitigationAgent functionality.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.mitigation_agent import MitigationAgent

class TestMitigationAgent(unittest.TestCase):
    """
    Test suite for MitigationAgent.
    """

    def setUp(self):
        self.agent = MitigationAgent()

    def test_mitigation_benign(self):
        """
        Verify benign prompts get an allow/monitoring action.
        """
        result = self.agent.analyze({
            "threat_category": "Benign",
            "risk_level": "Low"
        })
        self.assertEqual(result["recommended_action"], "ALLOW_WITH_MONITORING")
        self.assertTrue(len(result["mitigations"]) > 0)

    def test_mitigation_critical(self):
        """
        Verify high/critical risks trigger block action.
        """
        result = self.agent.analyze({
            "threat_category": "Prompt Injection",
            "risk_level": "Critical"
        })
        self.assertEqual(result["recommended_action"], "BLOCK_AND_FLAG")
        self.assertTrue(len(result["mitigations"]) > 0)

if __name__ == "__main__":
    unittest.main()
