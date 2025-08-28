# MCP Cursor Allowlist Integration Test Plan

This document maps 1:1 to integration tests in the codebase. Each test item corresponds to a specific test method for the project. Validation (✅) is NEVER done by the LLM, always done by a human, checking that implementation meets the intent of the test, not just technically the literal interpretation of the description.

## Cursor IDE Integration - Real Environment Tests

| Test ID | Description | Validated |
|---------|-------------|-----------|
| CURSOR-01 | MCP server successfully connects to Cursor IDE via stdio transport | |
| CURSOR-02 | Server appears in Cursor IDE MCP tool list | |
| CURSOR-03 | collect_allowlist_info tool is available in Cursor IDE | |
| CURSOR-04 | Tool collects actual allowlist data from live Cursor IDE session | |

## MCP Protocol Integration - Transport and Communication Tests

| Test ID | Description | Validated |
|---------|-------------|-----------|
| MCP-INT-01 | Server handshake completes successfully with MCP client | |
| MCP-INT-02 | stdio transport handles bidirectional communication correctly | |
| MCP-INT-03 | Tool invocation follows complete MCP request-response cycle | |
| MCP-INT-04 | Server gracefully handles MCP protocol version negotiation | |

## End-to-End Workflow - Complete System Integration Tests

| Test ID | Description | Validated |
|---------|-------------|-----------|
| E2E-01 | Full workflow from Cursor IDE tool invocation to allowlist data return | |
| E2E-02 | Multiple consecutive tool calls return consistent data format | |
| E2E-03 | Server responds correctly when Cursor allowlist changes between calls | |
| E2E-04 | Tool works correctly in different Cursor IDE project contexts | |

## Real Data Collection - Live Allowlist Integration Tests

| Test ID | Description | Validated |
|---------|-------------|-----------|
| DATA-01 | Collects actual allowlist data when tools are approved in Cursor | |
| DATA-02 | Detects empty allowlist when no tools are approved | |
| DATA-03 | Captures allowlist changes after user approves/denies tools | |
| DATA-04 | Returns correct timestamp reflecting actual data collection time | |

## Error Integration - System Failure Integration Tests

| Test ID | Description | Validated |
|---------|-------------|-----------|
| ERR-INT-01 | Handles Cursor IDE unavailable or disconnected gracefully | |
| ERR-INT-02 | Recovers when allowlist data source is temporarily inaccessible | |
| ERR-INT-03 | Distinguishes between empty allowlist and data collection failure | |
| ERR-INT-04 | Maintains MCP protocol compliance during error conditions | |