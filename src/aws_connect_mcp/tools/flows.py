"""MCP tool definitions for contact flows and routing."""

from typing import Any

from fastmcp import Context

from aws_connect_mcp.errors import ConnectError
from aws_connect_mcp.services.flows import FlowService


def register_flow_tools(mcp):
    @mcp.tool()
    def list_contact_flows(
        ctx: Context,
        flow_type: str | None = None,
        max_results: int = 100,
    ) -> dict[str, Any]:
        """List all contact flows (IVR/routing flows) in the Connect instance.

        Args:
            flow_type: Optional filter — CONTACT_FLOW, CUSTOMER_QUEUE, CUSTOMER_HOLD,
                       CUSTOMER_WHISPER, AGENT_HOLD, AGENT_WHISPER, OUTBOUND_WHISPER,
                       AGENT_TRANSFER, QUEUE_TRANSFER.
            max_results: Maximum number of results to return (default 100).
        """
        service = FlowService(ctx.lifespan_context["connect_client"])
        try:
            result = service.list_flows(flow_type=flow_type, max_results=max_results)
            return result.model_dump()
        except ConnectError as e:
            return {"error": e.message, "code": e.code}

    @mcp.tool()
    def update_routing_profile(
        ctx: Context,
        routing_profile_id: str,
        queue_configs: list[dict[str, Any]] | None = None,
        default_outbound_queue_id: str | None = None,
        name: str | None = None,
        description: str | None = None,
    ) -> dict[str, Any]:
        """Update an agent's routing profile — reassign queues, change priority/delay.

        Args:
            routing_profile_id: The routing profile to update.
            queue_configs: List of queue configurations. Each dict should have:
                - queue_id: Queue ID
                - priority: Integer priority (1 = highest)
                - delay: Delay in seconds before routing to this queue
                - channel: VOICE, CHAT, or TASK
            default_outbound_queue_id: New default outbound queue ID.
            name: New name for the routing profile.
            description: New description.
        """
        service = FlowService(ctx.lifespan_context["connect_client"])
        try:
            result = service.update_routing_profile(
                routing_profile_id=routing_profile_id,
                queue_configs=queue_configs,
                default_outbound_queue_id=default_outbound_queue_id,
                name=name,
                description=description,
            )
            return result.model_dump()
        except ConnectError as e:
            return {"error": e.message, "code": e.code}

    @mcp.tool()
    def trigger_contact_flow(
        ctx: Context,
        contact_flow_id: str,
        destination_phone_number: str,
        source_phone_number: str | None = None,
        attributes: dict[str, str] | None = None,
        queue_id: str | None = None,
    ) -> dict[str, Any]:
        """Initiate an outbound contact via a contact flow.

        Args:
            contact_flow_id: The contact flow to invoke.
            destination_phone_number: Phone number to call (E.164 format).
            source_phone_number: Caller ID phone number (must be claimed in Connect).
            attributes: Key-value attributes to pass to the contact flow.
            queue_id: Optional queue to associate with the outbound contact.
        """
        service = FlowService(ctx.lifespan_context["connect_client"])
        try:
            result = service.trigger_outbound(
                contact_flow_id=contact_flow_id,
                destination_phone_number=destination_phone_number,
                source_phone_number=source_phone_number,
                attributes=attributes,
                queue_id=queue_id,
            )
            return result.model_dump()
        except ConnectError as e:
            return {"error": e.message, "code": e.code}
