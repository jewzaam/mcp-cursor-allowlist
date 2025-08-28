# Implementation Plan - MCP Cursor Allowlist

This document outlines the step-by-step implementation plan for the MCP Cursor Allowlist project based on the requirements, architecture, and test plans.

## Implementation Phases

### Phase 1: Foundation Setup
**Objective**: Establish basic project structure and dependencies

**Tasks**:
1. **Environment Setup**
   - Verify Python 3.10+ compatibility
   - Install MCP SDK dependencies
   - Configure development environment

2. **Project Structure**
   - Organize modules according to architecture
   - Set up import paths and package structure
   - Create placeholder files for main components

**Deliverables**: 
- Working Python environment
- Basic project structure
- Import dependencies resolved

**Validation**: Environment can import MCP SDK without errors

---

### Phase 2: Allowlist Collector Implementation
**Objective**: Implement core data collection functionality

**Tasks**:
1. **get_current_allowlist() Function**
   - Implement basic function signature
   - Add timestamp generation
   - Add source identifier
   - Create structured response format
   - Implement placeholder allowlist data (for initial testing)

2. **Error Handling**
   - Implement graceful error handling for unavailable data
   - Distinguish empty allowlist from system failure
   - Create structured error response format

3. **Unit Tests**
   - Implement tests for structured response format
   - Test timestamp inclusion
   - Test error handling scenarios
   - Test empty vs unavailable allowlist distinction

**Deliverables**:
- Working get_current_allowlist() function
- Comprehensive unit tests
- Error handling implementation

**Validation**: All unit tests pass for RESP-*, ERR-*, STATE-* test categories

---

### Phase 3: MCP Server Implementation  
**Objective**: Implement MCP protocol server functionality

**Tasks**:
1. **Tool Definition**
   - Implement handle_list_tools() function
   - Define collect_allowlist_info tool schema
   - Set proper tool description and input schema

2. **Tool Execution**
   - Implement handle_call_tool() function
   - Integrate with Allowlist Collector
   - Format response as TextContent
   - Handle unknown tool requests

3. **Server Setup**
   - Implement main() async function
   - Configure stdio transport
   - Set up MCP server initialization
   - Implement main_sync() wrapper

4. **Unit Tests**
   - Test tool list functionality
   - Test tool execution with valid/invalid requests
   - Test MCP protocol compliance
   - Test async/sync integration

**Deliverables**:
- Complete MCP server implementation
- Tool exposure and execution
- Unit tests for MCP-*, TOOL-* test categories

**Validation**: MCP server can start and handle basic tool requests

---

### Phase 4: Cursor IDE Integration
**Objective**: Replace placeholder data with real Cursor IDE allowlist access

**Reference**: See [Cursor Allowlist Configuration Research](research/cursor-allowlist.md) for complete database investigation, SQL queries, test results, and technical details.

**Tasks**:
1. **Configuration File Implementation**
   - Create config file structure: `mcp-cursor-allowlist-config.json`
   - Implement config file loading with platform-specific paths:
     - Linux/macOS: `~/.cursor/mcp-cursor-allowlist-config.json`
     - macOS: `~/Library/Application Support/Cursor/User/mcp-cursor-allowlist-config.json`
     - Windows: `%APPDATA%/Cursor/User/mcp-cursor-allowlist-config.json`
   - Default config with database parameters:
     ```json
     {
       "database_path": "~/.config/Cursor/User/globalStorage/state.vscdb",
       "database_table": "ItemTable", 
       "database_key": "src.vs.platform.reactivestorage.browser.reactiveStorageServiceImpl.persistentStorage.applicationUser",
       "allowlist_field": "composerState.yoloCommandAllowlist"
     }
     ```

2. **SQLite Database Integration**
   - Add SQLite dependency to project
   - Implement database connection and query execution
   - Extract allowlist using SQL query:
     ```sql
     SELECT json_extract(value, '$.composerState.yoloCommandAllowlist') 
     FROM ItemTable 
     WHERE key = 'src.vs.platform.reactivestorage.browser.reactiveStorageServiceImpl.persistentStorage.applicationUser'
     ```
   - Handle database access errors gracefully

3. **Real Data Collection**
   - Replace placeholder data in `get_current_allowlist()` function
   - Parse JSON array from database into list of commands
   - Add actual timestamp and source metadata
   - Test with real Cursor IDE allowlist (35+ commands expected)

4. **Integration Testing**
   - Test database access with various allowlist states
   - Verify correct command extraction and formatting
   - Test error handling when database is unavailable
   - Validate data format matches expected JSON structure

**Deliverables**:
- Configuration file system implementation
- SQLite database integration
- Real Cursor IDE allowlist data collection
- Working end-to-end system with actual data

**Validation**: System reads actual allowlist from `state.vscdb` and returns real command list

---

### Phase 5: System Integration & Testing
**Objective**: Complete system integration and comprehensive testing

**Tasks**:
1. **Full Integration Testing**
   - Test complete workflow in Cursor IDE environment
   - Verify MCP protocol compliance
   - Test error scenarios with real environment
   - Validate performance characteristics

2. **Edge Case Testing**
   - Test with empty allowlists
   - Test with unavailable Cursor IDE
   - Test with different project contexts
   - Test rapid consecutive calls

3. **Documentation Updates**
   - Update any implementation-specific documentation
   - Create usage instructions
   - Document any discovered limitations or considerations

**Deliverables**:
- Fully integrated and tested system
- Complete test coverage
- Updated documentation

**Validation**: All integration tests pass (CURSOR-*, MCP-INT-*, E2E-*, DATA-*, ERR-INT-*)

---

### Phase 6: Final Validation & Cleanup
**Objective**: Final validation and production readiness

**Tasks**:
1. **Non-Functional Requirements Validation**
   - Verify Python 3.10+ compatibility
   - Verify MCP protocol 1.0+ compatibility  
   - Confirm stateless/ephemeral operation
   - Validate error handling clarity

2. **Code Quality**
   - Run linting and type checking
   - Ensure code follows project standards
   - Remove any development/debug code
   - Optimize for minimal resource usage

3. **Final Testing**
   - Run complete test suite
   - Perform manual testing in Cursor IDE
   - Validate all requirements are met
   - Confirm no regressions

**Deliverables**:
- Production-ready implementation
- All tests passing
- Quality standards met

**Validation**: System meets all functional and non-functional requirements

## Implementation Dependencies

### Sequential Dependencies
- Phase 1 → Phase 2: Need environment before implementing functions
- Phase 2 → Phase 3: Need Allowlist Collector before MCP integration
- Phase 3 → Phase 4: Need MCP server before Cursor IDE integration
- Phase 4 → Phase 5: Need real integration before comprehensive testing

### Parallel Opportunities
- Unit test development can happen alongside implementation
- Documentation can be updated continuously
- Code quality checks can run throughout development

## Risk Mitigation

### Technical Risks
- **Cursor IDE Integration Unknown**: Research early in Phase 4, have fallback plan
- **MCP Protocol Changes**: Pin MCP SDK version, test compatibility
- **Performance Issues**: Monitor during Phase 5, optimize if needed

### Implementation Risks  
- **Complex Error Handling**: Focus on Phase 2 error scenarios early
- **Test Coverage Gaps**: Continuous testing throughout phases
- **Requirements Misunderstanding**: Validate against requirements after each phase

## Success Criteria

### Functional Validation
- All functional requirements (FR-001 through FR-004) implemented and working
- All non-functional requirements (NFR-001 through NFR-004) verified
- Complete test coverage with all tests passing

### Integration Validation
- System works end-to-end in Cursor IDE
- Collects real allowlist data
- Handles error cases gracefully
- Operates as ephemeral/stateless service

### Quality Validation
- Code meets project quality standards
- Performance is acceptable
- Documentation is complete and accurate
- System is maintainable and minimal