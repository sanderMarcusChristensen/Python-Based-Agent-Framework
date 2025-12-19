import logging
from config import WORKSPACE_DIR, mcp, app  # app bruges af uvicorn

logging.basicConfig(level=logging.INFO)

@mcp.tool()
def ping(message: str = "") -> str:
    logging.info(f"[ping] called with message={message!r}")
    return f"pong: {message}" if message else "pong"


@mcp.tool()
def list_workspace_files(relative_dir: str = "") -> list[dict]:
    logging.info(f"[list_workspace_files] relative_dir={relative_dir!r}")

    target = (WORKSPACE_DIR / relative_dir).resolve()
    try:
        target.relative_to(WORKSPACE_DIR)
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

    requested_path = (WORKSPACE_DIR / relative_path).resolve()
    try:
        requested_path.relative_to(WORKSPACE_DIR)
    except ValueError:
        raise ValueError("Access outside of workspace directory is not allowed.")

    if not requested_path.exists():
        raise FileNotFoundError(f"File not found: {relative_path}")
    if requested_path.is_dir():
        raise IsADirectoryError(f"Path is a directory, not a file: {relative_path}")

    return requested_path.read_text(encoding="utf-8")