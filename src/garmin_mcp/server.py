"""Garmin Connect MCP Server - Main entry point."""

import logging
import sys

from mcp.server.fastmcp import FastMCP

# CRITICAL: Never print to stdout in STDIO MCP servers
logging.basicConfig(stream=sys.stderr, level=logging.INFO)

mcp = FastMCP("garmin-connect")

# Import tool modules to register them with the MCP server
from garmin_mcp.tools import (  # noqa: E402, F401
    activities,
    body,
    devices,
    export,
    fitness,
    health,
)


def main():
    """Run the MCP server using STDIO transport."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
