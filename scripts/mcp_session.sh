#!/usr/bin/env bash
set -e

URL="${MCP_URL:-http://127.0.0.1:8000/mcp}"
DO_INIT="${MCP_INIT:-1}"

echo "Creating MCP session..."

SID=$(curl -s -i \
  -H "Accept: text/event-stream" \
  "$URL" | grep -i mcp-session-id | awk '{print $2}' | tr -d '\r')

if [ -z "$SID" ]; then
  echo "Failed to obtain MCP session ID"
  exit 1
fi

export MCP_SESSION_ID="$SID"
export MCP_URL="$URL"

if [ "$DO_INIT" = "1" ]; then
  echo "Initializing MCP session..."

  curl -s \
    -H "Content-Type: application/json" \
    -H "Accept: application/json, text/event-stream" \
    -H "Mcp-Session-Id: $MCP_SESSION_ID" \
    -d '{
      "jsonrpc":"2.0",
      "id": 1,
      "method":"initialize",
      "params":{
        "protocolVersion":"2024-11-05",
        "capabilities":{},
        "clientInfo":{"name":"dev-shell","version":"0.1"}
      }
    }' \
    "$MCP_URL" > /dev/null

  curl -s \
    -H "Content-Type: application/json" \
    -H "Accept: application/json, text/event-stream" \
    -H "Mcp-Session-Id: $MCP_SESSION_ID" \
    -d '{
      "jsonrpc":"2.0",
      "method":"notifications/initialized"
    }' \
    "$MCP_URL" > /dev/null
fi

echo "MCP session ready"
echo "MCP_URL=$MCP_URL"
echo "MCP_SESSION_ID=$MCP_SESSION_ID"