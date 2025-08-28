# C4 Container Diagram - MCP Cursor Allowlist

This document shows the container-level architecture for the MCP Cursor Allowlist system using the C4 model.

## Container Diagram

```mermaid
C4Container
    title Container Diagram for MCP Cursor Allowlist

    Person(user, "Developer", "Uses Cursor IDE")
    System_Ext(cursor, "Cursor IDE", "AI-powered code editor")

    System_Boundary(mcp_system, "MCP Cursor Allowlist") {
        Container(mcp_server, "MCP Server", "Python", "Implements MCP protocol and handles tool requests")
        Container(allowlist_collector, "Allowlist Collector", "Python", "Collects allowlist data from Cursor IDE and formats JSON response")
    }

    Rel(user, cursor, "Uses")
    Rel(cursor, mcp_server, "Tool requests", "MCP Protocol / stdio")
    Rel(mcp_server, allowlist_collector, "Get formatted allowlist", "Function call")
    Rel(allowlist_collector, cursor, "Read allowlist state", "System integration")
    Rel(mcp_server, cursor, "JSON response", "stdio")
```

## Container Descriptions

### MCP Server
- **Technology**: Python with MCP SDK
- **Responsibilities**: 
  - Implements MCP protocol
  - Handles stdio transport
  - Exposes collect_allowlist_info tool
  - Orchestrates data collection requests

### Allowlist Collector  
- **Technology**: Python
- **Responsibilities**:
  - Interfaces with Cursor IDE allowlist system
  - Retrieves current allowlist state
  - Formats allowlist data into structured JSON
  - Adds timestamp and source metadata
  - Handles cases where allowlist data is unavailable

## Data Flow

1. Developer uses Cursor IDE which requests allowlist data via MCP protocol
2. MCP Server receives request and calls Allowlist Collector
3. Allowlist Collector reads current state from Cursor IDE and formats JSON response
4. Formatted JSON response is returned to Cursor IDE via stdio