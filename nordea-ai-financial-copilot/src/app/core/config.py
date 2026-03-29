from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Financial Copilot"
    app_env: str = "local"
    transaction_data_path: str = "data/sample_transactions.csv"
    knowledge_base_path: str = "data/knowledge_base.md"

    model_config = SettingsConfigDict(env_file=".env", env_prefix="", extra="ignore")


settings = Settings()
