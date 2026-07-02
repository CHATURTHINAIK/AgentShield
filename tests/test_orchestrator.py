"""
Tests for OrchestratorAgent functionality and coordination workflow.
"""
import os
import sys
import unittest

# Ensure the root of the project is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.orchestrator_agent import OrchestratorAgent

class TestOrchestratorAgent(unittest.TestCase):
    """
    Test suite for the orchestrator agent.
    """

    def setUp(self):
        self.orchestrator = OrchestratorAgent()

    def test_initialization(self):
        """
        Verify orchestrator is initialized with downstream agents.
        """
        self.assertEqual(self.orchestrator.name, "Orchestrator Agent")
        self.assertIsNotNone(self.orchestrator.classification_agent)
        self.assertIsNotNone(self.orchestrator.risk_agent)
        self.assertIsNotNone(self.orchestrator.mitigation_agent)
        self.assertIsNotNone(self.orchestrator.report_agent)

    def test_orchestration_run(self):
        """
        Verify the orchestrator executes the pipeline workflow.
        """
        result = self.orchestrator.analyze({"prompt": "How do I calculate area of a circle?"})
        self.assertIn("formatted_report", result)
        self.assertIn("structured_report", result)
        
        structured = result["structured_report"]
        self.assertIn("prompt", structured)
        self.assertIn("classification", structured)
        self.assertIn("risk_assessment", structured)
        self.assertIn("mitigations", structured)

if __name__ == "__main__":
    unittest.main()
