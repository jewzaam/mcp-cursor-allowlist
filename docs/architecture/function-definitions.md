# Function Level Definitions - MCP Cursor Allowlist

This document defines the specific functions, their interfaces, parameters, and responsibilities within the MCP Cursor Allowlist system.

## MCP Server Functions

### handle_list_tools()
```python
async def handle_list_tools() -> list[Tool]
```

**Purpose**: Returns list of available MCP tools

**Parameters**: None

**Returns**: 
- `list[Tool]`: List containing the collect_allowlist_info tool definition

**Responsibilities**:
- Define tool schema for collect_allowlist_info
- Specify input parameters (empty schema)
- Provide tool description

**Error Handling**: No expected errors (static definition)

---

### handle_call_tool()
```python
async def handle_call_tool(name: str, arguments: dict[str, Any] | None) -> list[TextContent]
```

**Purpose**: Handles MCP tool invocation requests

**Parameters**:
- `name: str` - Tool name to invoke
- `arguments: dict[str, Any] | None` - Tool arguments (unused for collect_allowlist_info)

**Returns**:
- `list[TextContent]`: JSON response wrapped in TextContent object

**Responsibilities**:
- Validate tool name
- Call appropriate handler function
- Return formatted response

**Error Handling**: 
- Raises `ValueError` for unknown tool names

---

### main()
```python
async def main() -> None
```

**Purpose**: Main async entry point for MCP server

**Parameters**: None

**Returns**: None

**Responsibilities**:
- Initialize MCP server with stdio transport
- Configure server capabilities
- Start server event loop

**Error Handling**: Propagates server initialization errors

---

### main_sync()
```python
def main_sync() -> None
```

**Purpose**: Synchronous wrapper for main async function

**Parameters**: None

**Returns**: None

**Responsibilities**:
- Bridge sync/async boundary
- Execute main() via asyncio.run()

**Error Handling**: Propagates all errors from main()

## Allowlist Collector Functions

### get_current_allowlist()
```python
def get_current_allowlist() -> dict[str, Any]
```

**Purpose**: Collect allowlist data from Cursor IDE and format as JSON

**Parameters**: None

**Returns**:
- `dict[str, Any]`: Structured allowlist data with metadata

**Response Schema**:
```json
{
  "timestamp": "ISO-8601 datetime string",
  "source": "cursor_ide", 
  "allowlist": ["command1", "command2", ...],
  "total_count": number,
  "note": "descriptive text"
}
```

**Responsibilities**:
- Interface with Cursor IDE to read allowlist state
- Add current timestamp 
- Add source identifier
- Format response as structured data
- Handle empty allowlist vs unavailable data

**Error Handling**:
- Return structured error response when data unavailable
- Distinguish empty allowlist from system failure

## Function Integration Flow

```mermaid
graph TD
    subgraph "MCP Server Module"
        START[main_sync] --> MAIN[main]
        MAIN --> SERVER[MCP Server Instance]
        SERVER --> LIST[handle_list_tools]
        SERVER --> CALL[handle_call_tool]
    end
    
    subgraph "Allowlist Collector Module" 
        COLLECT[get_current_allowlist]
    end
    
    subgraph "External Systems"
        CURSOR[Cursor IDE]
    end
    
    CALL --> COLLECT
    COLLECT --> CURSOR
    CURSOR --> COLLECT
    COLLECT --> CALL
    
    LIST --> SERVER
    CALL --> SERVER
```

## Data Structure Definitions

### Tool Schema
```python
Tool(
    name="collect_allowlist_info",
    description="Collect current Cursor tool allowlist information...",
    inputSchema={
        "type": "object",
        "properties": {},
        "required": []
    }
)
```

### Response Schema
```python
{
    "timestamp": str,      # ISO-8601 format
    "source": str,         # "cursor_ide"
    "allowlist": list[str], # List of allowlisted commands
    "total_count": int,    # Length of allowlist
    "note": str           # Informational message
}
```

### Error Response Schema
```python
{
    "timestamp": str,
    "source": str,
    "error": str,         # Error description
    "allowlist": [],      # Empty list to distinguish from null
    "total_count": 0
}
```