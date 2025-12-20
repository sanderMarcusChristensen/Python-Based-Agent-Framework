import logging
from src.common.config import WORKSPACE_DIR, mcp, app
from src.mcp.tools import register_tools

logging.basicConfig(level=logging.INFO)

register_tools(mcp, WORKSPACE_DIR)