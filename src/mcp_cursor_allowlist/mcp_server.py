"""
MCP Cursor Allowlist Server.

Simple MCP server to collect information about what tool calls are currently allowlisted in Cursor IDE.
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import Any

from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    TextContent,
    Tool,
)

from .cli_config import CLIConfigError, sync_allowlist_to_cli
from .database import CursorDatabaseError, get_allowlist_from_database

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create server instance
server = Server("mcp-cursor-allowlist")


def get_current_allowlist() -> dict[str, Any]:
    """
    Get the current allowlist state from Cursor IDE database.

    Returns:
        dict: Structured allowlist data with timestamp and metadata

    Raises:
        RuntimeError: When allowlist data is unavailable (system failure)

    Note:
        This function is stateless and ephemeral - no data is stored between calls.
        Empty allowlist (no commands) is a valid state, distinct from system failure.
        Reads directly from Cursor IDE's SQLite database.
    """
    try:
        # Get allowlist commands from actual Cursor IDE database
        allowlist_commands = get_allowlist_from_database()

        # Always generate fresh timestamp (stateless operation)
        current_timestamp = datetime.now().isoformat()

        # Structured response format
        return {
            "timestamp": current_timestamp,
            "source": "cursor_ide",
            "allowlist": allowlist_commands,
            "total_count": len(allowlist_commands),
            "note": "This is a point-in-time snapshot. Re-run periodically to refresh.",
        }

    except CursorDatabaseError as e:
        # Log the actual error for debugging
        logger.error("Failed to collect allowlist data from Cursor database: %s", str(e))

        # Raise a clear error to distinguish from empty allowlist
        raise RuntimeError(
            f"Unable to access Cursor IDE allowlist data: {e}. "
            "This indicates a system failure, not an empty allowlist."
        ) from e
    except Exception as e:
        # Log unexpected errors
        logger.error("Unexpected error collecting allowlist data: %s", str(e), exc_info=True)

        # Raise a clear error to distinguish from empty allowlist
        raise RuntimeError(
            "Unable to access Cursor IDE allowlist data due to unexpected error. "
            "This indicates a system failure, not an empty allowlist."
        ) from e


def get_current_allowlist_empty() -> dict[str, Any]:
    """
    Simulate getting an empty allowlist (for testing).

    This demonstrates the difference between empty allowlist and system failure.
    """
    return {
        "timestamp": datetime.now().isoformat(),
        "source": "cursor_ide",
        "allowlist": [],  # Empty list - valid state
        "total_count": 0,
        "note": "No commands currently allowlisted. This is a valid empty state.",
    }


def sync_allowlist_from_ui_to_cli(
    mode: str = "merge", create_backup: bool = True
) -> dict[str, Any]:
    """
    Sync the current allowlist from Cursor UI to CLI configuration.

    Args:
        mode: Sync mode - either "merge" (add to existing) or "reset" (replace existing).
            Defaults to "merge".
        create_backup: Whether to create a backup before modifying. Defaults to True.

    Returns:
        dict: Structured sync result with success status and metadata

    Note:
        All arguments are optional with sensible defaults.
    """
    try:
        # Get current allowlist from Cursor UI database
        allowlist_data = get_current_allowlist()
        allowlist = allowlist_data["allowlist"]

        if not allowlist:
            return {
                "success": False,
                "error": "No commands in current allowlist. Approve some commands in Cursor UI first.",
                "allowlist_count": 0,
            }

        # Sync to CLI config
        result = sync_allowlist_to_cli(allowlist, mode, create_backup)

        # Add source information
        result["source_timestamp"] = allowlist_data["timestamp"]
        result["source"] = "cursor_ui_database"

        return result

    except CursorDatabaseError as e:
        logger.error("Failed to read allowlist from database: %s", str(e))
        return {
            "success": False,
            "error": f"Failed to read Cursor UI allowlist: {e}",
        }
    except CLIConfigError as e:
        logger.error("Failed to update CLI config: %s", str(e))
        return {
            "success": False,
            "error": f"Failed to update CLI config: {e}",
        }
    except Exception as e:
        logger.error("Unexpected error syncing allowlist: %s", str(e), exc_info=True)
        return {
            "success": False,
            "error": f"Unexpected error during sync: {e}",
        }


@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    """List available tools for collecting Cursor allowlist information."""
    return [
        Tool(
            name="collect_allowlist_info",
            description="Collect current Cursor tool allowlist information at this point in time. This captures which AI tools are currently approved for automatic execution in Cursor IDE. Since allowlists change as you approve/deny tools during development, this should be run periodically to keep the allowlist data current.",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": [],
            },
        ),
        Tool(
            name="sync_allowlist_to_cli",
            description="Sync the current Cursor UI allowlist to the global Cursor CLI configuration (~/.cursor/cli-config.json). This makes approved commands available when using Cursor from the command line. Use 'merge' mode to add to existing CLI permissions, or 'reset' mode to replace them entirely with only the current UI allowlist.",
            inputSchema={
                "type": "object",
                "properties": {
                    "mode": {
                        "type": "string",
                        "enum": ["merge", "reset"],
                        "description": "Sync mode: 'merge' adds to existing CLI permissions, 'reset' replaces them with only the UI allowlist",
                        "default": "merge",
                    },
                    "create_backup": {
                        "type": "boolean",
                        "description": "Create a timestamped backup in /tmp/ before modifying (automatic system cleanup)",
                        "default": True,
                    },
                },
                "required": [],
            },
        ),
    ]


@server.call_tool()
async def handle_call_tool(name: str, arguments: dict[str, Any] | None) -> list[TextContent]:
    """Handle tool calls for allowlist collection."""
    logger.info("Handling tool call: %s with arguments: %s", name, arguments)

    if name == "collect_allowlist_info":
        result = get_current_allowlist()
        return [TextContent(type="text", text=json.dumps(result, indent=2))]

    if name == "sync_allowlist_to_cli":
        args = arguments or {}
        mode = args.get("mode", "merge")
        create_backup = args.get("create_backup", True)
        result = sync_allowlist_from_ui_to_cli(mode, create_backup)
        return [TextContent(type="text", text=json.dumps(result, indent=2))]

    error_msg = f"Unknown tool: {name}"
    raise ValueError(error_msg)


async def main() -> None:
    """Run the MCP server."""
    logger.info("Starting MCP Cursor Allowlist server...")

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="mcp-cursor-allowlist",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=type(
                        "NotificationOptions", (), {"tools_changed": False}
                    )(),
                    experimental_capabilities={},
                ),
            ),
        )


def main_sync() -> None:
    """Synchronous entry point for the MCP server."""
    asyncio.run(main())


if __name__ == "__main__":
    main_sync()
