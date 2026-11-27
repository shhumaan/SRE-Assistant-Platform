"""
Pydantic schemas for Notification API requests and responses.

Senior Engineering Note:
- Multi-channel notification support
- SLA tracking and validation
- Secure token handling
"""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.people.models.notification import (
    NotificationChannel,
    NotificationPriority,
    NotificationStatus,
)


class NotificationBase(BaseModel):
    """Base schema with common fields."""

    channel: NotificationChannel = Field(..., description="Delivery channel")
    priority: NotificationPriority = Field(
        default=NotificationPriority.NORMAL,
        description="Notification urgency",
    )
    subject: str = Field(..., min_length=1, max_length=500)
    message: str = Field(..., min_length=1)


class NotificationUpdate(BaseModel):
    """Schema for updating a notification."""

    status: NotificationStatus | None = None
    delivered_at: datetime | None = None
    acknowledged_at: datetime | None = None
    last_error: str | None = None
    escalated: bool | None = None
    escalated_to_engineer_id: UUID | None = None


class NotificationResponse(NotificationBase):
    """Schema for notification responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    engineer_id: UUID
    incident_id: UUID | None = None
    status: NotificationStatus
    recipient_address: str
    sent_at: datetime | None = None
    delivered_at: datetime | None = None
    acknowledged_at: datetime | None = None
    response_time_seconds: int | None = None
    sla_target_seconds: int
    sla_met: bool | None = None
    retry_count: int
    max_retries: int
    last_error: str | None = None
    escalated: bool
    escalated_to_engineer_id: UUID | None = None
    escalated_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class NotificationAcknowledge(BaseModel):
    """Schema for acknowledging a notification via token."""

    token: str = Field(..., min_length=1, description="Acknowledgement token from email")


class AcknowledgeResponse(BaseModel):
    """Response from POST /notifications/acknowledge."""

    status: str = Field(..., examples=["acknowledged", "already_acknowledged"])
    acknowledged_at: str
    response_time_seconds: int | None = None
    sla_met: bool | None = None
    incident_id: str | None = None


class NotificationSendRequest(BaseModel):
    """Schema for manually sending a notification."""

    engineer_id: UUID
    incident_id: UUID
    channel: NotificationChannel
    priority: NotificationPriority = NotificationPriority.NORMAL
    custom_message: str | None = Field(
        None,
        description="Custom message (overrides default template)",
    )


class NotificationStatsResponse(BaseModel):
    """Schema for notification statistics."""

    total_sent: int
    total_delivered: int
    total_acknowledged: int
    total_failed: int
    average_response_time_seconds: float | None = None
    sla_compliance_rate: float | None = Field(
        None,
        description="Percentage of notifications acknowledged within SLA",
    )
    escalation_rate: float | None = Field(
        None,
        description="Percentage of notifications that were escalated",
    )


class NotificationListResponse(BaseModel):
    """Schema for paginated notification list."""

    items: list[NotificationResponse]
    total: int
    page: int = Field(..., ge=1)
    page_size: int = Field(..., ge=1, le=100)
    pages: int = Field(..., ge=0)
