# MCP Cursor Allowlist Test Plan

This document maps 1:1 to unit tests in the codebase. Each test item corresponds to a specific test method for the project. Validation (✅) is NEVER done by the LLM, always done by a human, checking that implementation meets the intent of the test, not just technically the literal interpretation of the description.

## MCP Server - MCP Protocol Implementation Tests

| Test ID | Description | Validated |
|---------|-------------|-----------|
| MCP-01 | MCP server implements Model Context Protocol correctly | |
| MCP-02 | MCP server uses stdio transport for communication | |
| MCP-03 | MCP server is compatible with MCP protocol version 1.0 or higher | |

## Tool Exposure - collect_allowlist_info Tool Tests

| Test ID | Description | Validated |
|---------|-------------|-----------|
| TOOL-01 | Server exposes tool named "collect_allowlist_info" | |
| TOOL-02 | collect_allowlist_info tool has proper input schema | |
| TOOL-03 | collect_allowlist_info tool has descriptive description | |

## Response Handling - JSON Response Tests

| Test ID | Description | Validated |
|---------|-------------|-----------|
| RESP-01 | collect_allowlist_info returns valid JSON response | |
| RESP-02 | Response contains allowlist data from Cursor IDE | |
| RESP-03 | Response includes timestamp indicating when data was collected | |
| RESP-04 | Response includes source identifier indicating data origin | |

## Error Handling - Graceful Error Management Tests

| Test ID | Description | Validated |
|---------|-------------|-----------|
| ERR-01 | System handles unavailable allowlist data gracefully | |
| ERR-02 | Empty allowlist is distinguished from system failure | |
| ERR-03 | Error responses are clear and informative | |

## Stateless Operation - Ephemeral System Tests

| Test ID | Description | Validated |
|---------|-------------|-----------|
| STATE-01 | System maintains no state in memory between requests | |
| STATE-02 | System saves no data to disk | |
| STATE-03 | System operates as ephemeral and transient service | |