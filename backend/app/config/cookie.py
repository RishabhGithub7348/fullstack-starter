from pydantic_settings import BaseSettings


class CookieConfig(BaseSettings):
    cookie_name: str = "session_token"
    cookie_domain: str = "localhost"
    cookie_secure: bool = False
    cookie_samesite: str = "lax"

    model_config = {"env_prefix": "", "extra": "ignore"}
