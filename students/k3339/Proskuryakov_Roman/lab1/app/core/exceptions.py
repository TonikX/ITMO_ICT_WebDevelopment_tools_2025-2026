from fastapi import status


class AppError(Exception):
    """Базовая ошибка"""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    message: str = "Application error"

    def __init__(self, message: str | None = None) -> None:
        self.message = message or type(self).message
        super().__init__(self.message)


class NotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND
    message = "Resource not found"


class ConflictError(AppError):
    status_code = status.HTTP_409_CONFLICT
    message = "Conflicting or invalid data"


class UnauthorizedError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED
    message = "Not authenticated"
