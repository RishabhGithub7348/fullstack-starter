from datetime import datetime, timedelta, timezone

from jose import jwt as jose_jwt
from jose.exceptions import ExpiredSignatureError, JWTError

from app.config.config import Token
from app.services.jwt.jwt_serv_interface import JwtInterface


class JwtService(JwtInterface):
    def create_access_token(self, user_pid: str, session_pid: str) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "user_pid": user_pid,
            "session_pid": session_pid,
            "iat": now,
            "exp": now + timedelta(minutes=Token.jwt_access_token_expire_minutes),
        }
        return jose_jwt.encode(payload, Token.jwt_secret_key, algorithm=Token.jwt_algorithm)

    def decode_access_token(self, token: str) -> dict:
        try:
            return jose_jwt.decode(token, Token.jwt_secret_key, algorithms=[Token.jwt_algorithm])
        except ExpiredSignatureError:
            raise
        except JWTError as e:
            raise ValueError(f"Invalid token: {e}") from e

    def decode_access_token_allow_expired(self, token: str) -> dict:
        return jose_jwt.decode(
            token, Token.jwt_secret_key, algorithms=[Token.jwt_algorithm], options={"verify_exp": False}
        )
