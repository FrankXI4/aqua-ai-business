from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
AUTH = {"Authorization": "Bearer dev-internal-token"}


def test_bootstrap():
    response = client.get("/api/v1/bootstrap", headers={"X-Aqua-User-Id": "user-business"})
    assert response.status_code == 200
    assert response.json()["businessGroup"] == "business"
    assert response.json()["developerAccess"] is False


def test_admin_requires_super_admin():
    response = client.get("/api/v1/admin/bootstrap", headers={"X-Aqua-User-Id": "user-management"})
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "DEVELOPER_ACCESS_REQUIRED"


def test_admin_bootstrap():
    response = client.get("/api/v1/admin/bootstrap", headers={"X-Aqua-User-Id": "user-super"})
    assert response.status_code == 200
    assert len(response.json()["consoleLinks"]) == 3


def test_identity_introspection():
    response = client.post(
        "/internal/v1/identity/introspect",
        headers=AUTH,
        json={"userId": "user-guest", "requestId": "req-test-guest"},
    )
    assert response.status_code == 200
    assert response.json()["businessGroup"] == "guest"
    assert response.headers["X-Request-Id"] == "req-test-guest"


def test_identity_requires_token():
    response = client.post(
        "/internal/v1/identity/introspect",
        json={"userId": "user-guest", "requestId": "req-unauthorized"},
    )
    assert response.status_code == 401


def test_identity_rejects_pending_user():
    response = client.post(
        "/internal/v1/identity/introspect",
        headers=AUTH,
        json={"userId": "user-pending", "requestId": "req-pending"},
    )
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "ACCOUNT_DISABLED"


def test_readiness():
    response = client.get("/internal/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_bootstrap_requires_identity():
    response = client.get("/api/v1/bootstrap")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"


def test_identity_rejects_unknown_user():
    response = client.post(
        "/internal/v1/identity/introspect",
        headers=AUTH,
        json={"userId": "user-unknown", "requestId": "req-unknown"},
    )
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "IDENTITY_NOT_FOUND"


def test_identity_rejects_multiple_groups():
    response = client.post(
        "/internal/v1/identity/introspect",
        headers=AUTH,
        json={"userId": "user-multi-group", "requestId": "req-multi"},
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "IDENTITY_CONFIGURATION_INVALID"
