import os
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

ROOT_DIR = Path(__file__).resolve().parents[2]
WORKSPACE_DIR = ROOT_DIR / "workspace"
WORKSPACE_DIR.mkdir(exist_ok=True)

PUBLIC_HOST = os.getenv("PUBLIC_HOST", "").strip()


def make_transport_security() -> TransportSecuritySettings:
    allowed_hosts = ["localhost", "localhost:*", "127.0.0.1", "127.0.0.1:*"]
    allowed_origins = ["http://localhost", "http://127.0.0.1"]

    if PUBLIC_HOST:
        allowed_hosts = [PUBLIC_HOST, f"{PUBLIC_HOST}:*"] + allowed_hosts
        allowed_origins = [f"https://{PUBLIC_HOST}"] + allowed_origins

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

try:
    app = mcp.streamable_http_app()
except AttributeError:
    app = mcp.http_app()