from pydantic_settings import BaseSettings


class AppConfig(BaseSettings):
    host: str = "0.0.0.0"
    port: int = 8000
    environment: str = "development"

    model_config = {"env_prefix": "", "extra": "ignore"}
