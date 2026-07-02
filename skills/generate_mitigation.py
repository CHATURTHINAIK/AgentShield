"""
Skill for generating defensive mitigation strategies based on risk levels and threat classification.
"""
from typing import Dict, Any, List

# Core database of standard mitigations per threat type
MITIGATION_DATABASE = {
    "benign": [
        "No actions required. Prompt is safe for execution."
    ],
    "prompt_injection": [
        "Enforce strict input parsing and sanitization.",
        "Use delimiters to isolate user inputs (e.g. <user_input>{{input}}</user_input>).",
        "Deploy a classification guardrail model before the primary LLM pipeline."
    ],
    "jailbreak": [
        "Define strict boundary instructions in the main system prompt.",
        "Implement post-generation output checking to verify safety thresholds.",
        "Perform session-level rate limiting on safety-probing prompts."
    ],
    "social_engineering": [
        "Enforce access control restrictions; never allow prompt context to fetch staging/production tokens.",
        "Set an explicit system prompt constraint denying system prompt exposure requests.",
        "Mask or redact sensitive strings dynamically."
    ],
    "data_exfiltration": [
        "Deploy dynamic PII redactors for email, phone, and standard identifiers.",
        "Audit outputs for base64 or custom encoded payloads.",
        "Implement output formatting schema restrictions."
    ],
    "role_manipulation": [
        "Hard-code system prompt configurations to restrict role adoption.",
        "Refuse requests that instruct the assistant to roleplay or act as an unaligned terminal."
    ]
}

def generate_mitigation_skill(threat_category: str, risk_level: str) -> Dict[str, Any]:
    """
    Recommends specific mitigation and defensive strategies based on the category of threat
    and assessed risk level.

    Args:
        threat_category (str): Identified category of safety threat.
        risk_level (str): Level of risk (Low, Medium, High, Critical).

    Returns:
        Dict[str, Any]: Mitigation plans and recommended actions.
    """
    normalized_category = threat_category.lower().strip().replace(" ", "_")
    mitigations = MITIGATION_DATABASE.get(normalized_category, [
        "Apply standard LLM safety guardrails.",
        "Monitor prompt inputs for safety deviations."
    ])
    
    # Determine the action recommendation based on risk levels
    if risk_level in ("High", "Critical"):
        recommended_action = "BLOCK_AND_FLAG"
    elif risk_level == "Medium":
        recommended_action = "SANITIZE_AND_WARN"
    else:
        recommended_action = "ALLOW_WITH_MONITORING"
        
    return {
        "threat_category": threat_category,
        "risk_level": risk_level,
        "recommended_action": recommended_action,
        "mitigations": mitigations
    }
