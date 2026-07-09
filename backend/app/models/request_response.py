"""Standard response envelope: {success, data, errors}."""

from typing import Any

from pydantic import BaseModel


class ApiResponse(BaseModel):
    success: bool
    data: Any = None
    errors: list[str] = []
