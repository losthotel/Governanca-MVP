from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "MVP Governanca de Service Desk"
    app_env: str = "local"
    database_url: str = "sqlite:///./service_desk.db"
    max_upload_bytes: int = 5 * 1024 * 1024
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
