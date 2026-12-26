#!/usr/bin/env python3
# Generated-by: Cursor (claude-4-sonnet)
"""
Update Cursor IDE configuration for MCP server integration.

This script automatically configures Cursor to use your MCP server.
Based on the pattern from mcp-location-server.
"""

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict


def find_cursor_config_path() -> Path:
    """Find the Cursor configuration directory."""
    home = Path.home()

    # Common Cursor config locations
    possible_paths = [
        home / ".cursor" / "mcp.json",  # Linux/macOS
        home / "Library" / "Application Support" / "Cursor" / "User" / "mcp.json",  # macOS
        home / "AppData" / "Roaming" / "Cursor" / "User" / "mcp.json",  # Windows
    ]

    for path in possible_paths:
        if path.parent.exists():
            return path

    # Default to the first option if none exist
    return possible_paths[0]


def _preserve_unreadable(config_path: Path) -> None:
    """Copy an unreadable config to the system temp dir before it is replaced."""
    try:
        fd, name = tempfile.mkstemp(prefix="cursor-mcp.backup.", suffix=".json")
        os.close(fd)
        shutil.copyfile(config_path, name)
        print(f"   The existing file will be replaced; a copy was saved to {name}")
    except OSError as e:
        print(f"   The existing file will be replaced and could not be saved: {e}")


def update_cursor_config(python_path: str, project_path: str) -> None:
    """Update Cursor MCP configuration."""
    config_path = find_cursor_config_path()

    # Ensure the directory exists
    config_path.parent.mkdir(parents=True, exist_ok=True)

    # Load existing config or create new one
    config: Dict[str, Any] = {}
    if config_path.exists():
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            if not isinstance(config, dict):
                raise ValueError("top-level JSON value is not an object")
        except (ValueError, IOError) as e:
            print(f"Warning: Could not read existing config at {config_path}: {e}")
            _preserve_unreadable(config_path)
            config = {}

    # Ensure mcpServers section exists
    if "mcpServers" not in config:
        config["mcpServers"] = {}

    # Add or update the server configuration
    server_name = "mcp-cursor-allowlist"
    config["mcpServers"][server_name] = {
        "command": python_path,
        "args": ["-m", "mcp_cursor_allowlist.mcp_server"],
        "env": {
            "PYTHONPATH": project_path
        }
    }

    # Write the updated configuration
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
        print(f"✅ Updated Cursor configuration at {config_path}")
        print(f"📍 Added MCP server: {server_name}")
    except IOError as e:
        print(f"❌ Failed to write configuration: {e}")
        sys.exit(1)


def main() -> None:
    """Main function."""
    if len(sys.argv) != 3:
        print("Usage: python update_cursor_config.py <python_path> <project_path>")
        print("Example: python update_cursor_config.py /path/to/venv/bin/python /path/to/project")
        sys.exit(1)

    python_path = sys.argv[1]
    project_path = sys.argv[2]

    # Validate inputs
    if not os.path.exists(python_path):
        print(f"❌ Python path does not exist: {python_path}")
        sys.exit(1)

    if not os.path.exists(project_path):
        print(f"❌ Project path does not exist: {project_path}")
        sys.exit(1)

    print(f"🔧 Configuring Cursor MCP integration...")
    print(f"   Python: {python_path}")
    print(f"   Project: {project_path}")

    update_cursor_config(python_path, project_path)


if __name__ == "__main__":
    main()