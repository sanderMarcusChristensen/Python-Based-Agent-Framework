import os
import logging
from pathlib import Path
from mcp.server.fastmcp import FastMCP

ROOT_DIR = Path(__file__).parent
WORKSPACE_DIR = ROOT_DIR / "workspace"
WORKSPACE_DIR.mkdir(exist_ok=True)

mcp = FastMCP("dtails-support-mcp", json_response=True)

@mcp.tool()
def ping(message: str = "") -> str:
    """
    Simple ping tool til at teste, at MCP-serveren virker.

    - Hvis du sender en message, får du 'pong: <message>' tilbage.
    - Ellers får du bare 'pong'.
    """
    logging.info(f"[ping] called with message={message!r}")
    return f"pong: {message}" if message else "pong"


@mcp.tool()
def list_workspace_files(relative_dir: str = "") -> list[dict]:
    """
    List filer i workspace-mappen (valgfrit i en undermappe).

    PARAMS:
    - relative_dir: fx "" (root), "templates", "kunde_x"

    RETURNS:
    - liste af dicts:
      - name: fil/mappernavn
      - size_bytes: filstørrelse i bytes (0 for mapper)
      - is_dir: True hvis det er en mappe
    """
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
    """
    Læs en tekstfil fra workspace-mappen.

    PARAMS:
    - relative_path: sti relativ til workspace, fx:
      - "example.txt"
      - "kunde_x/shopify_config.json"

    SIKKERHED:
    - Blokerer forsøg på at komme udenfor workspace (../ osv.)
    """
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



def main() -> None:
    logging.basicConfig(level=logging.INFO)

    port = int(os.environ.get("PORT", "8000"))
    host = "0.0.0.0"

    logging.info(f"Starting Dtails Support MCP on {host}:{port} at /mcp ...")

    # VIGTIGT: bind til host+port
    mcp.run(transport="streamable-http", host=host, port=port)

if __name__ == "__main__":
    main()