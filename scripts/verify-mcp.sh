#!/usr/bin/env bash
set -euo pipefail

: "${RAGFLOW_API_KEY:?Set RAGFLOW_API_KEY to a test service-account key}"
MCP_URL="${RAGFLOW_MCP_URL:-http://localhost:9380/api/v1/mcp}"
QUESTION="${RAGFLOW_TEST_QUESTION:-水产养殖}"
AUTH_HEADER="Authorization: Bearer ${RAGFLOW_API_KEY}"
ACCEPT_HEADER="Accept: application/json, text/event-stream"

request() {
  local payload="$1"
  curl -fsS "$MCP_URL" \
    -H "$AUTH_HEADER" \
    -H "$ACCEPT_HEADER" \
    -H "Content-Type: application/json" \
    -d "$payload"
}

parse_response() {
  python3 -c 'import json,sys; raw=sys.stdin.read(); lines=[line[5:].strip() for line in raw.splitlines() if line.startswith("data:")]; print(lines[-1] if lines else raw)'
}

initialized=$(request '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"aqua-verify","version":"2"}}}' | parse_response)
python3 -c 'import json,sys; body=json.load(sys.stdin); assert body["result"]["serverInfo"]["name"] == "ragflow-mcp-server"; print("MCP initialize: OK")' <<<"$initialized"

listed=$(request '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' | parse_response)
python3 -c 'import json,sys; body=json.load(sys.stdin); names={tool["name"] for tool in body["result"]["tools"]}; assert "ragflow_retrieval" in names; print("MCP tools:", ", ".join(sorted(names)))' <<<"$listed"

payload=$(QUESTION="$QUESTION" python3 -c 'import json,os; print(json.dumps({"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"ragflow_retrieval","arguments":{"question":os.environ["QUESTION"]}}}, ensure_ascii=False))')
retrieved=$(request "$payload" | parse_response)
python3 -c 'import json,sys; body=json.load(sys.stdin); assert "result" in body, body; text=body["result"]["content"][0]["text"]; result=json.loads(text); print("Retrieval: OK; chunks:", len(result.get("chunks", [])))' <<<"$retrieved"
