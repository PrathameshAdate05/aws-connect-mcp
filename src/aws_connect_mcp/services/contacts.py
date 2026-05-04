"""Business logic for contact search and transcripts."""

from datetime import datetime, timezone
from typing import Any

from botocore.exceptions import ClientError

from aws_connect_mcp.client import ConnectClient
from aws_connect_mcp.errors import ResourceNotFoundError, handle_client_error
from aws_connect_mcp.models.contacts import (
    ContactDetail,
    ContactSearchResponse,
    TranscriptResponse,
    TranscriptSegment,
)


class ContactService:
    """Handles contact search and transcript retrieval."""

    def __init__(self, client: ConnectClient) -> None:
        self._client = client

    def search(
        self,
        phone_number: str | None = None,
        contact_id: str | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        channel: str = "VOICE",
        max_results: int = 50,
    ) -> ContactSearchResponse:
        # Direct lookup by ID
        if contact_id:
            return self._get_by_id(contact_id)

        return self._search_by_criteria(
            phone_number=phone_number,
            start_time=start_time,
            end_time=end_time,
            channel=channel,
            max_results=max_results,
        )

    def get_transcript(
        self,
        contact_id: str,
        max_results: int = 100,
    ) -> TranscriptResponse:
        # Try chat transcript first
        transcript = self._try_chat_transcript(contact_id, max_results)
        if transcript:
            return transcript

        # Fall back to Contact Lens analysis
        return self._try_contact_lens_transcript(contact_id, max_results)

    def _get_by_id(self, contact_id: str) -> ContactSearchResponse:
        try:
            response = self._client.boto.describe_contact(
                InstanceId=self._client.instance_id,
                ContactId=contact_id,
            )
        except ClientError as e:
            if e.response["Error"]["Code"] == "ResourceNotFoundException":
                raise ResourceNotFoundError("Contact", contact_id) from e
            raise handle_client_error(e) from e

        contact = response["Contact"]
        detail = _parse_contact(contact)
        return ContactSearchResponse(contacts=[detail], total_count=1)

    def _search_by_criteria(
        self,
        phone_number: str | None,
        start_time: str | None,
        end_time: str | None,
        channel: str,
        max_results: int,
    ) -> ContactSearchResponse:
        now = datetime.now(timezone.utc)
        time_range = {
            "Type": "INITIATION_TIMESTAMP",
            "StartTime": datetime.fromisoformat(start_time) if start_time else now.replace(hour=0, minute=0, second=0),
            "EndTime": datetime.fromisoformat(end_time) if end_time else now,
        }

        search_criteria: dict[str, Any] = {"Channels": [channel]}

        try:
            response = self._client.boto.search_contacts(
                InstanceId=self._client.instance_id,
                TimeRange=time_range,
                SearchCriteria=search_criteria,
                MaxResults=min(max_results, 100),
            )
        except ClientError as e:
            raise handle_client_error(e) from e

        contacts = response.get("Contacts", [])

        # Client-side phone filter
        if phone_number:
            contacts = [
                c for c in contacts
                if phone_number in str(c.get("CustomerEndpoint", {}).get("Address", ""))
            ]

        details = [_parse_contact(c) for c in contacts]
        return ContactSearchResponse(
            contacts=details,
            total_count=response.get("TotalCount", len(details)),
        )

    def _try_chat_transcript(
        self, contact_id: str, max_results: int
    ) -> TranscriptResponse | None:
        try:
            response = self._client.boto.get_transcript(
                InstanceId=self._client.instance_id,
                ContactId=contact_id,
                MaxResults=min(max_results, 100),
            )
            segments = [
                TranscriptSegment(
                    participant_id=s.get("ParticipantId"),
                    participant_role=s.get("ParticipantRole"),
                    content=s.get("Content"),
                    content_type=s.get("ContentType"),
                    timestamp=s.get("AbsoluteTime"),
                )
                for s in response.get("Transcript", [])
            ]
            return TranscriptResponse(
                contact_id=contact_id,
                segments=segments,
                source="connect",
                next_token=response.get("NextToken"),
            )
        except (ClientError, Exception):
            return None

    def _try_contact_lens_transcript(
        self, contact_id: str, max_results: int
    ) -> TranscriptResponse:
        try:
            response = self._client.boto.list_realtime_contact_analysis_segments(
                InstanceId=self._client.instance_id,
                ContactId=contact_id,
                MaxResults=min(max_results, 100),
            )
            segments = [
                TranscriptSegment(
                    content=s.get("Transcript", {}).get("Content"),
                    participant_role=s.get("Transcript", {}).get("ParticipantRole"),
                    sentiment=s.get("Transcript", {}).get("Sentiment"),
                    timestamp=s.get("Transcript", {}).get("BeginOffsetMillis"),
                )
                for s in response.get("Segments", [])
            ]
            return TranscriptResponse(
                contact_id=contact_id,
                segments=segments,
                source="contact_lens",
            )
        except ClientError as e:
            raise handle_client_error(e) from e


def _parse_contact(raw: dict) -> ContactDetail:
    """Transform raw boto3 contact data into a domain model."""
    return ContactDetail(
        contact_id=raw.get("Id") or raw.get("ContactId", ""),
        channel=raw.get("Channel"),
        initiation_method=raw.get("InitiationMethod"),
        agent_id=raw.get("AgentInfo", {}).get("Id"),
        queue_id=raw.get("QueueInfo", {}).get("Id"),
        initiation_timestamp=raw.get("InitiationTimestamp"),
        disconnect_timestamp=raw.get("DisconnectTimestamp"),
        customer_endpoint=raw.get("CustomerEndpoint", {}).get("Address"),
    )
