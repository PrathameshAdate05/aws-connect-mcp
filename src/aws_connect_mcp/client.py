"""AWS Connect client wrapper with lifecycle management."""

from typing import Any

import boto3
from botocore.client import BaseClient

from aws_connect_mcp.config import Settings


class ConnectClient:
    """Thin wrapper around the boto3 Connect client.

    Created once at server startup and shared across all requests.
    Provides typed access to the instance ID and handles session creation.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        session_kwargs: dict[str, Any] = {"region_name": settings.aws_region}
        if settings.aws_profile:
            session_kwargs["profile_name"] = settings.aws_profile
        self._session = boto3.Session(**session_kwargs)
        self._client: BaseClient = self._session.client("connect")

    @property
    def instance_id(self) -> str:
        return self._settings.connect_instance_id

    @property
    def boto(self) -> BaseClient:
        """Raw boto3 Connect client for direct API calls."""
        return self._client
