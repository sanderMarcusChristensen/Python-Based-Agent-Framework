import logging
from pathlib import Path

from mcp.server.fastmcp import FastMCP

# Root folder = der hvor denne fil ligger
ROOT_DIR = Path(__file__).parent

# Workspace-mappe til filer, som MCP må se
WORKSPACE_DIR = ROOT_DIR / "workspace"
WORKSPACE_DIR.mkdir(exist_ok=True)

# Navnet er det, AgentKit/clients vil se
mcp = FastMCP("dtails-support-mcp", json_response=True)

logging.basicConfig(level=logging.INFO)


@mcp.tool()
def ping(message: str = "") -> str:
    logging.info(f"[ping] called with message={message!r}")
    return f"pong: {message}" if message else "pong"


@mcp.tool()
def list_workspace_files(relative_dir: str = "") -> list[dict]:
    logging.info(f"[list_workspace_files] relative_dir={relative_dir!r}")

    target = (WORKSPACE_DIR / relative_dir).resolve()

    # Sikkerhed: ingen adgang udenfor workspace/
    try:
        target.relative_to(WORKSPACE_DIR)
    except ValueError:
        raise ValueError("Access outside of workspace directory is not allowed.")

    if not target.exists():
        raise FileNotFoundError(f"Directory not found: {relative_dir}")

    if not target.is_dir():
        raise NotADirectoryError(f"Not a directory: {relative_dir}")

    results: list[dict] = []
    for item in target.iterdir():
        results.append(
            {
                "name": item.name,
                "size_bytes": item.stat().st_size,
                "is_dir": item.is_dir(),
            }
        )

    return results


@mcp.tool()
def read_workspace_file(relative_path: str) -> str:
    logging.info(f"[read_workspace_file] relative_path={relative_path!r}")

    requested_path = (WORKSPACE_DIR / relative_path).resolve()

    # Sikkerhed: stadig inde i WORKSPACE_DIR?
    try:
        requested_path.relative_to(WORKSPACE_DIR)
    except ValueError:
        raise ValueError("Access outside of workspace directory is not allowed.")

    if not requested_path.exists():
        raise FileNotFoundError(f"File not found: {relative_path}")

    if requested_path.is_dir():
        raise IsADirectoryError(f"Path is a directory, not a file: {relative_path}")

    return requested_path.read_text(encoding="utf-8")

try:
    # Nogle MCP/FastMCP versioner har denne:
    app = mcp.streamable_http_app()
except AttributeError:
    # Fallback hvis din version bruger et andet navn:
    app = mcp.http_app()