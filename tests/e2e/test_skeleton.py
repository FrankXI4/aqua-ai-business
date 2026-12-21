import os

import httpx

NGINX_URL = os.getenv("NGINX_URL", "http://nginx")
USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://user-service:9100")
MOCK_URL = os.getenv("MOCK_URL", "http://mock:9000")
ARCHIVE_URL = os.getenv("ARCHIVE_URL", "http://nginx/archive")
TOKEN = os.getenv("AI_INTERNAL_SERVICE_TOKEN", "dev-internal-token")


def test_portal_is_served():
    response = httpx.get(f"{NGINX_URL}/", timeout=20)
    assert response.status_code == 200
    assert "AquaAI" in response.text


def test_bootstrap_through_nginx():
    response = httpx.get(f"{NGINX_URL}/api/v1/bootstrap", headers={"X-Aqua-User-Id": "user-business"}, timeout=20)
    assert response.status_code == 200
    assert response.json()["businessGroup"] == "business"


def test_developer_access_is_enforced():
    forbidden = httpx.get(f"{NGINX_URL}/api/v1/admin/bootstrap", headers={"X-Aqua-User-Id": "user-management"}, timeout=20)
    assert forbidden.status_code == 403
    allowed = httpx.get(f"{NGINX_URL}/api/v1/admin/bootstrap", headers={"X-Aqua-User-Id": "user-super"}, timeout=20)
    assert allowed.status_code == 200
    assert allowed.json()["developerAccess"] is True


def test_business_database_is_ready():
    response = httpx.get(f"{USER_SERVICE_URL}/internal/ready", timeout=20)
    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_identity_introspection():
    response = httpx.post(
        f"{USER_SERVICE_URL}/internal/v1/identity/introspect",
        headers={"Authorization": f"Bearer {TOKEN}"},
        json={"userId": "user-guest", "requestId": "req-e2e-guest"},
        timeout=20,
    )
    assert response.status_code == 200
    assert response.json()["businessGroup"] == "guest"


def test_mock_chat_still_works():
    response = httpx.post(
        f"{MOCK_URL}/v1/chat/completions",
        headers={"Authorization": f"Bearer {TOKEN}"},
        json={"model": "aquaculture-default", "messages": [{"role": "user", "content": "water quality"}]},
        timeout=20,
    )
    assert response.status_code == 200
    assert response.json()["aqua_citations"]


def test_openwebui_is_available():
    response = httpx.get(f"{NGINX_URL}/openwebui/health", timeout=30)
    assert response.status_code == 200


def test_raw_archive_file_is_read_only_accessible():
    response = httpx.get(f"{ARCHIVE_URL}/contract-sample.txt", timeout=20)
    assert response.status_code == 200
    assert response.text.strip() == "raw-archive-contract-sample"


def test_bootstrap_requires_identity():
    response = httpx.get(f"{NGINX_URL}/api/v1/bootstrap", timeout=20)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"


def test_identity_rejects_multiple_groups():
    response = httpx.post(
        f"{USER_SERVICE_URL}/internal/v1/identity/introspect",
        headers={"Authorization": f"Bearer {TOKEN}"},
        json={"userId": "user-multi-group", "requestId": "req-e2e-multi"},
        timeout=20,
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "IDENTITY_CONFIGURATION_INVALID"


def test_native_openwebui_api_requires_key():
    response = httpx.get(f"{NGINX_URL}/api/models", timeout=20)
    assert response.status_code == 401
