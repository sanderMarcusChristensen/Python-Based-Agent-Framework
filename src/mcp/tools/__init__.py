# src/mcp/tools/__init__.py
import os
from pathlib import Path

from .test_tools import register_debug_tools
from .fs_tree_tools import register_fs_tree_tools
from .file_read_tools import register_file_read_tools
from .search_tools import register_search_tools
from .shopify_tools import register_shopify_tools

from src.mcp.db_tools import register_db_toolpack


def _env_bool(name: str, default: bool) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


def register_tools(mcp, workspace_dir: Path) -> None:
    enable_db = _env_bool("ENABLE_DB_TOOLS", True)
    enable_fs = _env_bool("ENABLE_FS_TOOLS", True)
    enable_debug = _env_bool("ENABLE_DEBUG_TOOLS", True)

    if enable_debug:
        register_debug_tools(mcp, workspace_dir)

    if enable_fs:
        register_fs_tree_tools(mcp, workspace_dir)
        register_file_read_tools(mcp, workspace_dir)
        register_search_tools(mcp, workspace_dir)
        register_shopify_tools(mcp, workspace_dir)

    if enable_db:
        register_db_toolpack(mcp, workspace_dir)