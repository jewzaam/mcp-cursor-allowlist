"""Unit tests for the configuration management."""

import json
from pathlib import Path
from unittest.mock import mock_open, patch

from mcp_cursor_allowlist.config import (
    expand_path,
    get_config_path,
    get_default_config,
    load_config,
)


class TestConfigPath:
    """Tests for configuration path detection."""

    @patch("mcp_cursor_allowlist.config.Path.home")
    def test_get_config_path_returns_first_existing_path(self, mock_home):
        """Test that get_config_path returns the first existing path."""
        mock_home.return_value = Path("/home/user")

        with patch("pathlib.Path.exists") as mock_exists:
            # First path exists
            mock_exists.side_effect = lambda: True

            result = get_config_path()
            expected = Path("/home/user/.cursor/mcp-cursor-allowlist-config.json")

            assert result == expected

    @patch("mcp_cursor_allowlist.config.Path.home")
    def test_get_config_path_returns_default_when_none_exist(self, mock_home):
        """Test that get_config_path returns default path when none exist."""
        mock_home.return_value = Path("/home/user")

        with patch("pathlib.Path.exists") as mock_exists:
            # No paths exist
            mock_exists.return_value = False

            result = get_config_path()
            expected = Path("/home/user/.cursor/mcp-cursor-allowlist-config.json")

            assert result == expected


class TestDefaultConfig:
    """Tests for default configuration values."""

    @patch("mcp_cursor_allowlist.config.Path.home")
    def test_get_default_config_returns_expected_structure(self, mock_home):
        """Test that get_default_config returns proper structure."""
        mock_home.return_value = Path("/home/user")

        config = get_default_config()

        required_keys = ["database_path", "database_table", "database_key", "allowlist_field"]
        for key in required_keys:
            assert key in config
            assert isinstance(config[key], str)
            assert len(config[key]) > 0

    @patch("mcp_cursor_allowlist.config.Path.home")
    def test_get_default_config_database_path_format(self, mock_home):
        """Test that default database path has correct format."""
        mock_home.return_value = Path("/home/user")

        config = get_default_config()

        assert "state.vscdb" in config["database_path"]
        assert "Cursor" in config["database_path"]
        assert "globalStorage" in config["database_path"]


class TestLoadConfig:
    """Tests for configuration loading."""

    @patch("mcp_cursor_allowlist.config.get_config_path")
    def test_load_config_loads_existing_file(self, mock_get_path):
        """Test loading configuration from existing file."""
        config_data = {
            "database_path": "/custom/path/state.vscdb",
            "database_table": "CustomTable",
            "database_key": "custom.key",
            "allowlist_field": "custom.field",
        }

        mock_path = Path("/test/config.json")
        mock_get_path.return_value = mock_path

        with (
            patch("pathlib.Path.exists", return_value=True),
            patch("builtins.open", mock_open(read_data=json.dumps(config_data))),
        ):
            result = load_config()

            assert result == config_data

    @patch("mcp_cursor_allowlist.config.get_config_path")
    @patch("mcp_cursor_allowlist.config.get_default_config")
    def test_load_config_creates_default_when_missing(self, mock_default, mock_get_path):
        """Test creating default config when file doesn't exist."""
        default_config = {"database_path": "/default/path"}
        mock_default.return_value = default_config

        mock_path = Path("/test/config.json")
        mock_get_path.return_value = mock_path

        with (
            patch("pathlib.Path.exists", return_value=False),
            patch("pathlib.Path.mkdir"),
            patch("builtins.open", mock_open()) as mock_file,
        ):
            result = load_config()

            assert result == default_config
            mock_file.assert_called_once_with(mock_path, "w")

    @patch("mcp_cursor_allowlist.config.get_config_path")
    def test_load_config_handles_json_decode_error(self, mock_get_path):
        """Test handling of invalid JSON in config file."""
        mock_path = Path("/test/config.json")
        mock_get_path.return_value = mock_path

        with (
            patch("pathlib.Path.exists", return_value=True),
            patch("builtins.open", mock_open(read_data="invalid json")),
            patch("mcp_cursor_allowlist.config.get_default_config") as mock_default,
        ):
            mock_default.return_value = {"database_path": "/fallback"}

            result = load_config()

            # Should return default config on JSON error
            assert result == {"database_path": "/fallback"}

    @patch("mcp_cursor_allowlist.config.get_config_path")
    def test_load_config_validates_required_keys(self, mock_get_path):
        """Test that missing keys are filled with defaults."""
        incomplete_config = {"database_path": "/custom/path"}
        default_config = {
            "database_path": "/default/path",
            "database_table": "DefaultTable",
            "database_key": "default.key",
            "allowlist_field": "default.field",
        }

        mock_path = Path("/test/config.json")
        mock_get_path.return_value = mock_path

        with (
            patch("pathlib.Path.exists", return_value=True),
            patch("builtins.open", mock_open(read_data=json.dumps(incomplete_config))),
            patch("mcp_cursor_allowlist.config.get_default_config", return_value=default_config),
        ):
            result = load_config()

            # Should keep custom value and add defaults for missing keys
            assert result["database_path"] == "/custom/path"  # Custom value kept
            assert result["database_table"] == "DefaultTable"  # Default added
            assert result["database_key"] == "default.key"  # Default added
            assert result["allowlist_field"] == "default.field"  # Default added


class TestExpandPath:
    """Tests for path expansion utility."""

    def test_expand_path_expands_user_home(self):
        """Test that expand_path expands ~ to user home."""
        with (
            patch("os.path.expanduser") as mock_expand_user,
            patch("os.path.expandvars") as mock_expand_vars,
        ):
            mock_expand_vars.return_value = "~/test/path"
            mock_expand_user.return_value = "/home/user/test/path"

            result = expand_path("~/test/path")

            mock_expand_vars.assert_called_once_with("~/test/path")
            mock_expand_user.assert_called_once_with("~/test/path")
            assert result == "/home/user/test/path"

    def test_expand_path_expands_environment_variables(self):
        """Test that expand_path expands environment variables."""
        with (
            patch("os.path.expanduser") as mock_expand_user,
            patch("os.path.expandvars") as mock_expand_vars,
        ):
            mock_expand_vars.return_value = "/expanded/HOME/test"
            mock_expand_user.return_value = "/expanded/HOME/test"

            result = expand_path("$HOME/test")

            mock_expand_vars.assert_called_once_with("$HOME/test")
            mock_expand_user.assert_called_once_with("/expanded/HOME/test")
            assert result == "/expanded/HOME/test"
