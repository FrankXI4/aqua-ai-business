import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

from .config import get_settings
from .db import Base, SessionLocal, engine
from .identity import Identity, IdentityError, get_identity_provider
from .models import BusinessConfig
from .schemas import IdentityIntrospectionRequest, UserContext

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        for key, value in {
            "site_name": settings.site_name,
            "model_id": settings.model_id,
            "model_name": settings.model_name,
        }.items():
            if not db.get(BusinessConfig, key):
                db.add(BusinessConfig(key=key, value=value))
        db.commit()
    yield


app = FastAPI(title="AquaAI User Business", docs_url="/docs", openapi_url="/openapi.json", lifespan=lifespan)


def failure(code: str, message: str, status: int, request_id: str, retryable: bool = False) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={"error": {"code": code, "message": message, "requestId": request_id, "retryable": retryable}},
        headers={"X-Request-Id": request_id},
    )


def request_id(request: Request) -> str:
    return request.headers.get("x-request-id") or f"req-{uuid.uuid4().hex[:12]}"


async def resolve_identity(user_id: str) -> Identity:
    identity = await get_identity_provider().get_identity(user_id)
    if not identity.active or identity.system_role == "pending":
        raise IdentityError("ACCOUNT_DISABLED")
    return identity


def mock_user_id(request: Request) -> str | None:
    if settings.auth_mode == "openwebui":
        return request.headers.get("x-openwebui-user-id")
    return request.headers.get("x-aqua-user-id")


def bootstrap_payload(identity: Identity) -> dict:
    return {
        "userId": identity.user_id,
        "systemRole": identity.system_role,
        "businessGroup": identity.business_group,
        "developerAccess": identity.system_role == "admin" and identity.business_group == "super",
        "model": {"id": settings.model_id, "name": settings.model_name},
        "features": {"chat": True, "fileUpload": True, "feedback": True, "externalApi": True},
    }


@app.get("/internal/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "aqua-user-business"}


@app.get("/internal/ready")
def ready() -> JSONResponse:
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
        return JSONResponse({"status": "ready", "service": "aqua-user-business"})
    except Exception:
        return failure("INTERNAL_ERROR", "用户业务数据库未就绪", 503, "req-readiness", True)


@app.post("/internal/v1/identity/introspect")
async def introspect(payload: IdentityIntrospectionRequest, request: Request) -> JSONResponse:
    if request.headers.get("authorization") != f"Bearer {settings.ai_internal_service_token}":
        return failure("UNAUTHENTICATED", "内部服务认证失败", 401, payload.requestId)
    try:
        identity = await resolve_identity(payload.userId)
    except IdentityError as exc:
        code = str(exc)
        status = {"IDENTITY_NOT_FOUND": 404, "IDENTITY_CONFIGURATION_INVALID": 409}.get(code, 403)
        return failure(code, "身份解析失败", status, payload.requestId)
    context = UserContext(
        userId=identity.user_id,
        systemRole=identity.system_role,
        businessGroup=identity.business_group,
        active=identity.active,
        requestId=payload.requestId,
    )
    return JSONResponse(context.model_dump(), headers={"X-Request-Id": payload.requestId})


@app.get("/api/v1/bootstrap")
async def get_bootstrap(request: Request) -> JSONResponse:
    rid = request_id(request)
    user_id = mock_user_id(request)
    if not user_id:
        return failure("UNAUTHENTICATED", "未提供用户身份", 401, rid)
    try:
        identity = await resolve_identity(user_id)
    except IdentityError as exc:
        code = str(exc)
        status = {"IDENTITY_NOT_FOUND": 404, "IDENTITY_CONFIGURATION_INVALID": 409}.get(code, 403)
        return failure(code, "身份解析失败", status, rid)
    return JSONResponse(bootstrap_payload(identity), headers={"X-Request-Id": rid})


@app.get("/api/v1/admin/bootstrap")
async def get_admin_bootstrap(request: Request) -> JSONResponse:
    rid = request_id(request)
    user_id = mock_user_id(request)
    if not user_id:
        return failure("UNAUTHENTICATED", "未提供用户身份", 401, rid)
    try:
        identity = await resolve_identity(user_id)
    except IdentityError as exc:
        code = str(exc)
        status = {"IDENTITY_NOT_FOUND": 404, "IDENTITY_CONFIGURATION_INVALID": 409}.get(code, 403)
        return failure(code, "身份解析失败", status, rid)
    if identity.system_role != "admin" or identity.business_group != "super":
        return failure("DEVELOPER_ACCESS_REQUIRED", "需要开发者权限", 403, rid)
    result = bootstrap_payload(identity)
    result["consoleLinks"] = [
        {"id": "openwebui", "name": "Open WebUI Admin", "url": "/openwebui/admin"},
        {"id": "harness", "name": "Harness Console", "url": "/harness"},
        {"id": "archive", "name": "原始档案", "url": "/archive"},
    ]
    return JSONResponse(result, headers={"X-Request-Id": rid})
