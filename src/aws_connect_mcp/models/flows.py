"""Response models for contact flow tools."""

from pydantic import BaseModel


class ContactFlowSummary(BaseModel):
    """Summary of a single contact flow."""

    id: str
    arn: str
    name: str
    flow_type: str | None = None
    state: str | None = None


class ListFlowsResponse(BaseModel):
    """Response from list_contact_flows."""

    flows: list[ContactFlowSummary]
    total: int


class RoutingProfileUpdateResponse(BaseModel):
    """Response from update_routing_profile."""

    routing_profile_id: str
    updates_applied: list[str]


class TriggerFlowResponse(BaseModel):
    """Response from trigger_contact_flow."""

    contact_id: str
    destination: str
