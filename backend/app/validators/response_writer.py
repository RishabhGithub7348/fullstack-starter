"""Standard response helpers: {success, data, errors}.

Every controller returns through these so the client always sees one envelope
shape. The frontend's axios interceptor unwraps `data` on success and turns
`success: false` into a typed error.
"""

from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse


def return_success_response(status_code: int, data: dict | list | None = None) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"success": True, "data": jsonable_encoder(data), "errors": []})


def return_error_response(status_code: int, errors: list[str]) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"success": False, "data": None, "errors": errors})
