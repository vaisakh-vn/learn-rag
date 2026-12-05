"""Typed application settings, read from environment variables and `.env`."""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Generation
    llm_provider: Literal["claude", "ollama"] = "claude"
    anthropic_api_key: SecretStr | None = None
    claude_model: str = "claude-haiku-5-5"
    ollama_model: str = "gemma3:12b"
    ollama_host: str = "http://localhost:11434"

    # Retrieval models
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    reranker_model: str = "BAAI/bge-reranker-base"

    # Vector database
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "documents"

    # Chunking and retrieval
    chunk_size: int = 512
    chunk_overlap: int = 64
    retrieve_top_k: int = 20
    rerank_top_n: int = 5

    # Tracing
    phoenix_collector_endpoint: str = "http://localhost:6006"

    @property
    def has_anthropic_api_key(self) -> bool:
        key = self.anthropic_api_key
        return key is not None and bool(key.get_secret_value().strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()
