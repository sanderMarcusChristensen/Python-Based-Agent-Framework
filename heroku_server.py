import logging
import os
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

logging.basicConfig(level=logging.INFO)

ROOT_DIR = Path(__file__).parent
WORKSPACE_DIR = ROOT_DIR / "workspace"
WORKSPACE_DIR.mkdir(exist_ok=True)

# Sæt denne på Heroku (Config Vars) til din web URL (uden trailing slash)
# fx: https://ai-support-poc-65ef99ec9eb3.herokuapp.com
PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "").rstrip("/")


def make_transport_security() -> TransportSecuritySettings:
    """
    MCP's Host/origin beskyttelse.
    - Hvis PUBLIC_BASE_URL er sat, whitelister vi den specifikt.
    - Ellers falder vi tilbage til generelle heroku/local patterns.
    """
    allowed_hosts = [
        "*.herokuapp.com:*",
        "localhost:*",
        "127.0.0.1:*",
    ]
    allowed_origins = [
        "https://*.herokuapp.com",
        "http://localhost:*",
        "http://127.0.0.1:*",
    ]

    if PUBLIC_BASE_URL:
        # host-delen + port wildcard
        host = PUBLIC_BASE_URL.replace("https://", "").replace("http://", "")
        allowed_hosts.insert(0, f"{host}:*")
        allowed_origins.insert(0, PUBLIC_BASE_URL)

    return TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=allowed_hosts,
        allowed_origins=allowed_origins,
    )


mcp = FastMCP(
    "dtails-support-mcp",
    json_response=True,
    transport_security=make_transport_security(),
)

# -----------------------------
# Tools
# -----------------------------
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
        {"name": item.name, "size_bytes": item.stat().st_size, "is_dir": item.is_dir()}
        for item in target.iterdir()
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

# -----------------------------
# ASGI app (til Procfile/uvicorn)
# -----------------------------
try:
    app = mcp.streamable_http_app()
except AttributeError:
    app = mcp.http_app()