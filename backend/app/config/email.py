from pydantic_settings import BaseSettings


class EmailConfig(BaseSettings):
    # "dev" logs codes/links to the console; "smtp" sends real email via the SMTP_* settings.
    email_mode: str = "dev"
    email_from: str = "Starter <no-reply@example.com>"
    # Frontend base URL — used to build links in emails.
    app_base_url: str = "http://localhost:3000"
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_use_tls: bool = True

    model_config = {"env_prefix": "", "extra": "ignore"}
