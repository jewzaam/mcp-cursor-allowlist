"""
Database integration for accessing Cursor IDE allowlist data.

Handles SQLite database connections and queries to extract allowlist information.
"""

import json
import logging
import sqlite3
from pathlib import Path
from typing import Any

from .config import expand_path, load_config

logger = logging.getLogger(__name__)


class CursorDatabaseError(Exception):
    """Exception raised when database operations fail."""

    pass


def get_allowlist_from_database() -> list[str]:
    """
    Get the current allowlist from Cursor IDE database.

    Returns:
        list[str]: List of allowlisted commands

    Raises:
        CursorDatabaseError: When database access fails or data is invalid
    """
    config = load_config()

    # Expand path variables
    db_path = expand_path(config["database_path"])
    table = config["database_table"]
    key = config["database_key"]
    field = config["allowlist_field"]

    logger.debug("Connecting to database: %s", db_path)

    # Check if database file exists
    if not Path(db_path).exists():
        raise CursorDatabaseError(f"Cursor database not found at: {db_path}")

    try:
        # Connect to SQLite database
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()

            # Query for the allowlist data
            query = f"""
            SELECT json_extract(value, '$.{field}')
            FROM {table}
            WHERE key = ?
            """

            logger.debug("Executing query: %s", query)
            cursor.execute(query, (key,))

            result = cursor.fetchone()

            if result is None or result[0] is None:
                logger.warning("No allowlist data found in database")
                return []

            # Parse the JSON array
            allowlist_json = result[0]

            if allowlist_json == "null" or allowlist_json is None:
                logger.info("Allowlist is null/empty in database")
                return []

            try:
                allowlist = json.loads(allowlist_json)

                if not isinstance(allowlist, list):
                    logger.warning("Allowlist data is not a list: %s", type(allowlist))
                    return []

                # Ensure all items are strings
                string_allowlist = []
                for item in allowlist:
                    if isinstance(item, str):
                        string_allowlist.append(item)
                    else:
                        logger.warning("Non-string item in allowlist: %s", item)
                        string_allowlist.append(str(item))

                logger.info("Successfully loaded %d commands from allowlist", len(string_allowlist))
                return string_allowlist

            except json.JSONDecodeError as e:
                raise CursorDatabaseError(f"Invalid JSON in allowlist field: {e}") from e

    except sqlite3.Error as e:
        raise CursorDatabaseError(f"Database query failed: {e}") from e
    except Exception as e:
        raise CursorDatabaseError(f"Unexpected error accessing database: {e}") from e


def test_database_connection() -> dict[str, Any]:
    """
    Test database connection and return diagnostic information.

    Returns:
        dict: Diagnostic information about database access
    """
    config = load_config()
    db_path = expand_path(config["database_path"])

    diagnostics = {
        "config_loaded": True,
        "database_path": db_path,
        "database_exists": Path(db_path).exists(),
        "connection_successful": False,
        "table_exists": False,
        "key_exists": False,
        "allowlist_field_exists": False,
        "error": None,
    }

    try:
        if not diagnostics["database_exists"]:
            diagnostics["error"] = f"Database file not found: {db_path}"
            return diagnostics

        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            diagnostics["connection_successful"] = True

            # Check if table exists
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                (config["database_table"],),
            )
            if cursor.fetchone():
                diagnostics["table_exists"] = True

                # Check if key exists
                cursor.execute(
                    f"SELECT COUNT(*) FROM {config['database_table']} WHERE key=?",
                    (config["database_key"],),
                )
                if cursor.fetchone()[0] > 0:
                    diagnostics["key_exists"] = True

                    # Check if allowlist field exists
                    cursor.execute(
                        f"""
                        SELECT json_extract(value, '$.{config["allowlist_field"]}')
                        FROM {config["database_table"]}
                        WHERE key=?
                    """,
                        (config["database_key"],),
                    )
                    result = cursor.fetchone()
                    if result and result[0] is not None:
                        diagnostics["allowlist_field_exists"] = True

    except Exception as e:
        diagnostics["error"] = str(e)

    return diagnostics
