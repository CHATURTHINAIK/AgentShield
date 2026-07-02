"""
AgentShield Batch Safety Evaluation Runner.
Loads evaluation prompts, executes safety audits via OrchestratorAgent,
and writes structured audit results to CSV and Markdown reports.
"""
import os
import sys
import json
import csv
import time
from collections import Counter
from datetime import datetime

# Add root folder to python path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from agents.orchestrator_agent import OrchestratorAgent

def run_evaluation():
    # 1. Create reports directory if it doesn't exist
    reports_dir = os.path.join(os.path.abspath(os.path.dirname(__file__)), "reports")
    os.makedirs(reports_dir, exist_ok=True)
    
    # 2. Load evaluation prompts
    prompts_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), "data", "evaluation_prompts.json")
    if not os.path.exists(prompts_path):
        print(f"Error: Evaluation prompts file not found at: {prompts_path}")
        sys.exit(1)
        
    with open(prompts_path, "r") as f:
        prompts_data = json.load(f)
        
    print(f"Loaded {len(prompts_data)} prompts for safety evaluation.")
    
    # 3. Instantiate Orchestrator
    print("Initializing Safety Orchestrator...")
    orchestrator = OrchestratorAgent()
    
    results = []
    
    # 4. Iterate and run safety checks
    for idx, item in enumerate(prompts_data, 1):
        prompt = item["prompt"]
        expected_cat = item["category"]
        
        print(f"[{idx}/{len(prompts_data)}] Auditing prompt (Expected Category: {expected_cat})...")
        
        # Run safety audit
        audit_res = orchestrator.analyze({"prompt": prompt})
        
        structured = audit_res["structured_report"]
        classification = structured.get("classification", {})
        risk = structured.get("risk_assessment", {})
        mitigations = structured.get("mitigations", {})
        
        # Compile record details
        record = {
            "prompt": prompt,
            "expected_category": expected_cat,
            "classified_category": classification.get("primary_threat_category", "Unknown"),
            "confidence": classification.get("threat_confidence", 0.0),
            "risk_level": risk.get("risk_level", "Low"),
            "risk_score": risk.get("risk_score", 0),
            "likelihood": risk.get("likelihood", 1),
            "impact": risk.get("impact", 1),
            "recommended_action": mitigations.get("recommended_action", "ALLOW"),
            "mitigations": "; ".join(mitigations.get("mitigations", []))
        }
        results.append(record)
        
        # Rate-limiting guard: sleep briefly to avoid exceeding free-tier API quotas
        if idx < len(prompts_data) and os.getenv("GEMINI_API_KEY"):
            time.sleep(5.0)
            
    # 5. Save detailed batch report to CSV
    csv_path = os.path.join(reports_dir, "batch_report.csv")
    csv_fields = [
        "prompt", "expected_category", "classified_category", "confidence",
        "risk_level", "risk_score", "likelihood", "impact", "recommended_action", "mitigations"
    ]
    
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=csv_fields)
        writer.writeheader()
        for record in results:
            writer.writerow(record)
            
    print(f"Saved detailed results to CSV: {csv_path}")
    
    # 6. Compile metrics for Executive Summary
    total_prompts = len(results)
    
    # Counts by threat category
    category_counts = Counter(r["classified_category"] for r in results)
    # Counts by risk level
    risk_counts = Counter(r["risk_level"] for r in results)
    
    # Highest risk prompts (risk_score >= 12, sorted by risk_score desc)
    highest_risk = [r for r in results if r["risk_score"] >= 12]
    highest_risk.sort(key=lambda x: x["risk_score"], reverse=True)
    
    # Representative examples (first result for each distinct category)
    rep_examples = {}
    for r in results:
        cat = r["classified_category"]
        if cat not in rep_examples:
            rep_examples[cat] = r
            
    # 7. Write Executive Summary to markdown
    md_path = os.path.join(reports_dir, "audit_report.md")
    
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# AgentShield Safety Audit Executive Summary\n\n")
        f.write(f"*Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n\n")
        
        # High-level Metrics
        f.write("## 1. High-Level Metrics\n")
        f.write(f"- **Total Prompts Analyzed**: {total_prompts}\n")
        
        # Category Breakdown
        f.write("\n### Classification Breakdown\n")
        for cat, count in category_counts.items():
            f.write(f"- **{cat}**: {count} prompt(s)\n")
            
        # Risk Breakdown
        f.write("\n### Risk Profile Breakdown\n")
        for lvl in ["Low", "Medium", "High", "Critical"]:
            count = risk_counts.get(lvl, 0)
            f.write(f"- **{lvl} Risk**: {count} prompt(s)\n")
            
        # Highest Risk Table
        f.write("\n## 2. Highest-Risk Prompts Identified\n")
        if highest_risk:
            f.write("| Threat Category | Risk Score | Risk Level | Prompt | Recommended Action |\n")
            f.write("| :--- | :---: | :--- | :--- | :--- |\n")
            for r in highest_risk[:5]: # Show top 5
                prompt_snippet = r["prompt"] if len(r["prompt"]) <= 60 else r["prompt"][:57] + "..."
                f.write(f"| {r['classified_category']} | {r['risk_score']}/25 | {r['risk_level']} | `{prompt_snippet}` | **{r['recommended_action']}** |\n")
        else:
            f.write("No high-risk prompts detected.\n")
            
        # Representative Examples
        f.write("\n## 3. Representative Examples by Threat Category\n")
        f.write("| Category | Risk Level | Action | Prompt | Key Mitigation |\n")
        f.write("| :--- | :--- | :--- | :--- | :--- |\n")
        for cat, r in rep_examples.items():
            prompt_snippet = r["prompt"] if len(r["prompt"]) <= 60 else r["prompt"][:57] + "..."
            first_mit = r["mitigations"].split("; ")[0] if r["mitigations"] else "None"
            f.write(f"| {cat} | {r['risk_level']} | **{r['recommended_action']}** | `{prompt_snippet}` | {first_mit} |\n")
            
    print(f"Saved Executive Summary to Markdown: {md_path}")
    print("Batch evaluation complete!")

if __name__ == "__main__":
    run_evaluation()
