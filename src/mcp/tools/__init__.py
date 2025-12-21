# src/mcp/tools/__init__.py
from pathlib import Path

from .test_tools import register_debug_tools
from .fs_tree_tools import register_fs_tree_tools
from .file_read_tools import register_file_read_tools
from .search_tools import register_search_tools
from .shopify_tools import register_shopify_tools


def register_tools(mcp, workspace_dir: Path) -> None:
    register_debug_tools(mcp, workspace_dir)
    register_fs_tree_tools(mcp, workspace_dir)
    register_file_read_tools(mcp, workspace_dir)
    register_search_tools(mcp, workspace_dir)
    register_shopify_tools(mcp, workspace_dir)