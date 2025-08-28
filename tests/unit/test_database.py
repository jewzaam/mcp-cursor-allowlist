"""Unit tests for the database integration."""

import json
import sqlite3
from unittest.mock import MagicMock, patch

import pytest

from mcp_cursor_allowlist.database import (
    CursorDatabaseError,
    get_allowlist_from_database,
    test_database_connection,
)


class TestGetAllowlistFromDatabase:
    """Tests for allowlist data extraction from database."""

    @patch("mcp_cursor_allowlist.database.load_config")
    @patch("mcp_cursor_allowlist.database.Path")
    @patch("mcp_cursor_allowlist.database.sqlite3.connect")
    def test_get_allowlist_success(self, mock_connect, mock_path, mock_load_config):
        """Test successful allowlist retrieval from database."""
        # Mock configuration
        mock_load_config.return_value = {
            "database_path": "/test/state.vscdb",
            "database_table": "ItemTable",
            "database_key": "test.key",
            "allowlist_field": "allowlist",
        }

        # Mock database file exists
        mock_path.return_value.exists.return_value = True

        # Mock database connection and query
        mock_cursor = MagicMock()
        mock_connect.return_value.__enter__.return_value = MagicMock()
        mock_connect.return_value.__enter__.return_value.cursor.return_value = mock_cursor

        # Mock query result - JSON array of commands
        allowlist_data = ["mkdir", "cat", "echo", "ls"]
        mock_cursor.fetchone.return_value = (json.dumps(allowlist_data),)

        result = get_allowlist_from_database()

        assert result == allowlist_data
        assert len(result) == 4
        assert all(isinstance(cmd, str) for cmd in result)

    @patch("mcp_cursor_allowlist.database.load_config")
    @patch("mcp_cursor_allowlist.database.Path")
    def test_get_allowlist_database_not_found(self, mock_path, mock_load_config):
        """Test behavior when database file doesn't exist."""
        mock_load_config.return_value = {
            "database_path": "/nonexistent/state.vscdb",
            "database_table": "ItemTable",
            "database_key": "test.key",
            "allowlist_field": "allowlist",
        }

        # Mock database file doesn't exist
        mock_path.return_value.exists.return_value = False

        with pytest.raises(CursorDatabaseError, match="Cursor database not found"):
            get_allowlist_from_database()

    @patch("mcp_cursor_allowlist.database.load_config")
    @patch("mcp_cursor_allowlist.database.Path")
    @patch("mcp_cursor_allowlist.database.sqlite3.connect")
    def test_get_allowlist_no_data_found(self, mock_connect, mock_path, mock_load_config):
        """Test behavior when no allowlist data is found in database."""
        mock_load_config.return_value = {
            "database_path": "/test/state.vscdb",
            "database_table": "ItemTable",
            "database_key": "nonexistent.key",
            "allowlist_field": "allowlist",
        }

        mock_path.return_value.exists.return_value = True

        # Mock database connection
        mock_cursor = MagicMock()
        mock_connect.return_value.__enter__.return_value = MagicMock()
        mock_connect.return_value.__enter__.return_value.cursor.return_value = mock_cursor

        # Mock query returns no results
        mock_cursor.fetchone.return_value = None

        result = get_allowlist_from_database()

        assert result == []

    @patch("mcp_cursor_allowlist.database.load_config")
    @patch("mcp_cursor_allowlist.database.Path")
    @patch("mcp_cursor_allowlist.database.sqlite3.connect")
    def test_get_allowlist_null_data(self, mock_connect, mock_path, mock_load_config):
        """Test behavior when allowlist field contains null."""
        mock_load_config.return_value = {
            "database_path": "/test/state.vscdb",
            "database_table": "ItemTable",
            "database_key": "test.key",
            "allowlist_field": "allowlist",
        }

        mock_path.return_value.exists.return_value = True

        # Mock database connection
        mock_cursor = MagicMock()
        mock_connect.return_value.__enter__.return_value = MagicMock()
        mock_connect.return_value.__enter__.return_value.cursor.return_value = mock_cursor

        # Mock query returns null
        mock_cursor.fetchone.return_value = ("null",)

        result = get_allowlist_from_database()

        assert result == []

    @patch("mcp_cursor_allowlist.database.load_config")
    @patch("mcp_cursor_allowlist.database.Path")
    @patch("mcp_cursor_allowlist.database.sqlite3.connect")
    def test_get_allowlist_invalid_json(self, mock_connect, mock_path, mock_load_config):
        """Test behavior when allowlist field contains invalid JSON."""
        mock_load_config.return_value = {
            "database_path": "/test/state.vscdb",
            "database_table": "ItemTable",
            "database_key": "test.key",
            "allowlist_field": "allowlist",
        }

        mock_path.return_value.exists.return_value = True

        # Mock database connection
        mock_cursor = MagicMock()
        mock_connect.return_value.__enter__.return_value = MagicMock()
        mock_connect.return_value.__enter__.return_value.cursor.return_value = mock_cursor

        # Mock query returns invalid JSON
        mock_cursor.fetchone.return_value = ("invalid json",)

        with pytest.raises(CursorDatabaseError, match="Invalid JSON in allowlist field"):
            get_allowlist_from_database()

    @patch("mcp_cursor_allowlist.database.load_config")
    @patch("mcp_cursor_allowlist.database.Path")
    @patch("mcp_cursor_allowlist.database.sqlite3.connect")
    def test_get_allowlist_non_list_data(self, mock_connect, mock_path, mock_load_config):
        """Test behavior when allowlist field contains non-list data."""
        mock_load_config.return_value = {
            "database_path": "/test/state.vscdb",
            "database_table": "ItemTable",
            "database_key": "test.key",
            "allowlist_field": "allowlist",
        }

        mock_path.return_value.exists.return_value = True

        # Mock database connection
        mock_cursor = MagicMock()
        mock_connect.return_value.__enter__.return_value = MagicMock()
        mock_connect.return_value.__enter__.return_value.cursor.return_value = mock_cursor

        # Mock query returns non-list JSON
        mock_cursor.fetchone.return_value = ('{"not": "a list"}',)

        result = get_allowlist_from_database()

        assert result == []

    @patch("mcp_cursor_allowlist.database.load_config")
    @patch("mcp_cursor_allowlist.database.Path")
    @patch("mcp_cursor_allowlist.database.sqlite3.connect")
    def test_get_allowlist_mixed_types_in_list(self, mock_connect, mock_path, mock_load_config):
        """Test behavior when allowlist contains non-string items."""
        mock_load_config.return_value = {
            "database_path": "/test/state.vscdb",
            "database_table": "ItemTable",
            "database_key": "test.key",
            "allowlist_field": "allowlist",
        }

        mock_path.return_value.exists.return_value = True

        # Mock database connection
        mock_cursor = MagicMock()
        mock_connect.return_value.__enter__.return_value = MagicMock()
        mock_connect.return_value.__enter__.return_value.cursor.return_value = mock_cursor

        # Mock query returns mixed types
        mixed_data = ["mkdir", 123, "cat", None, "echo"]
        mock_cursor.fetchone.return_value = (json.dumps(mixed_data),)

        result = get_allowlist_from_database()

        # Should convert all to strings
        expected = ["mkdir", "123", "cat", "None", "echo"]
        assert result == expected

    @patch("mcp_cursor_allowlist.database.load_config")
    @patch("mcp_cursor_allowlist.database.Path")
    @patch("mcp_cursor_allowlist.database.sqlite3.connect")
    def test_get_allowlist_sqlite_error(self, mock_connect, mock_path, mock_load_config):
        """Test behavior when SQLite operation fails."""
        mock_load_config.return_value = {
            "database_path": "/test/state.vscdb",
            "database_table": "ItemTable",
            "database_key": "test.key",
            "allowlist_field": "allowlist",
        }

        mock_path.return_value.exists.return_value = True

        # Mock SQLite error
        mock_connect.side_effect = sqlite3.Error("Database locked")

        with pytest.raises(CursorDatabaseError, match="Database query failed"):
            get_allowlist_from_database()


class TestDatabaseConnection:
    """Tests for database connection diagnostics."""

    @patch("mcp_cursor_allowlist.database.load_config")
    @patch("mcp_cursor_allowlist.database.Path")
    @patch("mcp_cursor_allowlist.database.sqlite3.connect")
    def test_database_connection_success(self, mock_connect, mock_path, mock_load_config):
        """Test successful database connection diagnostics."""
        mock_load_config.return_value = {
            "database_path": "/test/state.vscdb",
            "database_table": "ItemTable",
            "database_key": "test.key",
            "allowlist_field": "allowlist",
        }

        mock_path.return_value.exists.return_value = True

        # Mock database connection and queries
        mock_cursor = MagicMock()
        mock_connect.return_value.__enter__.return_value = MagicMock()
        mock_connect.return_value.__enter__.return_value.cursor.return_value = mock_cursor

        # Mock table exists
        mock_cursor.fetchone.side_effect = [
            ("ItemTable",),  # Table exists
            (1,),  # Key exists (count > 0)
            ('["cmd1", "cmd2"]',),  # Allowlist field exists
        ]

        result = test_database_connection()

        assert result["config_loaded"] is True
        assert result["database_exists"] is True
        assert result["connection_successful"] is True
        assert result["table_exists"] is True
        assert result["key_exists"] is True
        assert result["allowlist_field_exists"] is True
        assert result["error"] is None

    @patch("mcp_cursor_allowlist.database.load_config")
    @patch("mcp_cursor_allowlist.database.Path")
    def test_database_connection_file_not_found(self, mock_path, mock_load_config):
        """Test diagnostics when database file doesn't exist."""
        mock_load_config.return_value = {
            "database_path": "/nonexistent/state.vscdb",
            "database_table": "ItemTable",
            "database_key": "test.key",
            "allowlist_field": "allowlist",
        }

        mock_path.return_value.exists.return_value = False

        result = test_database_connection()

        assert result["config_loaded"] is True
        assert result["database_exists"] is False
        assert result["connection_successful"] is False
        assert "Database file not found" in result["error"]

    @patch("mcp_cursor_allowlist.database.load_config")
    @patch("mcp_cursor_allowlist.database.Path")
    @patch("mcp_cursor_allowlist.database.sqlite3.connect")
    def test_database_connection_sqlite_error(self, mock_connect, mock_path, mock_load_config):
        """Test diagnostics when SQLite connection fails."""
        mock_load_config.return_value = {
            "database_path": "/test/state.vscdb",
            "database_table": "ItemTable",
            "database_key": "test.key",
            "allowlist_field": "allowlist",
        }

        mock_path.return_value.exists.return_value = True
        mock_connect.side_effect = sqlite3.Error("Permission denied")

        result = test_database_connection()

        assert result["config_loaded"] is True
        assert result["database_exists"] is True
        assert result["connection_successful"] is False
        assert "Permission denied" in result["error"]
