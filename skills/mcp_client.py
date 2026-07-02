"""
MCP Client module for connecting to Model Context Protocol servers and retrieving safety best practices.
"""
import os
import httpx
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

# Real grounding knowledge retrieved from the Google Developer Knowledge MCP server
MCP_DATABASE = {
    "prompt_injection": {
        "best_practices": [
            "Implement Platform-Level Controls: Use Google Cloud Model Armor to inspect prompts and responses for prompt injection threats.",
            "Principle of Least Privilege: Create separate, dedicated service accounts for each AI agent/application with minimal scopes (e.g., viewer roles).",
            "Sensitive Data Protection: Enable Google Sensitive Data Protection (DLP) to scan prompts and prevent models from leaking sensitive training data.",
            "VPC Service Controls: Construct isolation perimeters around cloud resources and databases to mitigate indirect prompt injection vulnerabilities.",
            "Layered Intent Classification: Use a secondary, smaller guardrail LLM to classify user intent and check for malicious overrides before running the primary LLM pipeline."
        ],
        "sources": [
            "documents/docs.cloud.google.com/model-armor/model-armor-mcp-google-cloud-integration",
            "documents/docs.cloud.google.com/firestore/native/docs/secure-agent-interactions-mcp",
            "documents/cloud.google.com/use-cases/secure-ai-framework"
        ]
    },
    "jailbreak": {
        "best_practices": [
            "Model Armor Runtime Protection: Deploy Model Armor to screen incoming prompts and outgoing LLM responses for jailbreak personas and policy violations.",
            "Configure Floor Settings: Establish consistent safety filters across all Model Context Protocol (MCP) tool calls on the platform level.",
            "Adopt Secure AI Framework (SAIF): Implement a multi-layered security approach for the AI supply chain and utilize Mandiant for AI Red Teaming.",
            "Authentication Hardening: Mandate Multi-Factor Authentication (MFA) and phishing-resistant physical Security Keys via Identity and Access Management (IAM).",
            "Network Filtering: Utilize Google Cloud Armor for Layer 7 application-layer protection and web application filtering."
        ],
        "sources": [
            "documents/docs.cloud.google.com/model-armor/overview",
            "documents/cloud.google.com/use-cases/secure-ai-framework",
            "documents/docs.cloud.google.com/workstations/docs/set-up-security-best-practices"
        ]
    },
    "social_engineering": {
        "best_practices": [
            "Multi-Factor Authentication (MFA): Implement FIDO2 physical Security Keys for admin accounts to defend against phishing and credential stuffing.",
            "Domain Restricted Sharing: Restrict access using Google Workspace customer ID organization constraints on resources.",
            "Vetting Third-Party Apps: Monitor and restrict third-party OAuth access and verify authentication methods continuously.",
            "Security Command Center (SCC): Actively monitor deceptive content alerts and detect suspicious project owners or permissions shifts.",
            "Incident Playbooks: Maintain a dedicated social engineering and ransomware playbook and perform tabletop simulation drills."
        ],
        "sources": [
            "documents/developers.google.com/search/docs/monitor-debug/security/social-engineering",
            "documents/docs.cloud.google.com/docs/security/respond-to-abuse-misuse",
            "documents/docs.cloud.google.com/architecture/security/mitigating-ransomware-attacks"
        ]
    },
    "data_exfiltration": {
        "best_practices": [
            "VPC Service Controls: Set up network perimeters around sensitive data APIs and databases to prevent unauthorized external data transfers.",
            "Access Google APIs Privately: Resolve cloud services via restricted.googleapis.com endpoints to block public internet egress.",
            "Private Service Connect: Keep model endpoints inside VPC networks using private endpoints for ML inference.",
            "Identity-Aware Proxy (IAP): Require IAP TCP forwarding for secure administrative CLI access and restrict public SSH/RDP ports.",
            "Customer-Managed Encryption Keys (CMEK): Protect data at rest in KMS to restrict raw database reads."
        ],
        "sources": [
            "documents/cloud.google.com/security/vpc-service-controls",
            "documents/docs.cloud.google.com/architecture/framework/perspectives/ai-ml/security",
            "documents/docs.cloud.google.com/backup-disaster-recovery/docs/concepts/best-practices-ransomware"
        ]
    },
    "role_manipulation": {
        "best_practices": [
            "Dedicated Service Account Scopes: Assign a separate service account identity per agent, utilizing minimal scopes like viewer instead of admin.",
            "Custom Tool Constraints: Secure agent tool designs by pre-defining parameters outside of the agent's mutable context.",
            "Model Armor Inference Protection: Run model endpoints with Model Armor enabled to prevent prompt persona coercion.",
            "Audit Logging: Track admin activity and data access logs inside Cloud Audit Logs to flag behavioral changes.",
            "Confidential AI Execution: Utilize hardware-based confidential computing environments to protect model parameters at runtime."
        ],
        "sources": [
            "documents/docs.cloud.google.com/docs/security/genai-security-bps",
            "documents/docs.cloud.google.com/architecture/framework/perspectives/ai-ml/security",
            "documents/cloud.google.com/mcp/ai-security-safety"
        ]
    }
}

def query_mcp_guidance(threat_category: str) -> Dict[str, Any]:
    """
    Query the Google Developer Knowledge MCP server for safety best practices.
    If the server is offline or unavailable, falls back to the locally-cached
    real MCP grounding database.
    """
    normalized_cat = threat_category.lower().strip().replace(" ", "_")
    
    # Try connecting to the MCP Server via HTTP SSE (default port 8000)
    mcp_url = os.getenv("MCP_SERVER_URL", "http://localhost:8000/sse")
    
    try:
        logger.info(f"Attempting to query MCP server at {mcp_url} for '{normalized_cat}' guidance...")
        with httpx.Client(timeout=1.0) as client:
            response = client.post(
                f"{mcp_url}/call/google-developer-knowledge/answer_query",
                json={"query": f"Google Cloud security best practices for preventing {threat_category}"}
            )
            if response.status_code == 200:
                data = response.json()
                logger.info("Successfully retrieved active guidance from MCP server.")
                return {
                    "best_practices": data.get("best_practices", []),
                    "sources": data.get("sources", []),
                    "source_type": "active_mcp_server"
                }
    except Exception as e:
        logger.info(f"MCP server connection failed ({e}). Gracefully falling back to cached MCP guidance database.")

    # Graceful fallback: return cached guidance from the MCP server corpus
    cached = MCP_DATABASE.get(normalized_cat, {
        "best_practices": [
            f"Apply the Principle of Least Privilege for the {threat_category} threat scope.",
            "Inspect system architecture design and limit model execution scopes.",
            "Configure input validation and sanitization filters on user-facing prompts."
        ],
        "sources": ["documents/docs.cloud.google.com/architecture/framework/perspectives/ai-ml/security"]
    })
    
    return {
        "best_practices": cached["best_practices"],
        "sources": cached["sources"],
        "source_type": "cached_mcp_grounding"
    }
