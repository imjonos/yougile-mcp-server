"""Custom exception hierarchy for the YouGile MCP server."""


class YougileMcpError(Exception):
    """Base exception for application-specific failures."""


class ConfigurationError(YougileMcpError):
    """Raised when the server configuration is invalid."""


class YouGileApiError(YougileMcpError):
    """Raised when YouGile API returns an unexpected error."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class AuthenticationError(YouGileApiError):
    """Raised when YouGile rejects authentication."""


class NotFoundError(YouGileApiError):
    """Raised when a requested resource does not exist."""


class ConflictError(YouGileApiError):
    """Raised when the requested operation conflicts with current state."""


class InternalServerError(YougileMcpError):
    """Raised when the server hits an unexpected internal failure."""
