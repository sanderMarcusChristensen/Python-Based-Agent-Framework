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
        allowed_hosts = [PUBLIC_HOST, f"{PUBLIC_HOST}:*"] + allowed_hosts   # hvem må forbinde
        allowed_origins = [f"https://{PUBLIC_HOST}"] + allowed_origins  # hvem må kalde serveren fra en browser

    return TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=allowed_hosts,
        allowed_origins=allowed_origins,
    )

# Opretter MCP-serveren og giver den et navn
mcp = FastMCP(
    "dtails-support-mcp",   # Navn
    json_response=True,     # respons / request skal være Json format 
    transport_security=make_transport_security(),   #Sikkerhed 
)
# MCP’en pakkes ind som en web-applikation
try:
    app = mcp.streamable_http_app() # Prøv den nyeste version
except AttributeError:
    app = mcp.http_app() # Prøv den ældre version