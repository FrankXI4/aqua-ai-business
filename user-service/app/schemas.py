from pydantic import BaseModel


class IdentityIntrospectionRequest(BaseModel):
    userId: str
    openwebuiChatId: str | None = None
    requestId: str


class UserContext(BaseModel):
    userId: str
    systemRole: str
    businessGroup: str
    active: bool
    requestId: str
