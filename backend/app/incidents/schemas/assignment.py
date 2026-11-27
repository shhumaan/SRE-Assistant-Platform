"""
Assignment schemas for request/response validation.

Used for incident assignment API endpoints.
"""
from uuid import UUID

from pydantic import BaseModel, Field


class AutoAssignRequest(BaseModel):
    """Request to auto-assign incident."""

    strategy: str = Field(
        default="on_call",
        description="Assignment strategy: 'on_call' or 'load_balanced'",
    )


class AssignmentResponse(BaseModel):
    """Response for assignment operations."""

    success: bool
    engineer: dict | None = None
    strategy: str | None = None
    reason: str | None = None

    class Config:
        from_attributes = True


class AssignmentInfo(BaseModel):
    """Information about current incident assignment."""

    incident_id: UUID
    is_assigned: bool
    assigned_engineer: dict | None = None
    assigned_at: str | None = None

    class Config:
        from_attributes = True
