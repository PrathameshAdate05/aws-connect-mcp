"""Configuration for AWS Connect MCP Server."""

from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Server configuration loaded from environment variables."""

    # AWS
    aws_region: str = "us-east-1"
    aws_profile: str | None = None

    # Amazon Connect
    connect_instance_id: str

    # Server
    mcp_host: str = "0.0.0.0"
    mcp_port: int = 8000

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    """Lazy singleton — only instantiated when first called."""
    return Settings()
