"""Domain exceptions and error handling for the MCP server."""

from botocore.exceptions import ClientError


class ConnectError(Exception):
    """Base exception for Connect domain errors."""

    def __init__(self, message: str, code: str = "CONNECT_ERROR") -> None:
        self.message = message
        self.code = code
        super().__init__(message)


class ResourceNotFoundError(ConnectError):
    """Raised when a Connect resource doesn't exist."""

    def __init__(self, resource_type: str, resource_id: str) -> None:
        super().__init__(
            message=f"{resource_type} '{resource_id}' not found",
            code="RESOURCE_NOT_FOUND",
        )


class AccessDeniedError(ConnectError):
    """Raised when IAM permissions are insufficient."""

    def __init__(self, operation: str) -> None:
        super().__init__(
            message=f"Access denied for operation: {operation}. Check IAM permissions.",
            code="ACCESS_DENIED",
        )


class InvalidParameterError(ConnectError):
    """Raised when input parameters are invalid."""

    def __init__(self, detail: str) -> None:
        super().__init__(message=f"Invalid parameter: {detail}", code="INVALID_PARAMETER")


class ThrottlingError(ConnectError):
    """Raised when API rate limits are hit."""

    def __init__(self) -> None:
        super().__init__(
            message="Rate limit exceeded. Retry after a brief delay.",
            code="THROTTLED",
        )


def handle_client_error(error: ClientError) -> ConnectError:
    """Map a boto3 ClientError to a domain exception."""
    error_code = error.response["Error"]["Code"]
    message = error.response["Error"].get("Message", str(error))

    match error_code:
        case "ResourceNotFoundException":
            return ResourceNotFoundError("Resource", message)
        case "AccessDeniedException":
            return AccessDeniedError(message)
        case "InvalidParameterException" | "InvalidRequestException":
            return InvalidParameterError(message)
        case "TooManyRequestsException" | "ThrottlingException":
            return ThrottlingError()
        case _:
            return ConnectError(message=f"{error_code}: {message}")
