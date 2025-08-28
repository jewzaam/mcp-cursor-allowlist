#!/usr/bin/env python3
# Generated-by: Cursor (claude-4-sonnet)
"""
MCP Client test script.

This script tests the MCP server functionality.
Based on patterns from mcp-location-server.
"""

import asyncio
import json
import sys
from typing import Any, Dict

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
#
#
async def test_mcp_server() -> None:
    """Test the MCP server functionality."""
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_cursor_allowlist.mcp_server"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the session
            await session.initialize()

            # List available tools
            tools = await session.list_tools()
            print("Available tools:")
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description}")

            # Test some allowlist tools
            if tools.tools:
                print("\n🧪 Testing collect_allowlist_info...")
                result = await session.call_tool(
                    "collect_allowlist_info",
                    arguments={"include_usage_stats": True}
                )
                print(f"Result: {result.content[0].text}")

                print("\n🧪 Testing list_common_tools...")
                result = await session.call_tool(
                    "list_common_tools",
                    arguments={"category": "file_operations"}
                )
                print(f"Result: {result.content[0].text}")

                print("\n🧪 Testing manage_allowlist (list)...")
                result = await session.call_tool(
                    "manage_allowlist",
                    arguments={"action": "list"}
                )
                print(f"Result: {result.content[0].text}")


async def main() -> None:
    """Main function."""
    try:
        await test_mcp_server()
        print("✅ MCP server test completed successfully")
    except Exception as e:
        print(f"❌ MCP server test failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())