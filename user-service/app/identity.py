from dataclasses import dataclass
from typing import Protocol

import httpx

from .config import get_settings

MOCK_USERS = {
    "user-super": ("admin", "super", True),
    "user-management": ("user", "management", True),
    "user-business": ("user", "business", True),
    "user-guest": ("user", "guest", True),
    "user-pending": ("pending", "guest", False),
    "user-disabled": ("user", "business", False),
}


@dataclass(frozen=True)
class Identity:
    user_id: str
    system_role: str
    business_group: str
    active: bool


class IdentityError(Exception):
    pass


class IdentityProvider(Protocol):
    async def get_identity(self, user_id: str) -> Identity:
        pass


class MockIdentityProvider:
    async def get_identity(self, user_id: str) -> Identity:
        if user_id == "user-multi-group":
            raise IdentityError("IDENTITY_CONFIGURATION_INVALID")
        if user_id not in MOCK_USERS:
            raise IdentityError("IDENTITY_NOT_FOUND")
        role, group, active = MOCK_USERS[user_id]
        return Identity(user_id, role, group, active)


class OpenWebUIIdentityProvider:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def get_identity(self, user_id: str) -> Identity:
        headers = {}
        if self.settings.openwebui_admin_api_key:
            headers["Authorization"] = f"Bearer {self.settings.openwebui_admin_api_key}"
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(f"{self.settings.openwebui_base_url}/api/v1/users/{user_id}", headers=headers)
        if response.status_code == 404:
            raise IdentityError("IDENTITY_NOT_FOUND")
        response.raise_for_status()
        data = response.json()
        groups = data.get("groups") or data.get("group_names") or data.get("group_ids") or []
        group_names = {str(item.get("name") if isinstance(item, dict) else item) for item in groups}
        expected = {
            "super": self.settings.openwebui_group_super,
            "management": self.settings.openwebui_group_management,
            "business": self.settings.openwebui_group_business,
            "guest": self.settings.openwebui_group_guest,
        }
        matches = [name for name, mapped in expected.items() if mapped in group_names]
        if len(matches) != 1:
            raise IdentityError("IDENTITY_CONFIGURATION_INVALID")
        role = str(data.get("role", "user")).lower()
        active = not bool(data.get("archived", False)) and role != "pending"
        return Identity(user_id, role, matches[0], active)


def get_identity_provider() -> IdentityProvider:
    if get_settings().identity_provider == "openwebui":
        return OpenWebUIIdentityProvider()
    return MockIdentityProvider()
