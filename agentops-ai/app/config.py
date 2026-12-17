from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AgentOps AI"
    environment: str = "development"
    llm_provider: str = "mock"  # mock | openai
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    data_dir: str = "data"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
