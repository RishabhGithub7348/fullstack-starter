from abc import ABC, abstractmethod


class JwtInterface(ABC):
    @abstractmethod
    def create_access_token(self, user_pid: str, session_pid: str) -> str: ...
    @abstractmethod
    def decode_access_token(self, token: str) -> dict: ...
    @abstractmethod
    def decode_access_token_allow_expired(self, token: str) -> dict: ...
