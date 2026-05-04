"""Shared test fixtures — moto for supported APIs, unittest.mock for the rest."""

from unittest.mock import MagicMock, patch

import pytest
import boto3
from moto import mock_aws

from aws_connect_mcp.client import ConnectClient
from aws_connect_mcp.config import Settings


@pytest.fixture
def aws_credentials(monkeypatch):
    """Set dummy AWS credentials for moto."""
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.setenv("AWS_SECURITY_TOKEN", "testing")
    monkeypatch.setenv("AWS_SESSION_TOKEN", "testing")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")


@pytest.fixture
def test_settings():
    """Settings with a fake instance ID for unit tests."""
    return Settings(
        aws_region="us-east-1",
        connect_instance_id="test-instance-id",
    )


@pytest.fixture
def mock_boto_client():
    """A MagicMock that stands in for the boto3 Connect client."""
    return MagicMock()


@pytest.fixture
def connect_client(test_settings, mock_boto_client):
    """ConnectClient with a mocked boto3 client injected."""
    client = ConnectClient.__new__(ConnectClient)
    client._settings = test_settings
    client._session = MagicMock()
    client._client = mock_boto_client
    return client
