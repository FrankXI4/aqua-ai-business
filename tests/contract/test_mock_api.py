import os
from pathlib import Path

import httpx
import pytest
import yaml

BASE_URL = os.getenv("MOCK_BASE_URL", "http://localhost:9000")
TOKEN = os.getenv("AI_INTERNAL_SERVICE_TOKEN", "dev-internal-token")
AUTH = {"Authorization": f"Bearer {TOKEN}"}


@pytest.fixture(scope="module")
def client():
    with httpx.Client(base_url=BASE_URL, timeout=10) as client:
        yield client


def test_health(client):
    response = client.get("/internal/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.parametrize(
    ("user_id", "role", "group"),
    [
        ("user-super", "admin", "super"),
        ("user-management", "user", "management"),
        ("user-business", "user", "business"),
        ("user-guest", "user", "guest"),
    ],
)
def test_identity_roles(client, user_id, role, group):
    response = client.post(
        "/internal/v1/identity/introspect",
        headers=AUTH,
        json={"userId": user_id, "requestId": f"req-{user_id}"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["systemRole"] == role
    assert body["businessGroup"] == group
    assert body["active"] is True
    assert response.headers["X-Request-Id"] == f"req-{user_id}"


def test_identity_requires_service_token(client):
    response = client.post(
        "/internal/v1/identity/introspect",
        json={"userId": "user-business", "requestId": "req-unauthorized"},
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"


@pytest.mark.parametrize("user_id", ["user-pending", "user-disabled"])
def test_identity_rejects_inactive_users(client, user_id):
    response = client.post(
        "/internal/v1/identity/introspect",
        headers=AUTH,
        json={"userId": user_id, "requestId": "req-inactive"},
    )
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "ACCOUNT_DISABLED"


def test_identity_rejects_multiple_groups(client):
    response = client.post(
        "/internal/v1/identity/introspect",
        headers=AUTH,
        json={"userId": "user-multi-group", "requestId": "req-multi"},
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "IDENTITY_CONFIGURATION_INVALID"


def test_bootstrap(client):
    response = client.get("/api/v1/bootstrap", headers={"X-Aqua-User-Id": "user-business"})
    assert response.status_code == 200
    assert response.json()["businessGroup"] == "business"
    assert response.json()["developerAccess"] is False


def test_admin_bootstrap_requires_developer(client):
    forbidden = client.get("/api/v1/admin/bootstrap", headers={"X-Aqua-User-Id": "user-management"})
    assert forbidden.status_code == 403
    allowed = client.get("/api/v1/admin/bootstrap", headers={"X-Aqua-User-Id": "user-super"})
    assert allowed.status_code == 200
    assert allowed.json()["developerAccess"] is True
    assert len(allowed.json()["consoleLinks"]) == 3


def test_chat_completion_with_citations_and_correlation(client):
    response = client.post(
        "/v1/chat/completions",
        headers={**AUTH, "X-Request-Id": "req-chat-contract"},
        json={
            "model": "aquaculture-default",
            "messages": [{"role": "user", "content": "水质如何管理？"}],
            "user": "user-business",
            "openwebuiChatId": "chat-contract-1",
            "stream": False,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["choices"][0]["message"]["role"] == "assistant"
    assert body["aqua_citations"][0]["documentName"]
    assert body["usage"]["total_tokens"] == 28
    assert response.headers["X-Request-Id"] == "req-chat-contract"
    assert response.headers["X-OpenWebUI-User-Id"] == "user-business"
    assert response.headers["X-OpenWebUI-Chat-Id"] == "chat-contract-1"
    assert response.headers["X-Harness-Execution-Id"]


def test_chat_stream(client):
    with client.stream(
        "POST",
        "/v1/chat/completions",
        headers=AUTH,
        json={
            "model": "aquaculture-default",
            "messages": [{"role": "user", "content": "水质如何管理？"}],
            "stream": True,
        },
    ) as response:
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/event-stream")
        body = "".join(response.iter_text())
    assert "chat.completion.chunk" in body
    assert "aqua_citations" in body
    assert body.rstrip().endswith("data: [DONE]")


@pytest.mark.parametrize(
    "filename",
    ["identity-openapi.yaml", "user-business-openapi.yaml", "id-correlation.yaml", "errors.yaml"],
)
def test_contract_documents_parse(filename):
    path = Path("/docs/api") / filename
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(document, dict)
    assert document
