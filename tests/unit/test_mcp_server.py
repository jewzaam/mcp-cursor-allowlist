"""Unit tests for the MCP server functionality."""

import json
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mcp_cursor_allowlist.mcp_server import (
    get_current_allowlist,
    get_current_allowlist_empty,
    handle_call_tool,
    handle_list_tools,
    main,
    main_sync,
)


class TestResponseHandling:
    """Response Handling - JSON Response Tests."""

    @patch("mcp_cursor_allowlist.mcp_server.get_allowlist_from_database")
    def test_resp_01_collect_allowlist_info_returns_valid_json_response(self, mock_get_db):
        """RESP-01: collect_allowlist_info returns valid JSON response."""
        # Mock database to return test data (plain commands, no Shell() wrapper)
        mock_get_db.return_value = ["ls", "cat", "pwd"]

        result = get_current_allowlist()

        # Should be valid dict that can be JSON serialized
        json_str = json.dumps(result)
        parsed_back = json.loads(json_str)

        assert isinstance(result, dict)
        assert result == parsed_back

    @patch("mcp_cursor_allowlist.mcp_server.get_allowlist_from_database")
    def test_resp_02_response_contains_allowlist_data_from_cursor_ide(self, mock_get_db):
        """RESP-02: Response contains allowlist data from Cursor IDE."""
        # Mock database to return test data (plain commands, no Shell() wrapper)
        mock_get_db.return_value = ["ls", "cat", "pwd"]

        result = get_current_allowlist()

        assert "allowlist" in result
        assert isinstance(result["allowlist"], list)
        assert len(result["allowlist"]) > 0

        # Should contain command strings
        for command in result["allowlist"]:
            assert isinstance(command, str)
            assert len(command) > 0

    @patch("mcp_cursor_allowlist.mcp_server.get_allowlist_from_database")
    def test_resp_03_response_includes_timestamp_indicating_when_data_was_collected(
        self, mock_get_db
    ):
        """RESP-03: Response includes timestamp indicating when data was collected."""
        # Mock database to return test data (plain commands, no Shell() wrapper)
        mock_get_db.return_value = ["ls", "cat", "pwd"]

        result = get_current_allowlist()

        assert "timestamp" in result
        assert isinstance(result["timestamp"], str)

        # Should be valid ISO format timestamp
        parsed_timestamp = datetime.fromisoformat(result["timestamp"])
        assert isinstance(parsed_timestamp, datetime)

        # Should be recent (within last 10 seconds)
        time_diff = datetime.now() - parsed_timestamp
        assert time_diff.total_seconds() < 10

    @patch("mcp_cursor_allowlist.mcp_server.get_allowlist_from_database")
    def test_resp_04_response_includes_source_identifier_indicating_data_origin(self, mock_get_db):
        """RESP-04: Response includes source identifier indicating data origin."""
        # Mock database to return test data (plain commands, no Shell() wrapper)
        mock_get_db.return_value = ["ls", "cat", "pwd"]

        result = get_current_allowlist()

        assert "source" in result
        assert result["source"] == "cursor_ide"
        assert isinstance(result["source"], str)


class TestErrorHandling:
    """Error Handling - Graceful Error Management Tests."""

    @patch("mcp_cursor_allowlist.mcp_server.datetime")
    def test_err_01_system_handles_unavailable_allowlist_data_gracefully(self, mock_datetime):
        """ERR-01: System handles unavailable allowlist data gracefully."""
        # Simulate datetime.now() raising an exception (system failure)
        mock_datetime.now.side_effect = Exception("System failure")

        with pytest.raises(RuntimeError) as exc_info:
            get_current_allowlist()

        # Should raise clear error message
        assert "Unable to access Cursor IDE allowlist data" in str(exc_info.value)
        assert "system failure" in str(exc_info.value)

    def test_err_02_empty_allowlist_is_distinguished_from_system_failure(self):
        """ERR-02: Empty allowlist is distinguished from system failure."""
        # Test empty allowlist (valid state)
        empty_result = get_current_allowlist_empty()
        assert empty_result["allowlist"] == []
        assert empty_result["total_count"] == 0
        assert "valid empty state" in empty_result["note"]

        # Test system failure (should raise exception)
        with patch("mcp_cursor_allowlist.mcp_server.datetime") as mock_datetime:
            mock_datetime.now.side_effect = Exception("Database error")

            with pytest.raises(RuntimeError):
                get_current_allowlist()

    def test_err_03_error_responses_are_clear_and_informative(self):
        """ERR-03: Error responses are clear and informative."""
        with patch("mcp_cursor_allowlist.mcp_server.datetime") as mock_datetime:
            mock_datetime.now.side_effect = ConnectionError("Cannot connect to database")

            with pytest.raises(RuntimeError) as exc_info:
                get_current_allowlist()

            error_message = str(exc_info.value)
            assert "Unable to access Cursor IDE allowlist data" in error_message
            assert "system failure" in error_message
            assert "not an empty allowlist" in error_message


class TestStatelessOperation:
    """Stateless Operation - Ephemeral System Tests."""

    @patch("mcp_cursor_allowlist.mcp_server.get_allowlist_from_database")
    def test_state_01_system_maintains_no_state_in_memory_between_requests(self, mock_get_db):
        """STATE-01: System maintains no state in memory between requests."""
        # Mock database to return test data (plain commands, no Shell() wrapper)
        mock_get_db.return_value = ["ls", "cat", "pwd"]

        # Multiple calls should be independent
        result1 = get_current_allowlist()
        result2 = get_current_allowlist()

        # Timestamps should be different (fresh generation each time)
        assert result1["timestamp"] != result2["timestamp"]

        # Content should be identical (stateless)
        assert result1["allowlist"] == result2["allowlist"]
        assert result1["source"] == result2["source"]

    @patch("mcp_cursor_allowlist.mcp_server.get_allowlist_from_database")
    def test_state_02_system_saves_no_data_to_disk(self, mock_get_db):
        """STATE-02: System saves no data to disk."""
        import os
        import tempfile

        # Mock database to return test data (plain commands, no Shell() wrapper)
        mock_get_db.return_value = ["ls", "cat", "pwd"]

        # Monitor file system operations during function call
        with tempfile.TemporaryDirectory() as temp_dir:
            initial_files = set(os.listdir(temp_dir))

            # Change to temp directory and call function
            original_cwd = os.getcwd()
            try:
                os.chdir(temp_dir)
                get_current_allowlist()
                final_files = set(os.listdir(temp_dir))
            finally:
                os.chdir(original_cwd)

            # No new files should be created
            assert initial_files == final_files

    @patch("mcp_cursor_allowlist.mcp_server.get_allowlist_from_database")
    def test_state_03_system_operates_as_ephemeral_and_transient_service(self, mock_get_db):
        """STATE-03: System operates as ephemeral and transient service."""
        # Mock database to return fresh list each time (plain commands, no Shell() wrapper)
        mock_get_db.side_effect = lambda: ["ls", "cat", "pwd"]

        # Function should not create persistent objects or caches
        result1 = get_current_allowlist()

        # Modify result - should not affect subsequent calls
        result1["allowlist"].append("malicious_command")
        result1["modified"] = True

        # Fresh call should be unaffected
        result2 = get_current_allowlist()
        assert "modified" not in result2
        assert "malicious_command" not in result2["allowlist"]

        # Function should not store any module-level state
        import mcp_cursor_allowlist.mcp_server as server_module

        # No class attributes or module variables should store allowlist data
        for attr_name in dir(server_module):
            if not attr_name.startswith("_"):
                attr_value = getattr(server_module, attr_name)
                if hasattr(attr_value, "__dict__"):
                    # Check if any object stores allowlist-related state
                    obj_dict = getattr(attr_value, "__dict__", {})
                    for key, value in obj_dict.items():
                        if isinstance(value, list | dict) and "allowlist" in str(value).lower():
                            pytest.fail(f"Found persistent allowlist state in {attr_name}.{key}")


class TestMCPIntegration:
    """MCP Server Integration Tests."""

    @pytest.mark.asyncio
    async def test_mcp_01_handle_list_tools_returns_collect_allowlist_info(self):
        """MCP-01: MCP server implements Model Context Protocol correctly."""
        tools = await handle_list_tools()

        assert len(tools) == 2
        tool_names = [tool.name for tool in tools]
        assert "collect_allowlist_info" in tool_names
        assert "sync_allowlist_to_cli" in tool_names

        # Check that both tools have proper schemas
        for tool in tools:
            assert tool.inputSchema is not None
            assert len(tool.description) > 0

    @pytest.mark.asyncio
    async def test_tool_01_server_exposes_tool_named_collect_allowlist_info(self):
        """TOOL-01: Server exposes tool named "collect_allowlist_info"."""
        tools = await handle_list_tools()

        tool_names = [tool.name for tool in tools]
        assert "collect_allowlist_info" in tool_names

    @pytest.mark.asyncio
    async def test_tool_02_collect_allowlist_info_tool_has_proper_input_schema(self):
        """TOOL-02: collect_allowlist_info tool has proper input schema."""
        tools = await handle_list_tools()

        allowlist_tool = next(tool for tool in tools if tool.name == "collect_allowlist_info")
        schema = allowlist_tool.inputSchema

        assert schema["type"] == "object"
        assert "properties" in schema
        assert "required" in schema

    @pytest.mark.asyncio
    async def test_tool_03_collect_allowlist_info_tool_has_descriptive_description(self):
        """TOOL-03: collect_allowlist_info tool has descriptive description."""
        tools = await handle_list_tools()

        allowlist_tool = next(tool for tool in tools if tool.name == "collect_allowlist_info")
        description = allowlist_tool.description

        assert len(description) > 50  # Should be descriptive
        assert "allowlist" in description.lower()
        assert "cursor" in description.lower()

    @pytest.mark.asyncio
    @patch("mcp_cursor_allowlist.mcp_server.get_allowlist_from_database")
    async def test_handle_call_tool_collect_allowlist_info(self, mock_get_db):
        """Test that handle_call_tool works for collect_allowlist_info."""
        # Mock database to return test data (plain commands, no Shell() wrapper)
        mock_get_db.return_value = ["ls", "cat", "pwd"]

        result = await handle_call_tool("collect_allowlist_info", {})

        assert len(result) == 1
        assert result[0].type == "text"

        # Parse the JSON response
        data = json.loads(result[0].text)
        assert "timestamp" in data
        assert "allowlist" in data
        assert "total_count" in data

    @pytest.mark.asyncio
    async def test_handle_call_tool_sync_allowlist_to_cli_merge(self):
        """Test that handle_call_tool works for sync_allowlist_to_cli in merge mode."""
        with (
            patch("mcp_cursor_allowlist.mcp_server.get_current_allowlist") as mock_get_allowlist,
            patch("mcp_cursor_allowlist.mcp_server.sync_allowlist_to_cli") as mock_sync,
        ):
            # Mock the allowlist data - plain commands from database (no Shell() wrapper)
            mock_get_allowlist.return_value = {
                "timestamp": "2025-10-14T12:00:00",
                "source": "cursor_ide",
                "allowlist": ["ls", "cat"],
                "total_count": 2,
            }

            # Mock the sync result - wrapped commands in output
            mock_sync.return_value = {
                "success": True,
                "mode": "merge",
                "original_count": 1,
                "new_count": 2,
                "added_count": 1,
                "removed_count": 0,
                "config_path": "/home/user/.cursor/cli-config.json",
                "backup_path": None,
                "synced_commands": ["Shell(cat)", "Shell(ls)"],
            }

            result = await handle_call_tool("sync_allowlist_to_cli", {"mode": "merge"})

            assert len(result) == 1
            assert result[0].type == "text"

            # Parse the JSON response
            data = json.loads(result[0].text)
            assert data["success"] is True
            assert data["mode"] == "merge"
            assert data["added_count"] == 1
            assert "source_timestamp" in data

            # Verify the sync function was called with plain commands (no Shell() wrapper)
            mock_sync.assert_called_once_with(["ls", "cat"], "merge", True)

    @pytest.mark.asyncio
    async def test_handle_call_tool_sync_allowlist_to_cli_reset(self):
        """Test that handle_call_tool works for sync_allowlist_to_cli in reset mode."""
        with (
            patch("mcp_cursor_allowlist.mcp_server.get_current_allowlist") as mock_get_allowlist,
            patch("mcp_cursor_allowlist.mcp_server.sync_allowlist_to_cli") as mock_sync,
        ):
            # Mock the allowlist data - plain commands from database (no Shell() wrapper)
            mock_get_allowlist.return_value = {
                "timestamp": "2025-10-14T12:00:00",
                "source": "cursor_ide",
                "allowlist": ["ls"],
                "total_count": 1,
            }

            # Mock the sync result - wrapped commands in output
            mock_sync.return_value = {
                "success": True,
                "mode": "reset",
                "original_count": 5,
                "new_count": 1,
                "added_count": 1,
                "removed_count": 5,
                "config_path": "/home/user/.cursor/cli-config.json",
                "backup_path": "/home/user/.cursor/cli-config.backup.20251014.json",
                "synced_commands": ["Shell(ls)"],
            }

            result = await handle_call_tool(
                "sync_allowlist_to_cli", {"mode": "reset", "create_backup": True}
            )

            assert len(result) == 1
            data = json.loads(result[0].text)
            assert data["success"] is True
            assert data["mode"] == "reset"
            assert data["removed_count"] == 5

            # Verify the sync function was called with plain commands (no Shell() wrapper)
            mock_sync.assert_called_once_with(["ls"], "reset", True)

    @pytest.mark.asyncio
    async def test_handle_call_tool_sync_empty_allowlist(self):
        """Test that sync tool handles empty allowlist gracefully."""
        with patch("mcp_cursor_allowlist.mcp_server.get_current_allowlist") as mock_get_allowlist:
            # Mock empty allowlist
            mock_get_allowlist.return_value = {
                "timestamp": "2025-10-14T12:00:00",
                "source": "cursor_ide",
                "allowlist": [],
                "total_count": 0,
            }

            result = await handle_call_tool("sync_allowlist_to_cli", {})

            assert len(result) == 1
            data = json.loads(result[0].text)
            assert data["success"] is False
            assert "No commands in current allowlist" in data["error"]

    @pytest.mark.asyncio
    async def test_handle_call_tool_unknown_tool_raises_error(self):
        """Test that handle_call_tool raises error for unknown tools."""
        with pytest.raises(ValueError, match="Unknown tool"):
            await handle_call_tool("nonexistent_tool", {})

    @pytest.mark.asyncio
    async def test_main_server_startup_logging(self):
        """Test main() function logs startup message and calls MCP components."""
        with (
            patch("mcp_cursor_allowlist.mcp_server.stdio_server") as mock_stdio_server,
            patch("mcp_cursor_allowlist.mcp_server.server.run") as mock_server_run,
            patch("mcp_cursor_allowlist.mcp_server.logger") as mock_logger,
        ):
            # Mock stdio_server to return immediately without doing anything
            mock_stdio_server.return_value.__aenter__ = AsyncMock(
                return_value=(MagicMock(), MagicMock())
            )
            mock_stdio_server.return_value.__aexit__ = AsyncMock(return_value=None)

            # Mock server.run to avoid actual server startup
            mock_server_run.return_value = None

            # Call the function
            await main()

            # Verify logging happened
            mock_logger.info.assert_called_with("Starting MCP Cursor Allowlist server...")

            # Verify stdio_server was called
            mock_stdio_server.assert_called_once()

            # Verify server.run was called
            mock_server_run.assert_called_once()

    def test_initialization_options_creation(self):
        """Test that InitializationOptions can be created with proper values."""
        from mcp.server.models import InitializationOptions

        from mcp_cursor_allowlist.mcp_server import server

        # This tests that the InitializationOptions creation logic is correct
        # without running the full server
        capabilities = server.get_capabilities(
            notification_options=type("NotificationOptions", (), {"tools_changed": False})(),
            experimental_capabilities={},
        )

        init_options = InitializationOptions(
            server_name="mcp-cursor-allowlist",
            server_version="0.1.0",
            capabilities=capabilities,
        )

        assert init_options.server_name == "mcp-cursor-allowlist"
        assert init_options.server_version == "0.1.0"
        assert init_options.capabilities is not None

    def test_main_sync_wrapper(self):
        """Test main_sync() synchronous wrapper function."""
        with patch("mcp_cursor_allowlist.mcp_server.asyncio.run") as mock_asyncio_run:
            main_sync()

            # Verify asyncio.run was called with main function
            mock_asyncio_run.assert_called_once()
            args, _kwargs = mock_asyncio_run.call_args
            assert len(args) == 1
            # Verify it's calling the main coroutine function
            assert hasattr(args[0], "__await__")
