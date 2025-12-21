# AI Support MCP (ai-support-poc)

This repository contains a Model Context Protocol (MCP) server that allows AI
agents (for example OpenAI AgentKit) to safely explore and analyze code and
Shopify themes inside a controlled workspace.

The project supports:
- Local development via STDIO
- HTTP / Streamable HTTP (Heroku, AgentKit)
- One shared set of tools across all environments

---

## What does this MCP server do?

The MCP server exposes tools that allow AI agents to:

- Explore folders and files inside a workspace
- Read files fully or partially
- Search across code and theme files
- Validate and debug tool calls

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
```

## Installation
```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## MCP server locally (STDIO)
This mode is intended for development and MCP Inspector usage.
```
python3 -m src.mcp.server
```
## MCP HTTP server locally (same as Heroku)
This server configuration is identical to the production setup.
```
uvicorn src.api.heroku_server:app --port 8000
```
The MCP endpoint will be available at:
```
http://127.0.0.1:8000/mcp
```


## Deployment (Heroku)
Heroku uses the following Procfile entry:
```
web: uvicorn src.api.heroku_server:app --host 0.0.0.0 --port $PORT --workers 1
```
The server is compatible with:
	•	OpenAI AgentKit
	•	Streamable HTTP MCP clients

## Scripts (MCP session helper)
his project includes a helper script to simplify MCP testing during development.

scripts/mcp_session.sh

This script will:
	•	Create a new MCP session
	•	Initialize the session
	•	Export the following environment variables:
	•	MCP_SESSION_ID
	•	MCP_URL
```
chmod +x scripts/mcp_session.sh
source scripts/mcp_session.sh
```
After running the script, your shell will have:
```
echo $MCP_SESSION_ID
echo $MCP_URL
```

You can now call MCP tools directly without repeating initialization steps.

```
curl -s \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -H "Mcp-Session-Id: $MCP_SESSION_ID" \
  -d '{
    "jsonrpc":"2.0",
    "id": 1,
    "method":"tools/call",
    "params":{
      "name":"inspect_workspace_tree",
      "arguments":{
        "relative_dir":"",
        "max_depth":3
      }
    }
  }' \
  "$MCP_URL"
```

## Security
	•	All file access is restricted to the workspace/ directory
	•	Path traversal outside the workspace is blocked
	•	HTTP transport uses explicit host and origin allow-lists


## Automated tool testing (pytest)

The project includes an automated test suite that validates all MCP tools end-to-end.
#### Test file
```
tests/test_mcp_tools.py
```
What the tests verify:
	•	MCP session creation works
	•	initialize and notifications/initialized flow works
	•	tools/list exposes all expected tools
	•	Each tool can be called successfully
	•	Tool responses have valid structure and content

#### Running tests locally
1. Start the MCP HTTP server in one terminal:
```
uvicorn src.api.heroku_server:app --port 8000
```
2. Then run tests in another terminal:
```
pytest -q
```
3. Expected output:
" {amount} passed in X.XXs"

## Architecture rationale
	•	One shared tool definition to avoid drift between environments
	•	Clear separation between transport, tools, and configuration
	•	Easy to extend with new tools without changing server wiring

