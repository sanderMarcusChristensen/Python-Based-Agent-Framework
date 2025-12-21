# tests/test_mcp_tools.py
import os
import json
import logging
import requests
import pytest

MCP_URL = os.getenv("MCP_URL", "http://127.0.0.1:8000/mcp")

# IMPORTANT: dette er stier RELATIVE til workspace
THEME_ROOT = os.getenv("TEST_THEME_ROOT", "fixtures/shopify_themes/momkind/theme")
THEME_FILE = os.getenv("TEST_THEME_FILE", f"{THEME_ROOT}/layout/theme.liquid")

logger = logging.getLogger("mcp-tests")


def _headers(sid: str) -> dict:
    return {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Mcp-Session-Id": sid,
    }


def _pretty_json(obj) -> str:
    try:
        return json.dumps(obj, indent=2, ensure_ascii=False)
    except Exception:
        return str(obj)


def _call(sid: str, tool: str, arguments: dict, req_id: int) -> dict:
    logger.info("CALL tool=%s args=%s", tool, _pretty_json(arguments))

    payload = {
        "jsonrpc": "2.0",
        "id": req_id,
        "method": "tools/call",
        "params": {"name": tool, "arguments": arguments},
    }

    try:
        r = requests.post(MCP_URL, headers=_headers(sid), json=payload, timeout=30)
    except Exception as e:
        logger.exception("REQUEST FAILED tool=%s error=%r", tool, e)
        raise

    if r.status_code >= 400:
        logger.error("HTTP ERROR tool=%s status=%s body=%s", tool, r.status_code, r.text)
        r.raise_for_status()

    data = r.json()

    if "result" not in data:
        logger.error("BAD RESPONSE tool=%s json=%s", tool, _pretty_json(data))
        assert "result" in data, data

    if data["result"].get("isError") is True:
        logger.error("TOOL ERROR tool=%s result=%s", tool, _pretty_json(data))
        assert data["result"].get("isError") is False, data

    logger.info("OK tool=%s", tool)
    return data


def _tool_text(result: dict) -> str:
    content = result["result"]["content"]
    assert content and content[0]["type"] == "text"
    return content[0]["text"]


@pytest.fixture(scope="session", autouse=True)
def _configure_logging():
    # Vis logs ved failures, eller kør pytest med: -s / --log-cli-level=INFO
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")


@pytest.fixture(scope="session")
def mcp_session_id() -> str:
    logger.info("Creating MCP session (GET %s)", MCP_URL)
    r = requests.get(MCP_URL, headers={"Accept": "text/event-stream"}, timeout=30)
    sid = r.headers.get("mcp-session-id")
    assert sid, "Failed to obtain MCP session id"
    logger.info("Session created sid=%s", sid)

    logger.info("Initializing MCP session...")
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

    r = requests.post(
        MCP_URL,
        headers=_headers(sid),
        json={"jsonrpc": "2.0", "method": "notifications/initialized"},
        timeout=30,
    )
    assert r.status_code in (200, 202)

    logger.info("MCP session ready")
    return sid


def test_tools_list(mcp_session_id):
    logger.info("LIST tools")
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
    logger.info("TOOLS: %s", ", ".join(sorted(tool_names)))

    expected = {
        "echo",
        "inspect_workspace_tree",
        "read_workspace_file_excerpt",
        "get_file_metadata",
        "read_workspace_file_chunks",
        "search_workspace_text",
        "find_workspace_paths",
        "list_repo_context",
    }
    assert expected.issubset(tool_names), tool_names


def test_echo(mcp_session_id):
    data = _call(mcp_session_id, "echo", {"message": "hello"}, req_id=3)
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
            "relative_path": THEME_FILE,
            "start_line": 1,
            "end_line": 5,
        },
        req_id=5,
    )
    payload = json.loads(_tool_text(data))
    assert "text" in payload
    assert payload["total_lines_returned"] > 0


def test_get_file_metadata(mcp_session_id):
    data = _call(
        mcp_session_id,
        "get_file_metadata",
        {"relative_path": THEME_FILE},
        req_id=6,
    )
    payload = json.loads(_tool_text(data))
    assert payload["path"].endswith("theme.liquid")
    assert payload["size_bytes"] > 0
    assert "modified_iso" in payload
    assert "is_binary" in payload


def test_read_workspace_file_chunks(mcp_session_id):
    data = _call(
        mcp_session_id,
        "read_workspace_file_chunks",
        {
            "relative_path": THEME_FILE,
            "chunk_index": 0,
            "chunk_size_bytes": 2000,
        },
        req_id=7,
    )
    payload = json.loads(_tool_text(data))
    assert payload["chunk_index"] == 0
    assert payload["file_size_bytes"] > 0
    assert isinstance(payload["text"], str)


def test_search_workspace_text(mcp_session_id):
    data = _call(
        mcp_session_id,
        "search_workspace_text",
        {
            "query": "content_for_header",
            "relative_dir": THEME_ROOT,
            "file_glob": "**/*.liquid",
            "max_results": 5,
            "context_lines": 1,
        },
        req_id=8,
    )
    payload = json.loads(_tool_text(data))
    assert "results" in payload
    assert isinstance(payload["results"], list)


def test_find_workspace_paths(mcp_session_id):
    data = _call(
        mcp_session_id,
        "find_workspace_paths",
        {
            "relative_dir": THEME_ROOT,
            "file_glob": "**/*.liquid",
            "max_results": 10,
            "include_dirs": False,
        },
        req_id=9,
    )
    payload = json.loads(_tool_text(data))
    assert "paths" in payload
    assert isinstance(payload["paths"], list)


def test_list_repo_context(mcp_session_id):
    data = _call(
        mcp_session_id,
        "list_repo_context",
        {
            "relative_dir": THEME_ROOT,
            "max_examples": 5,
        },
        req_id=10,
    )
    payload = json.loads(_tool_text(data))
    assert payload["type"] == "shopify_theme_context"
    assert "important_files" in payload
    assert "entrypoints" in payload
    assert "folder_counts" in payload
    assert "folder_samples" in payload
    assert isinstance(payload["entrypoints"], list)