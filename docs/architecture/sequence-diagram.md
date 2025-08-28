# Sequence Diagram - MCP Cursor Allowlist Data Flow

This document shows the sequence of interactions during a typical allowlist data collection request.

## Data Flow Sequence

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Cursor as Cursor IDE
    participant MCP as MCP Server
    participant Collector as Allowlist Collector

    Dev->>Cursor: Request allowlist info
    Cursor->>MCP: MCP tool call: collect_allowlist_info
    note over Cursor,MCP: stdio transport
    
    MCP->>Collector: get_current_allowlist()
    Collector->>Cursor: Read allowlist state
    note over Collector,Cursor: System integration
    
    alt Allowlist data available
        Cursor-->>Collector: Return allowlist data
        Collector->>Collector: Add timestamp
        Collector->>Collector: Add source metadata
        Collector->>Collector: Format as JSON
        Collector-->>MCP: Formatted JSON
        
        MCP-->>Cursor: JSON response
        note over MCP,Cursor: stdio transport
        Cursor-->>Dev: Display allowlist info
        
    else Allowlist data unavailable
        Cursor-->>Collector: Error/empty state
        Collector->>Collector: Format error response
        Collector-->>MCP: Error JSON
        
        MCP-->>Cursor: Error response
        note over MCP,Cursor: stdio transport
        Cursor-->>Dev: Display error message
    end
```

## Sequence Details

### Happy Path Flow
1. **Developer Request**: Developer requests allowlist information through Cursor IDE
2. **MCP Invocation**: Cursor IDE calls collect_allowlist_info tool via MCP protocol
3. **Data Collection**: MCP Server calls Allowlist Collector to get current state
4. **System Integration**: Collector reads allowlist data from Cursor IDE internal state
5. **Response Formatting**: Collector adds timestamp, source identifier, and formats as JSON
6. **Response Delivery**: Formatted JSON returned through stdio transport to Cursor IDE
7. **User Display**: Cursor IDE presents allowlist information to developer

### Error Path Flow
1. **Request Initiation**: Same as happy path
2. **Data Collection Failure**: Allowlist data is unavailable or inaccessible
3. **Error Handling & Formatting**: Collector creates structured error response with proper formatting
4. **Error Delivery**: Error response returned to Cursor IDE
5. **Error Display**: User sees clear error message distinguishing failure from empty allowlist

## Timing Characteristics

- **Synchronous**: All internal calls are synchronous within the MCP server
- **Asynchronous**: MCP protocol communication is asynchronous 
- **Stateless**: No state maintained between requests
- **Ephemeral**: No data persistence across request cycles

## Error Handling Points

1. **Collection Failure**: When Cursor IDE allowlist is inaccessible
2. **Format Failure**: When response formatting encounters errors
3. **Transport Failure**: When stdio communication is interrupted
4. **Protocol Failure**: When MCP protocol negotiation fails