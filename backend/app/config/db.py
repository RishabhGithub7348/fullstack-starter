from pydantic_settings import BaseSettings


class DBConfig(BaseSettings):
    database_url: str

    model_config = {"env_prefix": "", "extra": "ignore"}
