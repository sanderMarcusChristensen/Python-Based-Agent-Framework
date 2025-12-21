# AI Support MCP (ai-support-poc)

This project is a Model Context Protocol (MCP) server that allows AI agents
(e.g. OpenAI AgentKit) to safely explore and analyze code and Shopify themes
inside a controlled workspace.

The server supports:
- Local development via STDIO
- HTTP / Streamable HTTP (Heroku, AgentKit)
- A single shared set of tools across all environments

---

## What does this MCP server do?

The MCP server exposes tools that allow AI agents to:

- Explore folders and files inside a workspace
- Read files (fully or partially)
- Search across code and theme files
- Debug tool calls

All file access is strictly sandboxed to the `workspace/` directory.

---

## Project structure

```text
src/
├── api/
│   ├── heroku_server.py      # HTTP server used in production (Heroku)
│   └── openai_server.py      # HTTP server for local / AgentKit usage
├── mcp/
│   ├── server.py             # STDIO server for local development
│   └── tools.py              # All MCP tools (single source of truth)
├── common/
│   └── config.py             # Shared config (workspace, security, app)
workspace/
├── github_code/              # GitHub repositories for analysis
└── shopify_themes/           # Shopify themes for support/debug

---

## Activate virtual environment (important)

This project uses a Python virtual environment.


## Installation
- python3 -m venv venv
- source venv/bin/activate
- pip install -r requirements.txt

--- 

## Run the MCP server locally (STDIO)

Used for development and MCP Inspector.

``` 
python -m src.mcp.server
```

Transport:
- STDIO

---

## Run the HTTP server locally (same as Heroku)

This is the same setup that runs in production.
``` 
uvicorn src.api.heroku_server:app –port 8000
```

The MCP endpoint will be available at:
- http://127.0.0.1:8000/mcp


## MCP tools

All tools are defined in one place:
- src/mcp/tools.py

These tools are shared between:
- Local STDIO server
- HTTP server
- Heroku deployment
- OpenAI AgentKit

### echo
Debug tool that returns the input message.
Useful to validate tool calls.

### list_workspace_files
Lists files and folders inside the workspace.

### read_workspace_file
Reads a text file from the workspace.

### read_workspace_file_range
Reads a specific line range from a file.
Useful for large files.

---

## Security

- All file access is restricted to the `workspace/` directory
- Path traversal outside the workspace is blocked
- HTTP server uses transport security settings for hosts and origins

---

## Deployment (Heroku)

Heroku uses the following entrypoint:

web: uvicorn src.api.heroku_server:app –host 0.0.0.0 –port $PORT –workers 1


The server is compatible with:
- OpenAI AgentKit
- Streamable HTTP MCP clients


## Architecture rationale

- One shared tool definition to avoid drift between environments
- Clear separation between transport, tools, and configuration
- Easy to extend with new tools without touching server wiring

