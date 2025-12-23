from pathlib import Path

from .db_search_tools import register_db_search_tools
from .db_read_tools import register_db_read_tools
from .db_list_tools import register_db_list_tools
from .db_info_tools import register_db_info_tools



def register_db_toolpack(mcp, workspace_dir: Path) -> None:
    register_db_search_tools(mcp, workspace_dir)
    register_db_read_tools(mcp, workspace_dir)
    register_db_list_tools(mcp, workspace_dir)
    register_db_info_tools(mcp, workspace_dir)