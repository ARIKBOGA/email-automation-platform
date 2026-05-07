"""Custom exceptions for the application."""


class PlatformError(Exception):
    """Base exception for all platform errors."""

    def __init__(self, message: str, code: str = "UNKNOWN_ERROR"):
        """Initialize PlatformError.
        
        Args:
            message: Error message
            code: Machine-readable error code
        """
        self.message = message
        self.code = code
        super().__init__(self.message)


class DomainError(PlatformError):
    """Raised when business rules are violated."""

    def __init__(self, message: str, code: str = "DOMAIN_ERROR"):
        super().__init__(message, code)


class NotFoundError(DomainError):
    """Raised when a resource is not found."""

    def __init__(self, resource: str, identifier: str):
        message = f"{resource} with identifier '{identifier}' not found"
        super().__init__(message, "NOT_FOUND")


class ValidationError(DomainError):
    """Raised when input validation fails."""

    def __init__(self, message: str):
        super().__init__(message, "VALIDATION_ERROR")


class DuplicateError(DomainError):
    """Raised when attempting to create a duplicate resource."""

    def __init__(self, resource: str, field: str, value: str):
        message = f"Duplicate {resource}: {field}='{value}' already exists"
        super().__init__(message, "DUPLICATE_ERROR")


class UnauthorizedError(DomainError):
    """Raised when user is not authenticated."""

    def __init__(self, message: str = "Unauthorized"):
        super().__init__(message, "UNAUTHORIZED")


class ForbiddenError(DomainError):
    """Raised when user is not authorized."""

    def __init__(self, message: str = "Forbidden"):
        super().__init__(message, "FORBIDDEN")


class ESPError(PlatformError):
    """Raised when Email Service Provider fails."""

    def __init__(self, message: str, provider: str = "unknown", retryable: bool = True):
        self.provider = provider
        self.retryable = retryable
        super().__init__(f"ESP Error ({provider}): {message}", "ESP_ERROR")


class TranslationError(PlatformError):
    """Raised when translation fails."""

    def __init__(self, message: str, provider: str = "unknown"):
        self.provider = provider
        super().__init__(f"Translation Error ({provider}): {message}", "TRANSLATION_ERROR")


class ExternalServiceError(PlatformError):
    """Raised when external service fails."""

    def __init__(self, service: str, message: str):
        self.service = service
        super().__init__(f"{service} Error: {message}", "EXTERNAL_SERVICE_ERROR")


class RateLimitError(PlatformError):
    """Raised when rate limit is exceeded."""

    def __init__(self, service: str, retry_after: int = 60):
        self.retry_after = retry_after
        super().__init__(
            f"{service} rate limit exceeded. Retry after {retry_after}s",
            "RATE_LIMIT_ERROR"
        )


class DatabaseError(PlatformError):
    """Raised when database operation fails."""

    def __init__(self, message: str):
        super().__init__(f"Database Error: {message}", "DATABASE_ERROR")
