from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./aqua-business.db"
    identity_provider: str = "mock"
    auth_mode: str = "mock"
    openwebui_base_url: str = "http://openwebui:8080"
    openwebui_admin_api_key: str = ""
    openwebui_group_super: str = "super"
    openwebui_group_management: str = "management"
    openwebui_group_business: str = "business"
    openwebui_group_guest: str = "guest"
    ai_internal_service_token: str = "dev-internal-token"
    site_name: str = "AquaAI"
    model_id: str = "aquaculture-default"
    model_name: str = "Aquaculture Default"


@lru_cache
def get_settings() -> Settings:
    return Settings()
