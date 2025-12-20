import logging
from pathlib import Path

def register_tools(mcp, workspace_dir: Path) -> None:
    """
    Register all MCP tools in one place so Heroku/OpenAI/stdio share the same tools.
    """

    @mcp.tool()
    def echo(message: str = "") -> str:
        """
        Debug tool: returns whatever you send (useful to validate tool calling).
        """
        logging.info(f"[echo] message={message!r}")
        return message

    @mcp.tool()
    def list_workspace_files(relative_dir: str = "") -> list[dict]:
        logging.info(f"[list_workspace_files] relative_dir={relative_dir!r}")

        target = (workspace_dir / relative_dir).resolve()
        try:
            target.relative_to(workspace_dir)
        except ValueError:
            raise ValueError("Access outside of workspace directory is not allowed.")

        if not target.exists():
            raise FileNotFoundError(f"Directory not found: {relative_dir}")
        if not target.is_dir():
            raise NotADirectoryError(f"Not a directory: {relative_dir}")

        return [
            {"name": p.name, "size_bytes": p.stat().st_size, "is_dir": p.is_dir()}
            for p in target.iterdir()
        ]

    @mcp.tool()
    def read_workspace_file(relative_path: str) -> str:
        logging.info(f"[read_workspace_file] relative_path={relative_path!r}")

        requested_path = (workspace_dir / relative_path).resolve()
        try:
            requested_path.relative_to(workspace_dir)
        except ValueError:
            raise ValueError("Access outside of workspace directory is not allowed.")

        if not requested_path.exists():
            raise FileNotFoundError(f"File not found: {relative_path}")
        if requested_path.is_dir():
            raise IsADirectoryError(f"Path is a directory, not a file: {relative_path}")

        return requested_path.read_text(encoding="utf-8")