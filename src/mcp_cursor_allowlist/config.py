"""
Configuration management for MCP Cursor Allowlist.

Handles loading configuration from platform-specific locations.
"""

import json
import logging
import os
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


def get_config_path() -> Path:
    """Get the platform-specific configuration file path."""
    home = Path.home()

    # Platform-specific paths following same pattern as scripts/update_cursor_config.py
    possible_paths = [
        home / ".cursor" / "mcp-cursor-allowlist-config.json",  # Linux/macOS
        home
        / "Library"
        / "Application Support"
        / "Cursor"
        / "User"
        / "mcp-cursor-allowlist-config.json",  # macOS
        home
        / "AppData"
        / "Roaming"
        / "Cursor"
        / "User"
        / "mcp-cursor-allowlist-config.json",  # Windows
    ]

    # Return first existing path, or first path as default
    for path in possible_paths:
        if path.exists():
            return path

    # Default to the first option (Linux/macOS style)
    return possible_paths[0]


def get_default_config() -> dict[str, Any]:
    """Get the default configuration values."""
    home = Path.home()

    return {
        "database_path": str(
            home / ".config" / "Cursor" / "User" / "globalStorage" / "state.vscdb"
        ),
        "database_table": "ItemTable",
        "database_key": "src.vs.platform.reactivestorage.browser.reactiveStorageServiceImpl.persistentStorage.applicationUser",
        "allowlist_field": "composerState.yoloCommandAllowlist",
    }


def load_config() -> dict[str, Any]:
    """
    Load configuration from file, creating default if not exists.

    Returns:
        dict: Configuration dictionary with database parameters

    Raises:
        OSError: If config file cannot be read or created
        json.JSONDecodeError: If config file contains invalid JSON
    """
    config_path = get_config_path()

    try:
        if config_path.exists():
            logger.debug("Loading config from: %s", config_path)
            with open(config_path, encoding="utf-8") as f:
                config = json.load(f)
            if not isinstance(config, dict):
                raise ValueError(f"config must be a JSON object, got {type(config).__name__}")

            # Validate required keys
            default_config = get_default_config()
            for key in default_config:
                if key not in config:
                    logger.warning("Missing config key '%s', using default", key)
                    config[key] = default_config[key]

            return config

        else:
            logger.info("Config file not found, creating default at: %s", config_path)
            config = get_default_config()

            # Create directory if it doesn't exist
            config_path.parent.mkdir(parents=True, exist_ok=True)

            # Write default config
            with open(config_path, "w") as f:
                json.dump(config, f, indent=2)

            logger.info("Created default config file")
            return config

    except (OSError, ValueError) as e:
        logger.error("Failed to load config from %s: %s", config_path, e)
        logger.info("Using default configuration in memory")
        return get_default_config()


def expand_path(path_str: str) -> str:
    """Expand user home directory and environment variables in path."""
    return os.path.expanduser(os.path.expandvars(path_str))
