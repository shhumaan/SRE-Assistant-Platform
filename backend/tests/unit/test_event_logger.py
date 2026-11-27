"""
Unit tests for app/incidents/event_logger.py

Uses AsyncMock for DB sessions — no real DB needed.
"""
from unittest.mock import AsyncMock
from uuid import uuid4

from app.incidents.event_logger import EventLogger, event_logger
from app.incidents.models.incident_event import IncidentEventType

INCIDENT_ID = uuid4()


class TestEventLoggerLog:
    async def test_log_creates_event_and_flushes(self):
        db = AsyncMock()
        db.flush = AsyncMock()
        logger = EventLogger()
        await logger.log(
            db=db,
            incident_id=INCIDENT_ID,
            event_type=IncidentEventType.DETECTED,
            description="Incident detected",
        )
        db.add.assert_called_once()
        db.flush.assert_awaited_once()

    async def test_log_returns_incident_event(self):
        db = AsyncMock()
        logger = EventLogger()
        event = await logger.log(
            db=db,
            incident_id=INCIDENT_ID,
            event_type=IncidentEventType.DETECTED,
            description="Incident detected",
        )
        from app.incidents.models.incident_event import IncidentEvent
        assert isinstance(event, IncidentEvent)

    async def test_log_actor_defaults_to_system(self):
        db = AsyncMock()
        logger = EventLogger()
        event = await logger.log(
            db=db,
            incident_id=INCIDENT_ID,
            event_type=IncidentEventType.DETECTED,
            description="Detected",
            actor=None,
        )
        assert event.actor == "system"

    async def test_log_custom_actor(self):
        db = AsyncMock()
        logger = EventLogger()
        event = await logger.log(
            db=db,
            incident_id=INCIDENT_ID,
            event_type=IncidentEventType.DETECTED,
            description="Detected",
            actor="alice@company.com",
        )
        assert event.actor == "alice@company.com"

    async def test_log_metadata_defaults_to_empty_dict(self):
        db = AsyncMock()
        logger = EventLogger()
        event = await logger.log(
            db=db,
            incident_id=INCIDENT_ID,
            event_type=IncidentEventType.DETECTED,
            description="Detected",
            metadata=None,
        )
        assert event.event_metadata == {}

    async def test_log_with_metadata(self):
        db = AsyncMock()
        logger = EventLogger()
        event = await logger.log(
            db=db,
            incident_id=INCIDENT_ID,
            event_type=IncidentEventType.HYPOTHESES_GENERATED,
            description="Hypotheses generated",
            metadata={"count": 3},
        )
        assert event.event_metadata == {"count": 3}

    async def test_log_event_type_set_correctly(self):
        db = AsyncMock()
        logger = EventLogger()
        event = await logger.log(
            db=db,
            incident_id=INCIDENT_ID,
            event_type=IncidentEventType.INCIDENT_RESOLVED,
            description="Resolved",
        )
        assert event.event_type == IncidentEventType.INCIDENT_RESOLVED

    async def test_log_incident_id_set(self):
        db = AsyncMock()
        logger = EventLogger()
        event = await logger.log(
            db=db,
            incident_id=INCIDENT_ID,
            event_type=IncidentEventType.DETECTED,
            description="Detected",
        )
        assert event.incident_id == INCIDENT_ID

    async def test_log_description_set(self):
        db = AsyncMock()
        logger = EventLogger()
        event = await logger.log(
            db=db,
            incident_id=INCIDENT_ID,
            event_type=IncidentEventType.DETECTED,
            description="Custom description here",
        )
        assert event.description == "Custom description here"


class TestEventLoggerConvenienceMethods:
    async def test_log_comment_short(self):
        db = AsyncMock()
        logger = EventLogger()
        event = await logger.log_comment(
            db=db,
            incident_id=INCIDENT_ID,
            comment="Short comment.",
            author_email="bob@co.com",
        )
        assert event.event_type == IncidentEventType.COMMENT_ADDED
        assert "Short comment." in event.description
        assert event.actor == "bob@co.com"
        assert event.event_metadata["full_comment"] == "Short comment."

    async def test_log_comment_long_truncated(self):
        db = AsyncMock()
        logger = EventLogger()
        long_comment = "x" * 200
        event = await logger.log_comment(
            db=db,
            incident_id=INCIDENT_ID,
            comment=long_comment,
            author_email="bob@co.com",
        )
        assert "..." in event.description
        assert event.event_metadata["full_comment"] == long_comment


class TestEventLoggerGlobalInstance:
    def test_global_instance_exists(self):
        assert event_logger is not None
        assert isinstance(event_logger, EventLogger)
