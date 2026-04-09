from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    openai_api_key: str
    pinecone_api_key: Optional[str] = None
    pinecone_index_name: str = "banking-support-faq"
    redis_url: str = "redis://localhost:6379"
    bank_api_base_url: str = ""
    bank_api_key: str = ""
    jwt_secret_key: str = "dev-secret-key-change-in-production"
    mfa_enabled: bool = False
    app_env: str = "development"
    log_level: str = "INFO"

    class Config:
        env_file = ".env"

settings = Settings()