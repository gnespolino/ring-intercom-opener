"""Domain exceptions for the Ring Intercom application."""


class IntercomError(Exception):
    """Base exception for all intercom-related errors."""


class AuthenticationError(IntercomError):
    """Raised when authentication fails or token is invalid."""


class DeviceNotFoundError(IntercomError):
    """Raised when a requested device cannot be found."""


class UnlockError(IntercomError):
    """Raised when door unlock operation fails."""


class ConnectionError(IntercomError):
    """Raised when connection to Ring service fails."""
