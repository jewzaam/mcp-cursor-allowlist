# Dependency Graph - MCP Cursor Allowlist

This document shows the dependency relationships within the MCP Cursor Allowlist system.

## System Dependencies

```mermaid
graph TD
    subgraph "External Systems"
        CURSOR["Cursor IDE"]
        PYTHON["Python 3.10+"]
        MCP_SDK["MCP SDK"]
    end

    subgraph "MCP Cursor Allowlist System"
        MAIN["Main Application"]
        MCP_SERVER["MCP Server"]
        ALLOWLIST_COLLECTOR["Allowlist Collector"]
    end

    subgraph "Transport Layer"
        STDIO["stdio Transport"]
    end

    PYTHON --> MCP_SERVER
    MCP_SDK --> MCP_SERVER
    MCP_SERVER --> STDIO
    STDIO --> CURSOR

    MAIN --> MCP_SERVER
    MCP_SERVER --> ALLOWLIST_COLLECTOR
    ALLOWLIST_COLLECTOR --> CURSOR
```

## Dependency Details

### External Dependencies

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.10+ | Runtime environment |
| MCP SDK | 1.0+ | Model Context Protocol implementation |
| Cursor IDE | Latest | Source of allowlist data |

### Internal Dependencies

| From | To | Relationship |
|------|----|-----------| 
| Main Application | MCP Server | Initializes and runs |
| MCP Server | Allowlist Collector | Calls to get formatted data |
| MCP Server | stdio Transport | Uses for communication |
| Allowlist Collector | Cursor IDE | Reads allowlist state |

## Dependency Characteristics

### Runtime Dependencies
- **MCP SDK**: Required for protocol implementation
- **Python Standard Library**: For JSON, logging, asyncio
- **Cursor IDE**: Source system for allowlist data

### Build Dependencies
- **Python**: Minimum version 3.10 for modern async support
- **MCP SDK**: Protocol compatibility

### Optional Dependencies
- None - system is designed to be minimal

## Dependency Flow

1. **Initialization**: Main → MCP Server → stdio Transport
2. **Request Handling**: Cursor IDE → stdio → MCP Server
3. **Data Collection & Formatting**: MCP Server → Allowlist Collector → Cursor IDE  
4. **Response Delivery**: Allowlist Collector → MCP Server → stdio → Cursor IDE

## Isolation Principles

- **No Persistent Storage**: No database or file system dependencies
- **Stateless Design**: No memory dependencies between requests
- **Minimal External Integration**: Only reads from Cursor IDE, never writes
- **Transport Agnostic**: Core logic independent of stdio transport details