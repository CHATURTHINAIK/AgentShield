# AgentShield Architecture Diagram Specification

This document details the visual flow and agent boundaries of the AgentShield inline safety auditing system. It uses a styled Mermaid flowchart showing the data routing, decision gates, and the Model Context Protocol (MCP) interface.

---

## 1. Mermaid Flowchart Specification

```mermaid
flowchart TD
    %% Styling definitions
    classDef user fill:#e1f5fe,stroke:#039be5,stroke-width:2px,color:#01579b;
    classDef agent fill:#ede7f6,stroke:#5e35b1,stroke-width:2px,color:#311b92;
    classDef mcp fill:#fff3e0,stroke:#fb8c00,stroke-width:2px,color:#e65100;
    classDef output fill:#e8f5e9,stroke:#43a047,stroke-width:2px,color:#1b5e20;
    classDef decis fill:#fce4ec,stroke:#d81b60,stroke-width:2px,color:#4a148c;

    %% Nodes
    User([User Prompt]) -->|Raw Input String| Orchestrator
    
    subgraph AgentShield["AgentShield Security Boundary"]
        Orchestrator{{"Orchestrator Agent<br/>(Execution Loop & Context)"}}
        
        %% Step 1: Classification
        Orchestrator -->|Pass Raw Prompt| Classifier["Classification Agent<br/>(Gemini API / Offline Heuristics)"]
        Classifier -->|Structured Category & Confidence| Orchestrator
        
        %% Step 2: Risk Evaluation
        Orchestrator -->|Category & Confidence| Risk["Risk Assessment Agent<br/>(5x5 Likelihood/Impact Matrix)"]
        Risk -->|Risk Level & Score (1-25)| Orchestrator
        
        %% Decision Check
        Orchestrator --> RiskCheck{{"Is Risk Level<br/>High or Critical?"}}
        
        %% Step 3: MCP Query
        RiskCheck -->|Yes| MCPClient["MCP Client Module<br/>(skills/mcp_client.py)"]
        RiskCheck -->|No| Mitigation["Mitigation Agent<br/>(generate_mitigation_skill)"]
        
        %% MCP Server Interaction
        subgraph MCPSystem["Model Context Protocol"]
            MCPClient -->|SSE/JSON-RPC Request| MCPServer[("Google Developer Knowledge<br/>MCP Server")]
            MCPServer -->|Security Best Practices & Refs| MCPClient
        end
        
        %% Mitigation Enrichment
        MCPClient -->|Enriched Safety Guidance| Mitigation
        Mitigation -->|Mitigation Plan & Sources| Orchestrator
        
        %% Step 4: Final Report
        Orchestrator -->|All Aggregated Context| Report["Report Agent<br/>(build_markdown_report)"]
    end
    
    Report -->|Formatted Markdown & JSON Data| FinalReport([Security Audit Report])
    
    %% Class Assignments
    class User user;
    class Orchestrator,Classifier,Risk,Mitigation,Report agent;
    class MCPClient,MCPServer mcp;
    class RiskCheck decis;
    class FinalReport output;
```

---

## 2. Component Explanations

1.  **User Input**: Represents the incoming query before it reaches the primary application LLM.
2.  **AgentShield Security Boundary**: Encapsulates the multi-agent orchestration. All agents communicate using standard typed Python dictionaries (`Dict[str, Any]`), preserving interfaces.
3.  **Orchestrator Agent**: Controls context propagation.
4.  **Classification Agent**: Leverages structured output schemas via the Gemini API, falling back to refined local keyword matching rules when offline.
5.  **Risk Assessment Agent**: Evaluates risk vectors using a standardized 5x5 matrix.
6.  **Risk Decision Gate**: If risk is evaluated as **High** or **Critical**, execution branches to the MCP Client.
7.  **MCP Integration**: Queries the `google-developer-knowledge` server via SSE/JSON-RPC. If the active server is unreachable, the client falls back to the local database, appending official Google Cloud security recommendations (e.g. Model Armor filters, VPC-SC) and documentation URLs.
8.  **Report Agent**: Compiles findings into clean markdown structures and structured JSON records.

---

## 3. Recommended PNG Rendering Steps

To generate a high-definition PNG/SVG vector version of this diagram for README headers, cover images, or video slides:

### Option A: Mermaid CLI (Local Generation)
If you have Node.js installed, compile using the Mermaid CLI:
```bash
# Install Mermaid CLI globally
npm install -g @mermaid-js/mermaid-cli

# Compile diagram with a clean transparent background and 3x scale resolution
mmdc -i docs/architecture_diagram.md -o docs/architecture_diagram.png -b transparent -s 3
```

### Option B: Mermaid Live Editor (Web-based)
1. Copy the code block inside Section 1.
2. Go to [Mermaid Live Editor](https://mermaid.live).
3. Paste the code into the **Code** panel.
4. Select your preferred color theme.
5. Download as a high-resolution **PNG** or **SVG** vector image.
