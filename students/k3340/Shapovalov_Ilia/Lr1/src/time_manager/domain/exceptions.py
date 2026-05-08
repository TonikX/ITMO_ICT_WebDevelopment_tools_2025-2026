class DomainError(Exception):
    message = "Domain error"


class NotFoundError(DomainError):
    message = "Object not found"


class ConflictError(DomainError):
    message = "Object already exists"


class AuthError(DomainError):
    message = "Invalid credentials"


class PermissionDeniedError(DomainError):
    message = "Permission denied"
