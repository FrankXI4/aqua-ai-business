import json
import os
import time

import httpx
import pytest

NGINX_URL = os.getenv("NGINX_URL", "http://nginx")
OPENWEBUI_URL = os.getenv("OPENWEBUI_URL", "http://openwebui:8080")
RAGFLOW_CONSOLE_URL = os.getenv("RAGFLOW_CONSOLE_URL", "http://ragflow-cpu")
RAGFLOW_MCP_URL = os.getenv("RAGFLOW_MCP_URL", "http://ragflow-cpu:9380/api/v1/mcp")
RAGFLOW_API_KEY = os.getenv("RAGFLOW_API_KEY", "")
ARCHIVE_URL = os.getenv("ARCHIVE_URL", "http://nginx/archive")


def wait_for_url(url: str, attempts: int = 90) -> httpx.Response:
    response = None
    for _ in range(attempts):
        try:
            response = httpx.get(url, timeout=5, follow_redirects=True)
            if response.status_code < 500:
                return response
        except httpx.HTTPError:
            pass
        time.sleep(2)
    return response


def mcp_post(payload: dict, api_key: str = "") -> httpx.Response:
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    return httpx.post(RAGFLOW_MCP_URL, headers=headers, json=payload, timeout=60)


def mcp_body(response: httpx.Response) -> dict:
    content_type = response.headers.get("content-type", "")
    if "text/event-stream" in content_type:
        data_lines = [line[5:].strip() for line in response.text.splitlines() if line.startswith("data:")]
        return json.loads(data_lines[-1])
    return response.json()


def test_portal_is_served():
    response = httpx.get(f"{NGINX_URL}/", timeout=20)
    assert response.status_code == 200
    assert "AquaAI" in response.text
    assert '<div id="root"></div>' in response.text


def test_openwebui_is_available():
    response = httpx.get(f"{OPENWEBUI_URL}/health", timeout=30)
    assert response.status_code == 200


def test_ragflow_console_is_available():
    response = wait_for_url(f"{RAGFLOW_CONSOLE_URL}/")
    assert response is not None
    assert response.status_code == 200


def test_mcp_rejects_missing_api_key():
    response = mcp_post({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "aqua-e2e", "version": "2"}},
    })
    assert response.status_code in {401, 403}


@pytest.mark.skipif(not RAGFLOW_API_KEY, reason="RAGFLOW_API_KEY is not configured")
def test_mcp_initialize_and_discover_native_tools():
    initialized = mcp_post({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "aqua-e2e", "version": "2"}},
    }, RAGFLOW_API_KEY)
    assert initialized.status_code == 200
    assert mcp_body(initialized)["result"]["serverInfo"]["name"] == "ragflow-mcp-server"

    listed = mcp_post({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}, RAGFLOW_API_KEY)
    assert listed.status_code == 200
    tools = {tool["name"] for tool in mcp_body(listed)["result"]["tools"]}
    assert "ragflow_retrieval" in tools
    assert "ragflow_list_datasets" in tools
    assert "ragflow_list_chats" in tools


def test_raw_archive_is_read_only_accessible():
    response = httpx.get(f"{ARCHIVE_URL}/", timeout=20)
    assert response.status_code == 200


def test_old_custom_business_payload_is_absent():
    response = httpx.get(f"{NGINX_URL}/api/v1/bootstrap", timeout=20)
    assert response.status_code == 200
    assert "businessGroup" not in response.text
    assert "developerAccess" not in response.text


def test_native_openwebui_api_requires_key():
    response = httpx.get(f"{NGINX_URL}/api/models", timeout=20)
    assert response.status_code == 401
