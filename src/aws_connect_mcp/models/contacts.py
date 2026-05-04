"""Response models for contact-related tools."""

from datetime import datetime

from pydantic import BaseModel


class ContactDetail(BaseModel):
    """Summary of a single contact."""

    contact_id: str
    channel: str | None = None
    initiation_method: str | None = None
    agent_id: str | None = None
    queue_id: str | None = None
    initiation_timestamp: datetime | None = None
    disconnect_timestamp: datetime | None = None
    customer_endpoint: str | None = None


class ContactSearchResponse(BaseModel):
    """Response from search_contacts."""

    contacts: list[ContactDetail]
    total_count: int


class TranscriptSegment(BaseModel):
    """A single segment of a contact transcript."""

    participant_id: str | None = None
    participant_role: str | None = None
    content: str | None = None
    content_type: str | None = None
    timestamp: datetime | None = None
    sentiment: str | None = None


class TranscriptResponse(BaseModel):
    """Response from get_contact_transcript."""

    contact_id: str
    segments: list[TranscriptSegment]
    source: str = "connect"
    next_token: str | None = None
