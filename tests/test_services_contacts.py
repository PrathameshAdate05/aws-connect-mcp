"""Tests for ContactService."""

import pytest
from botocore.exceptions import ClientError

from aws_connect_mcp.errors import ResourceNotFoundError
from aws_connect_mcp.services.contacts import ContactService


class TestSearchContacts:
    def test_search_by_id_found(self, connect_client, mock_boto_client):
        mock_boto_client.describe_contact.return_value = {
            "Contact": {
                "Id": "contact-abc",
                "Channel": "VOICE",
                "InitiationMethod": "INBOUND",
                "AgentInfo": {"Id": "agent-1"},
                "QueueInfo": {"Id": "queue-1"},
                "CustomerEndpoint": {"Address": "+15551234567"},
            }
        }

        service = ContactService(connect_client)
        result = service.search(contact_id="contact-abc")

        assert len(result.contacts) == 1
        assert result.contacts[0].contact_id == "contact-abc"
        assert result.contacts[0].channel == "VOICE"
        assert result.contacts[0].customer_endpoint == "+15551234567"

    def test_search_by_id_not_found(self, connect_client, mock_boto_client):
        mock_boto_client.describe_contact.side_effect = ClientError(
            {"Error": {"Code": "ResourceNotFoundException", "Message": "not found"}},
            "DescribeContact",
        )

        service = ContactService(connect_client)
        with pytest.raises(ResourceNotFoundError):
            service.search(contact_id="missing")

    def test_search_by_time_range(self, connect_client, mock_boto_client):
        mock_boto_client.search_contacts.return_value = {
            "Contacts": [
                {
                    "Id": "c-1",
                    "Channel": "VOICE",
                    "InitiationMethod": "INBOUND",
                    "CustomerEndpoint": {"Address": "+15559876543"},
                },
            ],
            "TotalCount": 1,
        }

        service = ContactService(connect_client)
        result = service.search(
            start_time="2024-01-01T00:00:00+00:00",
            end_time="2024-01-02T00:00:00+00:00",
        )

        assert len(result.contacts) == 1
        assert result.total_count == 1

    def test_search_filters_by_phone(self, connect_client, mock_boto_client):
        mock_boto_client.search_contacts.return_value = {
            "Contacts": [
                {"Id": "c-1", "CustomerEndpoint": {"Address": "+15551111111"}},
                {"Id": "c-2", "CustomerEndpoint": {"Address": "+15552222222"}},
            ],
            "TotalCount": 2,
        }

        service = ContactService(connect_client)
        result = service.search(
            phone_number="+15551111111",
            start_time="2024-01-01T00:00:00+00:00",
            end_time="2024-01-02T00:00:00+00:00",
        )

        assert len(result.contacts) == 1
        assert result.contacts[0].contact_id == "c-1"


class TestGetTranscript:
    def test_chat_transcript(self, connect_client, mock_boto_client):
        mock_boto_client.get_transcript.return_value = {
            "Transcript": [
                {
                    "ParticipantId": "p1",
                    "ParticipantRole": "CUSTOMER",
                    "Content": "Hello",
                    "ContentType": "text/plain",
                },
                {
                    "ParticipantId": "p2",
                    "ParticipantRole": "AGENT",
                    "Content": "Hi, how can I help?",
                    "ContentType": "text/plain",
                },
            ],
            "NextToken": None,
        }

        service = ContactService(connect_client)
        result = service.get_transcript(contact_id="contact-123")

        assert result.source == "connect"
        assert len(result.segments) == 2
        assert result.segments[0].content == "Hello"
        assert result.segments[1].participant_role == "AGENT"

    def test_falls_back_to_contact_lens(self, connect_client, mock_boto_client):
        mock_boto_client.get_transcript.side_effect = ClientError(
            {"Error": {"Code": "ResourceNotFoundException", "Message": "no chat"}},
            "GetTranscript",
        )
        mock_boto_client.list_realtime_contact_analysis_segments.return_value = {
            "Segments": [
                {
                    "Transcript": {
                        "Content": "Thank you for calling",
                        "ParticipantRole": "AGENT",
                        "Sentiment": "POSITIVE",
                    }
                }
            ],
        }

        service = ContactService(connect_client)
        result = service.get_transcript(contact_id="contact-456")

        assert result.source == "contact_lens"
        assert len(result.segments) == 1
        assert result.segments[0].sentiment == "POSITIVE"
