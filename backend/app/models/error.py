from fastapi import HTTPException, status


class AppError(HTTPException):
    """Base error class — carries an error_type the frontend can branch on."""

    def __init__(self, error_type: str, detail: str, status_code: int = 500):
        self.error_type = error_type
        super().__init__(status_code=status_code, detail=detail)


class AuthenticationError(AppError):
    def __init__(self, detail: str = "Not authenticated"):
        super().__init__("UNAUTHORIZED_ERROR", detail, status.HTTP_401_UNAUTHORIZED)


class AccountSuspendedError(AppError):
    def __init__(self):
        super().__init__("FORBIDDEN_ERROR", "Account is suspended", status.HTTP_403_FORBIDDEN)


class SessionExpiredError(AppError):
    def __init__(self):
        super().__init__("UNAUTHORIZED_ERROR", "Session expired, please login again", status.HTTP_401_UNAUTHORIZED)


class ValidationError(AppError):
    def __init__(self, detail: str = "Validation error"):
        super().__init__("VALIDATION_ERROR", detail, status.HTTP_422_UNPROCESSABLE_ENTITY)


class NotFoundError(AppError):
    def __init__(self, detail: str = "Not found"):
        super().__init__("NOT_FOUND_ERROR", detail, status.HTTP_404_NOT_FOUND)


class ForbiddenError(AppError):
    def __init__(self, detail: str = "You do not have permission to do this"):
        super().__init__("FORBIDDEN_ERROR", detail, status.HTTP_403_FORBIDDEN)


class ConflictError(AppError):
    def __init__(self, detail: str = "Already exists"):
        super().__init__("CONFLICT_ERROR", detail, status.HTTP_409_CONFLICT)


class AccountUsesOAuth(AppError):
    """Email/password login attempted on an OAuth-only account (no password)."""

    def __init__(self, detail: str = "This account uses social sign-in."):
        super().__init__("ACCOUNT_USES_OAUTH", detail, status.HTTP_401_UNAUTHORIZED)
