from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "logicloop-api"
    app_version: str = "0.1.0"
    api_prefix: str = "/api/v1"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/logicloop"
    redis_url: str = "redis://localhost:6379/0"
    openai_api_key: str = ""
    supabase_jwt_secret: str = ""
    supabase_audience: str = "authenticated"
    frontend_origin: str = "http://localhost:3000"


settings = Settings()
