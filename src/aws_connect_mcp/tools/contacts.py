"""MCP tool definitions for contacts."""

from typing import Any

from fastmcp import Context

from aws_connect_mcp.errors import ConnectError
from aws_connect_mcp.services.contacts import ContactService


def register_contact_tools(mcp):
    @mcp.tool()
    def search_contacts(
        ctx: Context,
        phone_number: str | None = None,
        contact_id: str | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        channel: str = "VOICE",
        max_results: int = 50,
    ) -> dict[str, Any]:
        """Search for contacts by phone number, contact ID, or time range.

        Args:
            phone_number: Customer phone number (E.164 format, e.g. +15551234567).
            contact_id: Specific contact ID to look up.
            start_time: Search start (ISO 8601, e.g. 2024-01-01T00:00:00Z).
            end_time: Search end (ISO 8601). Defaults to now.
            channel: Channel type — VOICE, CHAT, TASK.
            max_results: Max contacts to return.
        """
        service = ContactService(ctx.lifespan_context["connect_client"])
        try:
            result = service.search(
                phone_number=phone_number,
                contact_id=contact_id,
                start_time=start_time,
                end_time=end_time,
                channel=channel,
                max_results=max_results,
            )
            return result.model_dump()
        except ConnectError as e:
            return {"error": e.message, "code": e.code}

    @mcp.tool()
    def get_contact_transcript(
        ctx: Context,
        contact_id: str,
        max_results: int = 100,
    ) -> dict[str, Any]:
        """Fetch the chat or call transcript for a specific contact.

        Args:
            contact_id: The contact ID to get the transcript for.
            max_results: Maximum number of transcript segments.
        """
        service = ContactService(ctx.lifespan_context["connect_client"])
        try:
            result = service.get_transcript(contact_id=contact_id, max_results=max_results)
            return result.model_dump()
        except ConnectError as e:
            return {"error": e.message, "code": e.code}
