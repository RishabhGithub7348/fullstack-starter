from pydantic_settings import BaseSettings


class TokenConfig(BaseSettings):
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 15

    model_config = {"env_prefix": "", "extra": "ignore"}
