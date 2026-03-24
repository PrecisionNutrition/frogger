"""GlassFrog SDK exception types."""


class GlassFrogError(Exception):
    """Base exception for all GlassFrog errors."""


class GlassFrogAuthError(GlassFrogError):
    """Raised on 401/403 authentication or authorization failures."""


class GlassFrogNotFoundError(GlassFrogError):
    """Raised on 404 responses."""


class GlassFrogAPIError(GlassFrogError):
    """Raised on non-auth, non-404 HTTP error responses."""

    def __init__(self, *, status_code: int, body: object) -> None:
        self.status_code = status_code
        self.body = body
        super().__init__(f"GlassFrog API error {status_code}: {body}")


class DeleteRequiresForceError(GlassFrogError):
    """Raised when a destructive delete requires the --force flag."""

    def __init__(self, *, resource_type: str, record: object) -> None:
        self.resource_type = resource_type
        self.record = record
        super().__init__(
            f"Deleting {resource_type} requires --force flag. "
            f"Record: {record}"
        )
