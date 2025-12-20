import logging
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from src.mcp.tools import register_tools

ROOT_DIR = Path(__file__).resolve().parents[2]
WORKSPACE_DIR = ROOT_DIR / "workspace"
WORKSPACE_DIR.mkdir(exist_ok=True)

mcp = FastMCP("dtails-support-mcp", json_response=True)

logging.basicConfig(level=logging.INFO)

# Registrér tools fra ét sted
register_tools(mcp, WORKSPACE_DIR)


def main() -> None:
    logging.info("Starting MCP server (streamable-http transport) on port 8000 at /mcp ...")
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()