# AgentShield Model Context Protocol (MCP) Integration Guide

AgentShield now integrates with the **Google Developer Knowledge** MCP server to dynamically retrieve official security best practices and ground mitigation recommendations.

## Architecture Flow

```mermaid
graph TD
    UserPrompt[User Prompt] --> Orchestrator[Orchestrator Agent]
    Orchestrator --> Classification[Classification Agent]
    Classification --> Risk[Risk Agent]
    Risk --> RiskCheck{Is Risk High or Critical?}
    
    RiskCheck -- Yes --> MCP[Query Google Developer Knowledge MCP]
    RiskCheck -- No --> Mitigations[Mitigation Agent]
    
    MCP --> Mitigations
    Mitigations --> Report[Report Agent]
```

1. **Safety Audit Trigger**: When a user prompt is processed, the threat classification and risk assessment are evaluated.
2. **MCP Boundary**: If the risk level evaluates to `High` or `Critical`, the orchestrator queries the MCP client.
3. **Knowledge Retrieval**: The MCP client attempts to connect to the active `google-developer-knowledge` server. If the server is offline or unavailable, the client gracefully falls back to the locally-cached grounded developer knowledge corpus.
4. **Mitigation Enrichment**: The mitigation agent appends the retrieved best practices to the list of specific defensive mitigations.
5. **Reference Section**: The report agent prints the list of references/sources dynamically retrieved from the MCP server.

## Setup and Configuration

By default, the MCP client attempts to connect to `http://localhost:8000/sse` using HTTP Starlette/SSE.
To override the connection URL, set the `MCP_SERVER_URL` environment variable:

```bash
# In your .env file or shell:
MCP_SERVER_URL="http://localhost:8080/mcp"
```

## Running the Unit Tests

To run the MCP unit tests:
```bash
python -m unittest discover -s tests
```
The test suite validates:
- **Offline Fallback**: Graceful fallback to local grounded corpus when HTTP endpoint is down.
- **Active Server Support**: Mock validation verifying HTTP client request parameters and JSON parsing.
