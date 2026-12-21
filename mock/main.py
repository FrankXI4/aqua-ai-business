import json
import os
import time
import uuid
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field

app = FastAPI(title="AquaAI Contract Mock", docs_url=None, redoc_url=None, openapi_url=None)
TOKEN = os.getenv("AI_INTERNAL_SERVICE_TOKEN", "dev-internal-token")
CITATIONS = [
    {
        "documentId": "doc-water-quality-1",
        "documentName": "水产养殖水质管理.md",
        "snippet": "养殖过程中应定期监测水质，并根据养殖品种调整管理措施。",
        "position": 1,
        "score": 0.93,
    }
]
USERS = {
    "user-super": ("admin", "super", True),
    "user-management": ("user", "management", True),
    "user-business": ("user", "business", True),
    "user-guest": ("user", "guest", True),
    "user-pending": ("pending", "guest", False),
    "user-disabled": ("user", "business", False),
}


class IdentityRequest(BaseModel):
    userId: str
    openwebuiChatId: str | None = None
    requestId: str


class ChatRequest(BaseModel):
    model: str
    messages: list[dict[str, Any]]
    stream: bool = False
    user: str | None = None
    openwebuiChatId: str | None = Field(default=None, alias="openwebuiChatId")


def rid(request: Request) -> str:
    return request.headers.get("x-request-id") or f"req-{uuid.uuid4().hex[:12]}"


def failure(code: str, message: str, status: int, request_id: str, retryable: bool = False) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={"error": {"code": code, "message": message, "requestId": request_id, "retryable": retryable}},
        headers={"X-Request-Id": request_id},
    )


def authorized(request: Request) -> bool:
    return request.headers.get("authorization") == f"Bearer {TOKEN}"


def bootstrap(user_id: str) -> dict[str, Any]:
    system_role, group, active = USERS[user_id]
    return {
        "userId": user_id,
        "systemRole": system_role,
        "businessGroup": group,
        "developerAccess": user_id == "user-super" and active,
        "model": {"id": "aquaculture-default", "name": "Aquaculture Default"},
        "features": {"chat": True, "fileUpload": True, "feedback": True, "externalApi": True},
    }


def mock_user(request: Request) -> str | None:
    return request.headers.get("x-aqua-user-id")


@app.get("/internal/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "aqua-contract-mock"}


@app.get("/internal/ready")
def ready() -> dict[str, str]:
    return {"status": "ready", "service": "aqua-contract-mock"}


@app.post("/internal/v1/identity/introspect")
def introspect(payload: IdentityRequest, request: Request) -> JSONResponse:
    if not authorized(request):
        return failure("UNAUTHENTICATED", "内部服务认证失败", 401, payload.requestId)
    if payload.userId == "user-multi-group":
        return failure("IDENTITY_CONFIGURATION_INVALID", "用户配置了多个业务用户组", 409, payload.requestId)
    if payload.userId not in USERS:
        return failure("IDENTITY_NOT_FOUND", "未找到用户身份", 404, payload.requestId)
    system_role, group, active = USERS[payload.userId]
    if not active or system_role == "pending":
        return failure("ACCOUNT_DISABLED", "账号未激活或已停用", 403, payload.requestId)
    return JSONResponse(
        {
            "userId": payload.userId,
            "systemRole": system_role,
            "businessGroup": group,
            "active": active,
            "requestId": payload.requestId,
        },
        headers={"X-Request-Id": payload.requestId},
    )


@app.get("/api/v1/bootstrap")
def get_bootstrap(request: Request) -> JSONResponse:
    request_id = rid(request)
    user_id = mock_user(request)
    if not user_id:
        return failure("UNAUTHENTICATED", "请提供 Mock 用户标识", 401, request_id)
    if user_id not in USERS:
        return failure("IDENTITY_NOT_FOUND", "未找到用户身份", 404, request_id)
    if not USERS[user_id][2]:
        return failure("ACCOUNT_DISABLED", "账号未激活或已停用", 403, request_id)
    return JSONResponse(bootstrap(user_id), headers={"X-Request-Id": request_id})


@app.get("/api/v1/admin/bootstrap")
def get_admin_bootstrap(request: Request) -> JSONResponse:
    request_id = rid(request)
    user_id = mock_user(request)
    if not user_id:
        return failure("UNAUTHENTICATED", "请提供 Mock 用户标识", 401, request_id)
    if user_id not in USERS:
        return failure("IDENTITY_NOT_FOUND", "未找到用户身份", 404, request_id)
    if not bootstrap(user_id)["developerAccess"]:
        return failure("DEVELOPER_ACCESS_REQUIRED", "需要开发者权限", 403, request_id)
    result = bootstrap(user_id)
    result["consoleLinks"] = [
        {"id": "openwebui", "name": "Open WebUI Admin", "url": "/openwebui/admin"},
        {"id": "harness", "name": "Harness Console", "url": "/harness"},
        {"id": "archive", "name": "原始档案", "url": "/archive"},
    ]
    return JSONResponse(result, headers={"X-Request-Id": request_id})


def completion_payload(payload: ChatRequest, request_id: str) -> dict[str, Any]:
    return {
        "id": f"chatcmpl-{uuid.uuid4().hex[:12]}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": payload.model,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": "这是来自契约 Mock 的水产养殖回答。"},
                "finish_reason": "stop",
            }
        ],
        "aqua_citations": CITATIONS,
        "usage": {"prompt_tokens": 12, "completion_tokens": 16, "total_tokens": 28},
        "requestId": request_id,
    }


def correlation_headers(payload: ChatRequest, request_id: str) -> dict[str, str]:
    headers = {"X-Request-Id": request_id, "X-Harness-Conversation-Id": "harness-conv-mock-1"}
    if payload.user:
        headers["X-OpenWebUI-User-Id"] = payload.user
    if payload.openwebuiChatId:
        headers["X-OpenWebUI-Chat-Id"] = payload.openwebuiChatId
    headers["X-Harness-Execution-Id"] = "harness-exec-mock-1"
    return headers


@app.post("/v1/chat/completions")
def chat_completions(payload: ChatRequest, request: Request) -> Any:
    request_id = rid(request)
    if not authorized(request):
        return failure("UNAUTHENTICATED", "内部服务认证失败", 401, request_id)
    if not payload.messages:
        return failure("INTERNAL_ERROR", "messages 不能为空", 400, request_id)
    headers = correlation_headers(payload, request_id)
    if not payload.stream:
        return JSONResponse(completion_payload(payload, request_id), headers=headers)

    def stream():
        base = {
            "id": "chatcmpl-mock-stream",
            "object": "chat.completion.chunk",
            "created": int(time.time()),
            "model": payload.model,
        }
        chunks = [
            {"choices": [{"index": 0, "delta": {"role": "assistant", "content": "这是来自"}, "finish_reason": None}]},
            {"choices": [{"index": 0, "delta": {"content": "契约 Mock 的水产养殖回答。"}, "finish_reason": None}]},
            {
                "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
                "aqua_citations": CITATIONS,
                "usage": {"prompt_tokens": 12, "completion_tokens": 16, "total_tokens": 28},
            },
        ]
        for chunk in chunks:
            yield f"data: {json.dumps(base | chunk, ensure_ascii=False)}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream", headers=headers)
