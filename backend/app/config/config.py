"""Master config loader — loads all sub-configs from env."""

from dotenv import load_dotenv

from app.config.app import AppConfig
from app.config.cookie import CookieConfig
from app.config.db import DBConfig
from app.config.email import EmailConfig
from app.config.session import SessionConfig
from app.config.token import TokenConfig

load_dotenv()

App = AppConfig()
DB = DBConfig()
Token = TokenConfig()
Session = SessionConfig()
Cookie = CookieConfig()
Email = EmailConfig()
