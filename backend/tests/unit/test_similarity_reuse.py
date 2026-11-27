"""When the LLM is skipped, the incident must still get an approvable action."""
from datetime import UTC, datetime

from app.diagnosis.tasks.analysis import _reuse_past_action
from app.execution.models.action import ActionStatus, ActionType
from app.incidents.models.incident import IncidentStatus


async def _resolved_with_action(incident_factory, action_factory, **action_kwargs):
    past = await incident_factory(
        title="Past incident",
        status=IncidentStatus.RESOLVED,
        resolved_at=datetime.now(UTC),
    )
    action = await action_factory(
        incident_id=past.id,
        status=ActionStatus.SUCCEEDED,
        **action_kwargs,
    )
    return past, action


async def test_reuses_succeeded_action_as_pending_and_requiring_approval(
    test_db, incident_factory, action_factory
):
    past, _ = await _resolved_with_action(
        incident_factory, action_factory, action_type="scale_up",
        parameters={"target_replicas": 99},
    )
    current = await incident_factory(
        status=IncidentStatus.ANALYZING, affected_service="checkout-service"
    )

    reused = await _reuse_past_action(test_db, current, past.id)

    assert reused is not None
    assert reused.status == ActionStatus.PENDING_APPROVAL
    assert reused.requires_approval is True
    assert reused.action_type == ActionType.SCALE_UP
    assert reused.target_service == "checkout-service"
    assert reused.incident_id == current.id
    # Old replica count belongs to the old service. It must be rebuilt.
    assert reused.parameters["service_name"] == "checkout-service"
    assert reused.parameters.get("target_replicas") != 99


async def test_returns_none_when_past_incident_has_no_succeeded_action(
    test_db, incident_factory, action_factory
):
    past = await incident_factory(status=IncidentStatus.RESOLVED)
    await action_factory(incident_id=past.id, status=ActionStatus.FAILED)
    current = await incident_factory(status=IncidentStatus.ANALYZING)

    assert await _reuse_past_action(test_db, current, past.id) is None


async def test_policy_veto_blocks_reuse_on_protected_service(
    test_db, incident_factory, action_factory
):
    past, _ = await _resolved_with_action(
        incident_factory, action_factory, action_type="restart_pod"
    )
    current = await incident_factory(
        status=IncidentStatus.ANALYZING, affected_service="postgres-primary"
    )

    assert await _reuse_past_action(test_db, current, past.id) is None
