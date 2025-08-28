"""
Main application module.

This is the main entry point for the MCP Cursor Allowlist application.
"""

import argparse
import logging
import sys


def setup_logging(level: str = "INFO") -> None:
    """Set up logging configuration."""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )


def main(args: list[str] | None = None) -> int:
    """Main application entry point."""
    parser = argparse.ArgumentParser(
        description="MCP Cursor Allowlist",
        epilog="MCP server for collecting Cursor tool call allowlist information.",
    )
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Set the logging level",
    )

    parsed_args = parser.parse_args(args)
    setup_logging(parsed_args.log_level)

    logger = logging.getLogger(__name__)
    logger.info("Starting MCP Cursor Allowlist")
    logger.info("✨ MCP server for collecting Cursor allowlist information")

    return 0


if __name__ == "__main__":
    sys.exit(main())
