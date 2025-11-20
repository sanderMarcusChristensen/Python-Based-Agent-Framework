import logging
from pathlib import Path
from mcp.server.fastmcp import FastMCP

# Path to the folder where this server.py file lives
ROOT_DIR = Path(__file__).parent
WORKSPACE_DIR = ROOT_DIR / "workspace"

# Create an MCP server instance.
# The name "support-assistant" is how agents/UIs will identify this server.
mcp = FastMCP("support-assistant")


@mcp.tool()
def ping(message: str = "") -> str:
    """
    Simple ping tool.

    WHAT:
    - The agent (or MCP dev tools) can call this tool with an optional message.

    WHY:
    - It's a minimal "hello world" to test that:
      * the MCP server is running
      * tool calls work end-to-end over stdio.

    Behavior:
    - Logs the message.
    - Returns "pong" or "pong: <message>".
    """
    logging.info(f"Ping tool called with message: {message!r}")

    if message:
        return f"pong: {message}"
    return "pong"

@mcp.tool()
def list_files(relative_dir: str = "") -> list[dict]:
    """
    List files inside the workspace directory (optionally inside a subfolder).

    WHAT:
    - The agent (or MCP dev tools) can call this to explore the workspace.

    PARAMS:
    - relative_dir: optional subfolder inside workspace, e.g. "templates"

    RETURNS:
    - A list of dicts with:
      - name: file or folder name
      - size_bytes: file size in bytes
      - is_dir: whether it's a directory
    """
    logging.info(f"list_files called with relative_dir={relative_dir!r}")

    from pathlib import Path

    # Resolve the target directory
    target = (WORKSPACE_DIR / relative_dir).resolve()

    # Safety: don't allow escaping workspace/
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
def read_file(relative_path: str) -> str:
    """
    Read a text file from the workspace directory.

    WHAT:
    - The agent (or MCP dev tools) can call this tool with a *relative* path,
      e.g. "example.txt" or "subfolder/file.txt".

    WHY:
    - This is a tiny step towards letting the AI read support-related files
      (code, docs, theme templates) from a controlled directory.

    SAFETY:
    - Only files *inside* the WORKSPACE_DIR are allowed.
    - Attempts to escape (e.g. "../../secret.txt") are blocked.
    """
    logging.info(f"read_file tool called with relative_path={relative_path!r}")

    # Build the full path: workspace / relative_path
    requested_path = (WORKSPACE_DIR / relative_path).resolve()

    # Ensure the resolved path is still inside WORKSPACE_DIR
    try:
        requested_path.relative_to(WORKSPACE_DIR)
    except ValueError:
        # This means someone tried to escape the workspace folder
        raise ValueError("Access outside of workspace directory is not allowed.")

    if not requested_path.exists():
        raise FileNotFoundError(f"File not found: {relative_path}")

    # Read file as UTF-8 text
    return requested_path.read_text(encoding="utf-8")

def main() -> None:
    """
    Entry point for the MCP server.

    WHAT:
    - Set up logging.
    - Start the MCP server using stdio transport.

    WHY STDIO:
    - MCP clients (like AI agents or the MCP dev tools) can launch this
      script as a subprocess and talk to it over stdin/stdout.
    - This is exactly how the official SDK examples run servers.
    """
    # Configure logging to show INFO and above.
    # By default logging outputs to stderr (not stdout),
    # which is important because MCP uses stdout for protocol messages.
    logging.basicConfig(level=logging.INFO)
    logging.info("Starting MCP server (stdio transport)...")

    # Start the server using stdio transport.
    # This makes the process:
    # - read JSON-RPC requests from stdin
    # - write JSON-RPC responses to stdout
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
