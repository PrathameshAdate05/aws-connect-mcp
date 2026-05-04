"""Business logic for contact flows and routing profiles."""

from typing import Any

from botocore.exceptions import ClientError

from aws_connect_mcp.client import ConnectClient
from aws_connect_mcp.errors import handle_client_error
from aws_connect_mcp.models.flows import (
    ContactFlowSummary,
    ListFlowsResponse,
    RoutingProfileUpdateResponse,
    TriggerFlowResponse,
)


class FlowService:
    """Handles contact flow listing, routing profile updates, and outbound triggers."""

    def __init__(self, client: ConnectClient) -> None:
        self._client = client

    def list_flows(
        self,
        flow_type: str | None = None,
        max_results: int = 100,
    ) -> ListFlowsResponse:
        kwargs: dict[str, Any] = {
            "InstanceId": self._client.instance_id,
            "MaxResults": min(max_results, 1000),
        }
        if flow_type:
            kwargs["ContactFlowTypes"] = [flow_type]

        flows: list[dict] = []
        try:
            while True:
                response = self._client.boto.list_contact_flows(**kwargs)
                flows.extend(response.get("ContactFlowSummaryList", []))
                next_token = response.get("NextToken")
                if not next_token or len(flows) >= max_results:
                    break
                kwargs["NextToken"] = next_token
        except ClientError as e:
            raise handle_client_error(e) from e

        summaries = [
            ContactFlowSummary(
                id=f["Id"],
                arn=f["Arn"],
                name=f["Name"],
                flow_type=f.get("ContactFlowType"),
                state=f.get("ContactFlowState"),
            )
            for f in flows[:max_results]
        ]

        return ListFlowsResponse(flows=summaries, total=len(summaries))

    def update_routing_profile(
        self,
        routing_profile_id: str,
        queue_configs: list[dict[str, Any]] | None = None,
        default_outbound_queue_id: str | None = None,
        name: str | None = None,
        description: str | None = None,
    ) -> RoutingProfileUpdateResponse:
        updates_made: list[str] = []

        try:
            if name or description:
                kwargs: dict[str, Any] = {
                    "InstanceId": self._client.instance_id,
                    "RoutingProfileId": routing_profile_id,
                }
                if name:
                    kwargs["Name"] = name
                if description:
                    kwargs["Description"] = description
                self._client.boto.update_routing_profile_name(**kwargs)
                updates_made.append("name/description")

            if default_outbound_queue_id:
                self._client.boto.update_routing_profile_default_outbound_queue(
                    InstanceId=self._client.instance_id,
                    RoutingProfileId=routing_profile_id,
                    DefaultOutboundQueueId=default_outbound_queue_id,
                )
                updates_made.append("default_outbound_queue")

            if queue_configs:
                formatted = [
                    {
                        "QueueReference": {
                            "QueueId": qc["queue_id"],
                            "Channel": qc.get("channel", "VOICE"),
                        },
                        "Priority": qc.get("priority", 1),
                        "Delay": qc.get("delay", 0),
                    }
                    for qc in queue_configs
                ]
                self._client.boto.associate_routing_profile_queues(
                    InstanceId=self._client.instance_id,
                    RoutingProfileId=routing_profile_id,
                    QueueConfigs=formatted,
                )
                updates_made.append("queue_configs")
        except ClientError as e:
            raise handle_client_error(e) from e

        return RoutingProfileUpdateResponse(
            routing_profile_id=routing_profile_id,
            updates_applied=updates_made,
        )

    def trigger_outbound(
        self,
        contact_flow_id: str,
        destination_phone_number: str,
        source_phone_number: str | None = None,
        attributes: dict[str, str] | None = None,
        queue_id: str | None = None,
    ) -> TriggerFlowResponse:
        kwargs: dict[str, Any] = {
            "InstanceId": self._client.instance_id,
            "ContactFlowId": contact_flow_id,
            "DestinationPhoneNumber": destination_phone_number,
        }
        if source_phone_number:
            kwargs["SourcePhoneNumber"] = source_phone_number
        if attributes:
            kwargs["Attributes"] = attributes
        if queue_id:
            kwargs["QueueId"] = queue_id

        try:
            response = self._client.boto.start_outbound_voice_contact(**kwargs)
        except ClientError as e:
            raise handle_client_error(e) from e

        return TriggerFlowResponse(
            contact_id=response["ContactId"],
            destination=destination_phone_number,
        )
