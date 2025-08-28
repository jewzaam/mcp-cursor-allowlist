# Function Integrations - MCP Cursor Allowlist

This document shows how functions integrate with each other, including call patterns, data flow, and interface contracts.

## Function Call Graph

```mermaid
graph TB
    subgraph "Entry Points"
        ENTRY[Application Entry]
    end
    
    subgraph "MCP Server Layer"
        SYNC[main_sync]
        ASYNC[main]
        SERVER[MCP Server Loop]
        LIST_HANDLER[handle_list_tools]
        CALL_HANDLER[handle_call_tool]
    end
    
    subgraph "Business Logic Layer"
        COLLECTOR[get_current_allowlist]
    end
    
    subgraph "External Interface"
        CURSOR_API[Cursor IDE Allowlist API]
    end
    
    ENTRY --> SYNC
    SYNC --> ASYNC
    ASYNC --> SERVER
    SERVER --> LIST_HANDLER
    SERVER --> CALL_HANDLER
    CALL_HANDLER --> COLLECTOR
    COLLECTOR --> CURSOR_API
    
    style ENTRY fill:#e1f5fe
    style CURSOR_API fill:#ffecb3
    style COLLECTOR fill:#f3e5f5
```

## Interface Contracts

### MCP Protocol Interface

**Input Contract**: Cursor IDE → MCP Server
```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "collect_allowlist_info",
    "arguments": {}
  },
  "id": "request-id"
}
```

**Output Contract**: MCP Server → Cursor IDE
```json
{
  "jsonrpc": "2.0",
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"timestamp\": \"...\", \"allowlist\": [...], ...}"
      }
    ]
  },
  "id": "request-id"
}
```

### Internal Function Interfaces

**handle_call_tool → get_current_allowlist**
```python
# Call Pattern
result = get_current_allowlist()
response = [TextContent(type="text", text=json.dumps(result, indent=2))]
```

**get_current_allowlist → Cursor IDE**
```python
# Integration Point (Implementation Specific)
# This would be the actual interface to Cursor's allowlist system
allowlist_data = cursor_allowlist_api.get_current_state()
```

## Function Interaction Sequence

```mermaid
sequenceDiagram
    participant App as Application
    participant Sync as main_sync
    participant Async as main
    participant Server as MCP Server
    participant ListHandler as handle_list_tools
    participant CallHandler as handle_call_tool
    participant Collector as get_current_allowlist
    participant Cursor as Cursor IDE

    App->>Sync: Start application
    Sync->>Async: asyncio.run(main())
    Async->>Server: Initialize with stdio
    
    loop Server Event Loop
        Server->>Server: Wait for requests
        
        alt Tool List Request
            Server->>ListHandler: List available tools
            ListHandler-->>Server: [collect_allowlist_info]
        
        else Tool Call Request
            Server->>CallHandler: Call tool
            CallHandler->>Collector: get_current_allowlist()
            Collector->>Cursor: Read allowlist state
            Cursor-->>Collector: Allowlist data
            Collector->>Collector: Add metadata & format
            Collector-->>CallHandler: Formatted JSON dict
            CallHandler->>CallHandler: Wrap in TextContent
            CallHandler-->>Server: Response list
        end
        
        Server-->>Cursor: JSON-RPC response
    end
```

## Error Handling Integration

```mermaid
graph TD
    subgraph "Error Sources"
        ERR1[Cursor IDE Unavailable]
        ERR2[Allowlist Read Failure]
        ERR3[Unknown Tool Request]
        ERR4[MCP Protocol Error]
    end
    
    subgraph "Error Handlers"
        COLLECTOR_ERR[get_current_allowlist error handling]
        CALL_ERR[handle_call_tool error handling]
        SERVER_ERR[MCP Server error handling]
    end
    
    subgraph "Error Responses"
        STRUCTURED[Structured Error Response]
        EXCEPTION[ValueError Exception]
        PROTOCOL[MCP Error Response]
    end
    
    ERR1 --> COLLECTOR_ERR
    ERR2 --> COLLECTOR_ERR
    COLLECTOR_ERR --> STRUCTURED
    
    ERR3 --> CALL_ERR
    CALL_ERR --> EXCEPTION
    
    ERR4 --> SERVER_ERR
    SERVER_ERR --> PROTOCOL
```

## Data Transformation Pipeline

```mermaid
graph LR
    subgraph "Input"
        CURSOR_DATA[Cursor Allowlist State]
    end
    
    subgraph "Processing Steps"
        READ[Read Data]
        TIMESTAMP[Add Timestamp]
        SOURCE[Add Source ID]
        COUNT[Calculate Count]
        FORMAT[Format as Dict]
        JSON[Serialize to JSON]
        WRAP[Wrap in TextContent]
    end
    
    subgraph "Output"
        MCP_RESPONSE[MCP Response]
    end
    
    CURSOR_DATA --> READ
    READ --> TIMESTAMP
    TIMESTAMP --> SOURCE
    SOURCE --> COUNT
    COUNT --> FORMAT
    FORMAT --> JSON
    JSON --> WRAP
    WRAP --> MCP_RESPONSE
```

## Function Dependencies

### Runtime Dependencies
- **handle_call_tool** depends on **get_current_allowlist**
- **get_current_allowlist** depends on **Cursor IDE API**
- **main** depends on **MCP SDK server instance**

### Import Dependencies
```python
# MCP Server Module
from mcp.server import Server
from mcp.types import Tool, TextContent
from allowlist_collector import get_current_allowlist

# Allowlist Collector Module  
import json
from datetime import datetime
# Cursor IDE integration (implementation specific)
```

### No Circular Dependencies
- Clean dependency hierarchy
- Single direction data flow
- No shared mutable state between functions

## Integration Testing Points

1. **MCP Protocol Compliance**: handle_list_tools / handle_call_tool
2. **Data Collection**: get_current_allowlist → Cursor IDE
3. **Response Formatting**: get_current_allowlist output format
4. **Error Propagation**: Error handling through call chain
5. **Async/Sync Boundary**: main_sync ↔ main integration