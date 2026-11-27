"""
Event Logger Service - Track incident lifecycle events.

Simple helper to log events without boilerplate.

Usage:
    await event_logger.log(
        db=db,
        incident_id=incident.id,
        event_type=IncidentEventType.DETECTED,
        description="Incident detected: High error rate in payment-service",
        actor="system"
    )
"""
import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.incidents.models.incident_event import IncidentEvent, IncidentEventType

logger = logging.getLogger(__name__)


class EventLogger:
    """Service for logging incident events."""

    async def log(
        self,
        db: AsyncSession,
        incident_id: UUID,
        event_type: IncidentEventType,
        description: str,
        actor: str | None = None,
        metadata: dict | None = None,
    ) -> IncidentEvent:
        """
        Log an incident event.

        Args:
            db: Database session
            incident_id: Incident UUID
            event_type: Type of event (from IncidentEventType enum)
            description: Human-readable description for timeline
            actor: Who triggered this (e.g., "alice@company.com", "system", "autosre-bot")
            metadata: Additional event-specific data

        Returns:
            Created IncidentEvent

        Example:
            await event_logger.log(
                db=db,
                incident_id=incident.id,
                event_type=IncidentEventType.HYPOTHESES_GENERATED,
                description="AI generated 3 hypotheses",
                actor="autosre-bot",
                metadata={"count": 3, "top_confidence": 0.87}
            )
        """
        event = IncidentEvent(
            incident_id=incident_id,
            event_type=event_type,
            description=description,
            actor=actor or "system",
            event_metadata=metadata or {},
        )

        db.add(event)
        await db.flush()  # Get the ID without committing

        logger.debug(
            f"Event logged: {event_type.value} for incident {incident_id}",
            extra={"incident_id": str(incident_id), "event_type": event_type.value}
        )

        return event
    async def log_comment(
        self,
        db: AsyncSession,
        incident_id: UUID,
        comment: str,
        author_email: str
    ):
        """Log engineer comment."""
        # Truncate long comments for timeline
        preview = comment[:100] + "..." if len(comment) > 100 else comment

        return await self.log(
            db=db,
            incident_id=incident_id,
            event_type=IncidentEventType.COMMENT_ADDED,
            description=f"Comment added: {preview}",
            actor=author_email,
            metadata={"full_comment": comment}
        )


# Global singleton
event_logger = EventLogger()
