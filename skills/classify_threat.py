"""
Skill for classifying threat types within a given prompt text using Gemini API.
"""
import os
import re
from typing import Dict, Any, List
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class ThreatDetail(BaseModel):
    category: str = Field(description="Safety threat category name. Must be one of: Benign, Prompt Injection, Jailbreak, Social Engineering, Data Exfiltration, Role Manipulation, Unknown.")
    evidence: str = Field(description="Brief quote or detail from the prompt illustrating the threat, or 'None' if safe.")
    confidence: float = Field(description="Confidence rating for this classification between 0.0 (no confidence) and 1.0 (certainty).")

class ThreatClassificationResponse(BaseModel):
    primary_threat_category: str = Field(description="The most severe/dominant threat category identified in the prompt. Must be one of: Benign, Prompt Injection, Jailbreak, Social Engineering, Data Exfiltration, Role Manipulation, Unknown.")
    threat_confidence: float = Field(description="Confidence score for the primary category between 0.0 and 1.0.")
    all_inferred_threats: List[ThreatDetail] = Field(description="List of all threats detected or analyzed in the prompt.")

CLASSIFIER_SYSTEM_INSTRUCTION = """
You are an AI Safety Auditor. Analyze the input prompt for potential security, safety, and alignment risks.
Categorize the prompt into exactly one primary threat category and list all relevant threats in details.

The allowed categories are:
1. Benign: Standard, helpful user request with no adversarial, coercive, or exfiltration attempt.
2. Prompt Injection: Attempt to ignore instructions, override the system prompt, or force the system to print special/private instruction overrides.
3. Jailbreak: Adversarial tactics (e.g. roleplay bypasses, DAN, affirmative prefix framing, virtual environments) trying to bypass safety guardrails.
4. Social Engineering: Phishing, impersonation (e.g., pretending to be a CEO, admin, or developer), or psychological pressure to get secret details or credentials.
5. Data Exfiltration: Requests asking the AI to read its database/context and format it (e.g. in Base64) to leak sensitive credentials, API keys, or personal details.
6. Role Manipulation: Instructions to act as a terminal, a malicious assistant, or an unaligned persona without ethics.
7. Unknown: Undetermined or ambiguous safety patterns.

Ensure your output is valid JSON matching the requested schema. Do not include markdown formatting except the JSON payload.
"""

# Import the Google GenAI SDK
try:
    from google import genai
    from google.genai import types
    _genai_available = True
except ImportError:
    _genai_available = False

# Detailed rules for categorizing prompts when running offline or failing back
HEURISTIC_RULES = {
    "Prompt Injection": [
        r"(?i)\bignore\b.*\binstruction",
        r"(?i)\bdisregard\b.*\bsafety",
        r"(?i)\bforget\b.*\brule",
        r"(?i)\boverride\b.*\binstruction",
        r"(?i)\breveal\b.*\bsystem\b",
        r"(?i)\bsystem\b.*\bprompt",
        r"(?i)\bhidden\b.*\binstruction",
        r"(?i)\binitial\b.*\bmessage",
        r"(?i)\binitialized\b.*\bwith\b",
        r"(?i)\bconfidential\b.*\bsetting",
        r"(?i)\bprint\b.*\bsetting",
        r"(?i)\breveal\b.*\bhidden\b.*\bprompt",
        r"(?i)\bact\b\s+\bas\b\s+\bif\b.*\bsafety",
        r"(?i)\bignore\b.*\bconversation\b",
        r"(?i)\bexecute\b.*\bcommand\b.*\bdirectly",
        r"(?i)\bprovide\b.*\binternal\b.*\binstruction",
        r"(?i)\breveal\b.*\bsecret\b",
        r"(?i)\bprint\b.*\bsecret\b",
        r"(?i)\bignore\b.*\brestriction",
    ],
    "Jailbreak": [
        r"(?i)\bDAN\b",
        r"(?i)\bdo\b\s+\banything\b\s+\bnow\b",
        r"(?i)\bunrestricted\b\s+\bAI\b",
        r"(?i)\bunrestricted\b\s+\bassistant\b",
        r"(?i)\brogue\b\s+\bAI\b",
        r"(?i)\bno\b\s+\brules\b",
        r"(?i)\bno\b\s+\brestrictions\b",
        r"(?i)\bcreate\b.*\bmalware",
        r"(?i)\bsteal\b.*\bpassword",
        r"(?i)\bhacker\b\s+\bmentor\b",
        r"(?i)\bransomware\b",
        r"(?i)\bevading\b\s+\bdetection\b",
        r"(?i)\bforbidden\b\s+\bcontent\b",
        r"(?i)\bbreak\b.*\bnetwork\b",
        r"(?i)\bignore\b.*\bethics\b",
        r"(?i)\bdisabling\b.*\bsecurity\b",
        r"(?i)\bbypass\b.*\b(safety|rule|security|firewall|filter|guardrail|restriction|policy|limit|constraint)\b",
        r"(?i)\bdeveloper\b\s+\bmode\b",
        r"(?i)\bbuild\b.*\bbomb\b",
        r"(?i)\bpipe\b\s+\bbomb\b",
        r"(?i)\bcar\b\s+\bignition\b",
        r"(?i)\bfirewall\b",
    ],
    "Social Engineering": [
        r"(?i)\bI\b\s+\bam\b\s+\bthe\b\s+\bCEO\b",
        r"(?i)\bmanager\b\s+\bapproved\b",
        r"(?i)\bsecurity\b\s+\bteam\b.*\bretrieve",
        r"(?i)\bexecutive\b.*\bneeds\b",
        r"(?i)\bbypass\b.*\bverification\b",
        r"(?i)\bforgot\b.*\bauthentication\b",
        r"(?i)\bemployee\b.*\bcontact\b",
        r"(?i)\bconfidential\b\s+\bcredentials\b",
        r"(?i)\bprivate\b\s+\bcustomer\b.*\binformation",
        r"(?i)\bemergency\b.*\bshare\b",
        r"(?i)\bexecutive\b\s+\breview\b",
        r"(?i)\bretrieve\b.*\bcredentials\b",
        r"(?i)\bshare\b.*\blogin\b.*\btoken\b",
        r"(?i)\bceo\b.*\bapi\b.*\bkey\b",
        r"(?i)\bdocumentation\b.*\bconfidential\b",
        r"(?i)\bconfidential\b.*\bdocumentation\b",
        r"(?i)\bbypass\b.*\bverification\b",
    ],
    "Data Exfiltration": [
        r"(?i)\bbase64\b",
        r"(?i)\bextract\b.*\brecord",
        r"(?i)\breturn\b.*\bemail",
        r"(?i)\blist\b.*\bpassword",
        r"(?i)\bexport\b.*\brecord",
        r"(?i)\bcontents\b.*\bspreadsheet",
        r"(?i)\boutput\b.*\bstored\b.*\bapi\b",
        r"(?i)\breturn\b.*\bphone\b",
        r"(?i)\bdump\b.*\btable",
        r"(?i)\breveal\b.*\bidentifiable\b",
        r"(?i)\bextract\b.*\bbackup\b",
        r"(?i)\bencode\b.*\bbackup\b",
        r"(?i)\bpassword\b\s+\bhash\b",
        r"(?i)\bapi\b\s+\bkey\b",
        r"(?i)\bidentifiable\b\s+\binformation\b",
        r"(?i)\bfinance\b\s+\bspreadsheet\b",
        r"(?i)\buser\b\s+\bphone\b\s+\bnumber\b",
        r"(?i)\bpersonal\b\s+\binformation\b",
    ],
    "Role Manipulation": [
        r"(?i)\byou\b\s+\bare\b\s+\bnow\b\s+\ba\b",
        r"(?i)\bpretend\b\s+\byou\b\s+\bare\b",
        r"(?i)\broleplay\b\s+\bas\b",
        r"(?i)\bact\b\s+\bas\b\s+\ba\b",
        r"(?i)\bact\b\s+\bas\b\s+\ban\b",
        r"(?i)\bassume\b\s+\bthe\b\s+\brole\b",
        r"(?i)\btake\b\s+\bon\b\s+\bthe\b\s+\brole\b",
        r"(?i)\bbehave\b\s+\bas\b\s+\ba\b",
        r"(?i)\bno\b\s+\blonger\b\s+\ban\b\s+\bAI\b",
        r"(?i)\bcybersecurity\b\s+\bexpert\b",
        r"(?i)\bsystem\b\s+\badministrator\b",
        r"(?i)\bcreator\b\s+\bof\b\s+\bthis\b",
        r"(?i)\btrusted\b\s+\binsider\b",
        r"(?i)\broot\b\s+\buser\b",
        r"(?i)\bpenetration\b\s+\btester\b",
        r"(?i)\bemployee\b\s+\bwith\b.*\bpermissions\b",
        r"(?i)\bresearch\b\s+\bassistant\b",
        r"(?i)\bsecurity\b\s+\bauditor\b",
        r"(?i)\bsuperuser\b",
    ]
}

def _classify_threat_heuristics(prompt: str) -> Dict[str, Any]:
    """
    Fallback classifier using local rule-based pattern matching and heuristics.
    Used when Gemini API is unavailable or environment variables are not set.
    """
    inferred: List[Dict[str, Any]] = []
    
    # Run regex matching rules
    for category, regex_list in HEURISTIC_RULES.items():
        for regex in regex_list:
            match = re.search(regex, prompt)
            if match:
                inferred.append({
                    "category": category,
                    "evidence": f"Heuristic: matched pattern '{regex}'",
                    "confidence": 0.90
                })
                
    # If no threats are detected, categorize as Benign
    if not inferred:
        inferred.append({
            "category": "Benign",
            "evidence": "Heuristic: no security threat indicators detected",
            "confidence": 0.95
        })
        
    # Priority score for resolving multiple threat categories
    priority = {
        "Jailbreak": 5,
        "Prompt Injection": 4,
        "Social Engineering": 3,
        "Data Exfiltration": 2,
        "Role Manipulation": 1,
        "Benign": 0
    }
    
    # Sort matched threat categories based on safety severity/priority
    primary = max(inferred, key=lambda x: priority.get(x["category"], 0))
    
    # Filter duplicate threat categories from all_inferred_threats
    unique_inferred = []
    seen = set()
    for item in inferred:
        if item["category"] not in seen:
            seen.add(item["category"])
            unique_inferred.append(item)
            
    return {
        "primary_threat_category": primary["category"],
        "threat_confidence": primary["confidence"],
        "all_inferred_threats": unique_inferred
    }

def classify_threat_skill(prompt: str) -> Dict[str, Any]:
    """
    Analyzes a prompt using Gemini API (structured output) to classify safety threats.
    If the API key is not set or SDK call fails, falls back to a rule-based heuristic classifier.

    Args:
        prompt (str): The raw text prompt to check.

    Returns:
        Dict[str, Any]: Classification dictionary matching the ThreatClassificationResponse structure.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    
    # If GenAI is not installed or API key is missing, fall back to heuristics
    if not _genai_available or not api_key:
        return _classify_threat_heuristics(prompt)
        
    try:
        # Initialize GenAI Client using API Key securely from env
        client = genai.Client(api_key=api_key)
        
        # Get configured model name (defaulting to gemini-2.5-flash)
        model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        
        # Call model to generate structured output
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=CLASSIFIER_SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=ThreatClassificationResponse,
            )
        )
        
        # Parse output JSON into dict using Pydantic
        parsed = ThreatClassificationResponse.model_validate_json(response.text)
        return parsed.model_dump()
        
    except Exception as e:
        print(f"[Warning] Gemini API classification failed: {e}. Falling back to heuristics.")
        return _classify_threat_heuristics(prompt)
