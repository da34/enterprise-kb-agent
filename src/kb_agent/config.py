from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    llm_base_url: str = "https://api.openai.com/v1"
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"

    embedding_base_url: str = "https://api.openai.com/v1"
    embedding_api_key: str = ""
    embedding_model: str = "text-embedding-3-small"
    embedding_dim: int = 1536

    milvus_uri: str = "http://localhost:19530"
    milvus_collection: str = "kb_chunks"

    database_url: str = "postgresql+psycopg://kb:kb@localhost:5432/kb"


@lru_cache
def get_settings() -> Settings:
    return Settings()
