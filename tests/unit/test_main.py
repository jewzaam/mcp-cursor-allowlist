"""Unit tests for the main CLI functionality."""

import logging
from unittest.mock import MagicMock, patch

import pytest

from mcp_cursor_allowlist.main import main, setup_logging


class TestMainModule:
    """Tests for main CLI functionality."""

    def test_setup_logging_default_level(self):
        """Test setup_logging with default INFO level."""
        with patch("logging.basicConfig") as mock_basic_config:
            setup_logging()

            mock_basic_config.assert_called_once_with(
                level=logging.INFO,
                format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            )

    def test_setup_logging_custom_level(self):
        """Test setup_logging with custom level."""
        with patch("logging.basicConfig") as mock_basic_config:
            setup_logging("DEBUG")

            mock_basic_config.assert_called_once_with(
                level=logging.DEBUG,
                format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            )

    def test_main_with_no_args(self):
        """Test main function with no arguments."""
        with patch("logging.getLogger") as mock_get_logger:
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            result = main([])

            assert result == 0
            mock_logger.info.assert_any_call("Starting MCP Cursor Allowlist")
            mock_logger.info.assert_any_call(
                "✨ MCP server for collecting Cursor allowlist information"
            )

    def test_main_with_log_level_debug(self):
        """Test main function with debug log level."""
        with patch("logging.getLogger") as mock_get_logger:
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            result = main(["--log-level", "DEBUG"])

            assert result == 0
            mock_logger.info.assert_any_call("Starting MCP Cursor Allowlist")

    def test_main_with_log_level_error(self):
        """Test main function with error log level."""
        with patch("logging.getLogger") as mock_get_logger:
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            result = main(["--log-level", "ERROR"])

            assert result == 0

    def test_main_argument_parser_help(self):
        """Test that argument parser shows help correctly."""
        with pytest.raises(SystemExit) as exc_info:
            main(["--help"])

        # argparse exits with code 0 for help
        assert exc_info.value.code == 0

    def test_main_invalid_log_level(self):
        """Test main function with invalid log level."""
        with pytest.raises(SystemExit) as exc_info:
            main(["--log-level", "INVALID"])

        # argparse exits with code 2 for invalid arguments
        assert exc_info.value.code == 2
