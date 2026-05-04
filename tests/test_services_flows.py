"""Tests for FlowService."""

import pytest
from botocore.exceptions import ClientError

from aws_connect_mcp.errors import AccessDeniedError
from aws_connect_mcp.services.flows import FlowService


class TestListFlows:
    def test_returns_flows(self, connect_client, mock_boto_client):
        mock_boto_client.list_contact_flows.return_value = {
            "ContactFlowSummaryList": [
                {
                    "Id": "flow-1",
                    "Arn": "arn:aws:connect:us-east-1:123:instance/i/contact-flow/flow-1",
                    "Name": "Main IVR",
                    "ContactFlowType": "CONTACT_FLOW",
                    "ContactFlowState": "ACTIVE",
                },
                {
                    "Id": "flow-2",
                    "Arn": "arn:aws:connect:us-east-1:123:instance/i/contact-flow/flow-2",
                    "Name": "Hold Music",
                    "ContactFlowType": "CUSTOMER_HOLD",
                    "ContactFlowState": "ACTIVE",
                },
            ],
            "NextToken": None,
        }

        service = FlowService(connect_client)
        result = service.list_flows()

        assert result.total == 2
        assert result.flows[0].name == "Main IVR"
        assert result.flows[1].flow_type == "CUSTOMER_HOLD"

    def test_paginates(self, connect_client, mock_boto_client):
        mock_boto_client.list_contact_flows.side_effect = [
            {
                "ContactFlowSummaryList": [
                    {"Id": "f1", "Arn": "arn:f1", "Name": "Flow 1"},
                ],
                "NextToken": "page2",
            },
            {
                "ContactFlowSummaryList": [
                    {"Id": "f2", "Arn": "arn:f2", "Name": "Flow 2"},
                ],
                "NextToken": None,
            },
        ]

        service = FlowService(connect_client)
        result = service.list_flows()

        assert result.total == 2
        assert mock_boto_client.list_contact_flows.call_count == 2

    def test_access_denied_raises(self, connect_client, mock_boto_client):
        mock_boto_client.list_contact_flows.side_effect = ClientError(
            {"Error": {"Code": "AccessDeniedException", "Message": "no perms"}},
            "ListContactFlows",
        )

        service = FlowService(connect_client)
        with pytest.raises(AccessDeniedError):
            service.list_flows()


class TestUpdateRoutingProfile:
    def test_updates_name(self, connect_client, mock_boto_client):
        service = FlowService(connect_client)
        result = service.update_routing_profile(
            routing_profile_id="rp-1",
            name="New Name",
            description="New desc",
        )

        assert "name/description" in result.updates_applied
        mock_boto_client.update_routing_profile_name.assert_called_once()

    def test_updates_queue_configs(self, connect_client, mock_boto_client):
        service = FlowService(connect_client)
        result = service.update_routing_profile(
            routing_profile_id="rp-1",
            queue_configs=[{"queue_id": "q1", "priority": 1, "delay": 0, "channel": "VOICE"}],
        )

        assert "queue_configs" in result.updates_applied
        mock_boto_client.associate_routing_profile_queues.assert_called_once()


class TestTriggerOutbound:
    def test_starts_outbound_call(self, connect_client, mock_boto_client):
        mock_boto_client.start_outbound_voice_contact.return_value = {
            "ContactId": "new-contact-id"
        }

        service = FlowService(connect_client)
        result = service.trigger_outbound(
            contact_flow_id="cf-1",
            destination_phone_number="+15551234567",
            source_phone_number="+15559999999",
            attributes={"campaign": "test"},
        )

        assert result.contact_id == "new-contact-id"
        assert result.destination == "+15551234567"

        call_kwargs = mock_boto_client.start_outbound_voice_contact.call_args[1]
        assert call_kwargs["Attributes"] == {"campaign": "test"}
        assert call_kwargs["SourcePhoneNumber"] == "+15559999999"
