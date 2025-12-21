# tests/test_mcp_tools.py
import os
import json
import requests
import pytest

MCP_URL = os.getenv("MCP_URL", "http://127.0.0.1:8000/mcp")


def _headers(sid: str) -> dict:
    return {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Mcp-Session-Id": sid,
    }


def _call(sid: str, tool: str, arguments: dict, req_id: int) -> dict:
    r = requests.post(
        MCP_URL,
        headers=_headers(sid),
        json={
            "jsonrpc": "2.0",
            "id": req_id,
            "method": "tools/call",
            "params": {"name": tool, "arguments": arguments},
        },
        timeout=30,
    )
    r.raise_for_status()
    data = r.json()
    assert "result" in data, data
    assert data["result"].get("isError") is False, data
    return data


def _tool_text(result: dict) -> str:
    # Your server returns tool output as text inside result.content[]
    content = result["result"]["content"]
    assert content and content[0]["type"] == "text"
    return content[0]["text"]


@pytest.fixture(scope="session")
def mcp_session_id() -> str:
    # 1) Create session
    r = requests.get(MCP_URL, headers={"Accept": "text/event-stream"}, timeout=30)
    sid = r.headers.get("mcp-session-id")
    assert sid, "Failed to obtain MCP session id"

    # 2) initialize
    r = requests.post(
        MCP_URL,
        headers=_headers(sid),
        json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "pytest", "version": "1.0"},
            },
        },
        timeout=30,
    )
    r.raise_for_status()

    # 3) notifications/initialized
    r = requests.post(
        MCP_URL,
        headers=_headers(sid),
        json={"jsonrpc": "2.0", "method": "notifications/initialized"},
        timeout=30,
    )
    assert r.status_code in (200, 202)

    return sid


def test_tools_list(mcp_session_id):
    r = requests.post(
        MCP_URL,
        headers=_headers(mcp_session_id),
        json={"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        timeout=30,
    )
    r.raise_for_status()
    data = r.json()

    assert "result" in data, data
    tool_names = {t["name"] for t in data["result"]["tools"]}

    expected = {
        "echo",
        "inspect_workspace_tree",
        "read_workspace_file_excerpt",
        "search_workspace_text",
        "find_workspace_paths",
    }
    assert expected.issubset(tool_names), tool_names


def test_echo(mcp_session_id):
    data = _call(mcp_session_id, "echo", {"message": "hello"}, req_id=3)
    # echo returns "hello" as plain text
    assert _tool_text(data) == "hello"


def test_inspect_workspace_tree(mcp_session_id):
    data = _call(mcp_session_id, "inspect_workspace_tree", {"max_depth": 1, "max_entries": 50}, req_id=4)
    payload = json.loads(_tool_text(data))
    assert "lines" in payload
    assert isinstance(payload["lines"], list)


def test_read_workspace_file_excerpt(mcp_session_id):
    data = _call(
        mcp_session_id,
        "read_workspace_file_excerpt",
        {
            "relative_path": "shopify_themes/momkind/theme/layout/theme.liquid",
            "start_line": 1,
            "end_line": 5,
        },
        req_id=5,
    )
    payload = json.loads(_tool_text(data))
    assert "text" in payload
    assert payload["total_lines_returned"] > 0


def test_search_workspace_text(mcp_session_id):
    data = _call(
        mcp_session_id,
        "search_workspace_text",
        {
            "query": "content_for_header",
            "relative_dir": "shopify_themes/momkind/theme",
            "file_glob": "**/*.liquid",
            "max_results": 5,
            "context_lines": 1,
        },
        req_id=6,
    )
    payload = json.loads(_tool_text(data))
    assert "results" in payload
    assert isinstance(payload["results"], list)


def test_find_workspace_paths(mcp_session_id):
    data = _call(
        mcp_session_id,
        "find_workspace_paths",
        {
            "relative_dir": "shopify_themes/momkind/theme",
            "file_glob": "**/*.liquid",
            "max_results": 10,
            "include_dirs": False,
        },
        req_id=7,
    )
    payload = json.loads(_tool_text(data))
    assert "paths" in payload
    assert isinstance(payload["paths"], list)