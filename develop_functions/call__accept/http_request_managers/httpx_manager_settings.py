from pydantic import Field
from pydantic_settings import BaseSettings


class HTTPXManagerSettings(BaseSettings):
    class Config:
        env_prefix = "HTTPX_MANAGER_"
        env_file = ".env"
        extra = "ignore"
        env_file_encoding = "utf-8"
        frozen = True

    POOL_MIN_SIZE: int = Field(
        default=5,
        description="The minimum number of clients in the pool.",
    )
    POOL_MAX_SIZE: int = Field(
        default=50,
        description="The maximum number of clients in the pool.",
    )
    CLIENT_REQUEST_COUNT_LIMIT: int = Field(
        default=300,
        description="The limit of requests for the client.",
    )
    CLIENT_EXPIRE_TIME_SECONDS: int = Field(
        default=600,
        description="The expiration time for the client.",
    )
    TIMEOUT: int = Field(
        default=30,
        description="The timeout for the response.",
    )


HTTPX_MANAGER_SETTINGS = HTTPXManagerSettings()  # type: ignore[call-arg]
