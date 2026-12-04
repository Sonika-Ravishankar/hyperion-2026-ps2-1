from typing import Any


class AppError(Exception):
    """Base exception for domain and business-rule errors."""

    def __init__(
        self,
        message: str,
        status_code: int = 400,
        error_code: str = "APP_ERROR",
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}
        super().__init__(message)


class NotFoundError(AppError):
    def __init__(self, message: str = "Requested resource not found", details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, status_code=404, error_code="NOT_FOUND", details=details)


class ConflictError(AppError):
    def __init__(self, message: str = "Operation conflicts with current state", details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, status_code=409, error_code="CONFLICT", details=details)


class ForbiddenActionError(AppError):
    def __init__(self, message: str = "Action is not permitted", details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, status_code=403, error_code="FORBIDDEN", details=details)


class ExternalServiceError(AppError):
    def __init__(self, message: str = "External service error", details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, status_code=502, error_code="EXTERNAL_SERVICE_ERROR", details=details)