from pydantic_settings import BaseSettings


class SessionConfig(BaseSettings):
    session_expire_days: int = 30

    model_config = {"env_prefix": "", "extra": "ignore"}
