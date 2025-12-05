from typing import Literal

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    TRANSPORT: Literal["stdio", "sse", "streamable-http"] = "streamable-http"
    HOST: str = "0.0.0.0"
    PORT: int = 8080


settings = Settings()
