import logging

from mcp.server.fastmcp import FastMCP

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
