# AI Support MCP (ai-support-poc)

This repository contains a Model Context Protocol (MCP) server that allows AI
agents (for example OpenAI AgentKit) to safely explore and analyze code and
Shopify themes inside a controlled workspace.

The project supports:
- Local development via STDIO
- HTTP / Streamable HTTP (Heroku, AgentKit)
- One shared set of tools across all environments


## What does this MCP server do?

The MCP server exposes tools that allow AI agents to:

- Explore folders and files inside a workspace
- Read files fully or partially
- Search across code and theme files
- Validate and debug tool calls

All file access is strictly sandboxed to the `workspace/` and `workspace/fixtures` directory.
- `workspace/` = Exsampel from shopify and github (not on git)
- `workspace/fixtures` = Fake shopify data on heruko for testing 


## Architecture rationale

- **Single source of truth for tools**  
  All MCP tools are defined once and reused across local, AgentKit, and Heroku environments, preventing behavioral drift and duplicated logic.

- **Strict separation of concerns**  
  Transport (HTTP / STDIO), tool logic, and configuration are clearly separated, making the system easier to reason about, test, and secure.

- **Workspace-based safety model**  
  All file and repository access is constrained to the `workspace/` directory, enabling safe analysis of customer data without exposing the host filesystem.

- **Environment-agnostic execution**  
  The same MCP server and tools run unchanged in local development, automated tests, and production on Heroku.

- **Extensible by design**  
  New tools can be added by implementing a new tool module—no changes to server wiring or deployment setup are required.

## Project structure

```text
.
├── Procfile                     # Heroku process definition (entrypoint i prod)
├── README.md                    # Projektbeskrivelse, setup og usage
├── mcp.json                     # MCP server metadata og deklarerede capabilities
├── requirements.txt             # Python dependencies
│
├── agents
│   └── run_agent.py             # AgentKit runner (lokal udvikling / test)
│
├── docs
│   ├── dataflow.drawio          # Overordnet dataflow mellem agent, MCP og tools
│   ├── domain_expansion.drawio  # Udvidelse af domæner (GitHub, Shopify, DB)
│   └── use_case.drawio          # Use case-diagrammer for support-scenarier
│
├── scripts
│   ├── mcp_session.sh           # Helper script til MCP session-håndtering
│   └── seed_documents.py        # Seeder testdata/dokumenter til databasen
│
├── src
│   │
│   ├── api
│   │   ├── heroku_server.py     # HTTP MCP server (production – Heroku)
│   │   └── openai_server.py     # HTTP MCP server (lokal / AgentKit)
│   │
│   ├── common
│   │   └── config.py            # Fælles konfiguration (paths, limits, flags)
│   │
│   └── mcp
│       ├── server.py            # MCP core: routing, protocol og tool-registrering
│       │
│       ├── db_tools             # MCP-tools rettet mod databaseadgang
│       │   ├── _db.py           # Database connection og low-level helpers
│       │   ├── db_info_tools.py # Metadata om databasen (accounts, sources)
│       │   ├── db_list_tools.py # Listeværktøjer (repos, filer, accounts)
│       │   ├── db_read_tools.py # Læsning af dokumenter og filer
│       │   └── db_search_tools.py # Søgning i indekseret indhold
│       │
│       └── tools
│           ├── _common.py       # Fælles hjælpefunktioner til MCP-tools
│           ├── file_read_tools.py # Læsning af filer fra workspace
│           ├── fs_tree_tools.py   # Fil- og mappestruktur 
│           ├── search_tools.py    # Semantisk og tekstbaseret søgning
│           ├── shopify_tools.py   # Shopify-specifikke analyseværktøjer
│           ├── test_mcp_tools.py  # Testværktøjer til MCP-laget
│           └── test_tools.py      # Generelle test tools
│
└── workspace
    └── fixtures
        ├── github_code
        │   └── momkind_app       # Snapshot af GitHub repo (testdata)
        │
        └── shopify_themes
            └── momkind           # Shopify theme (fixtures til analyse, testdata)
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

