# src/mcp/tools/test_tools.py
import logging
from pathlib import Path

def register_debug_tools(mcp, workspace_dir: Path) -> None:
    @mcp.tool()
    def echo(message: str = "") -> str:
        logging.info(f"[echo] message={message!r}")
        return message