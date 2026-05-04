"""Tests for error handling."""

from botocore.exceptions import ClientError

from aws_connect_mcp.errors import (
    AccessDeniedError,
    ConnectError,
    InvalidParameterError,
    ResourceNotFoundError,
    ThrottlingError,
    handle_client_error,
)


def _make_client_error(code: str, message: str = "test error") -> ClientError:
    return ClientError(
        {"Error": {"Code": code, "Message": message}},
        "TestOperation",
    )


class TestHandleClientError:
    def test_resource_not_found(self):
        err = _make_client_error("ResourceNotFoundException", "Queue not found")
        result = handle_client_error(err)

        assert isinstance(result, ResourceNotFoundError)
        assert "not found" in result.message

    def test_access_denied(self):
        err = _make_client_error("AccessDeniedException", "GetMetrics")
        result = handle_client_error(err)

        assert isinstance(result, AccessDeniedError)
        assert result.code == "ACCESS_DENIED"

    def test_invalid_parameter(self):
        err = _make_client_error("InvalidParameterException", "bad value")
        result = handle_client_error(err)

        assert isinstance(result, InvalidParameterError)

    def test_invalid_request(self):
        err = _make_client_error("InvalidRequestException", "bad request")
        result = handle_client_error(err)

        assert isinstance(result, InvalidParameterError)

    def test_throttling(self):
        err = _make_client_error("TooManyRequestsException")
        result = handle_client_error(err)

        assert isinstance(result, ThrottlingError)
        assert result.code == "THROTTLED"

    def test_unknown_error(self):
        err = _make_client_error("InternalServiceException", "something broke")
        result = handle_client_error(err)

        assert isinstance(result, ConnectError)
        assert "InternalServiceException" in result.message
