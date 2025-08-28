# C4 Context Diagram - MCP Cursor Allowlist

This document shows the system context for the MCP Cursor Allowlist project using the C4 model.

## System Context

```mermaid
C4Context
    title System Context Diagram for MCP Cursor Allowlist

    Person(user, "Developer", "Uses Cursor IDE for development")
    System(cursor, "Cursor IDE", "AI-powered code editor with tool allowlist management")
    System(mcp_server, "MCP Cursor Allowlist", "Collects and reports current tool allowlist state")

    Rel(user, cursor, "Uses", "Development workflow")
    Rel(cursor, mcp_server, "Requests allowlist data", "MCP Protocol / stdio")
    Rel(mcp_server, cursor, "Returns allowlist info", "JSON response")
```

## Context Description

The MCP Cursor Allowlist system operates within the Cursor IDE ecosystem:

- **Developer**: Uses Cursor IDE for development work and manages tool approvals
- **Cursor IDE**: Maintains an internal allowlist of approved AI tools and communicates with MCP servers
- **MCP Cursor Allowlist**: Simple server that reads current allowlist state and returns it as structured data

The system is intentionally minimal - it only reads and reports the current state without modification or persistence.