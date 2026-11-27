"""Import every SQLAlchemy model so the declarative registry is complete.

Models live in their domain modules (app/<module>/models/). Relationships refer
to each other by class name ("Incident", "EngineerReview", ...). SQLAlchemy
resolves those names when the mappers are configured, so every model module must
be imported by then. Without this, an entry point that imports only a subset (for
example the Celery anomaly-monitor task, which imports just Incident) fails with
"mapper failed to locate a name 'EngineerReview'".

app/__init__.py imports this module, so importing anything under `app` loads the
full registry. That keeps the old behaviour of `app.models`, without making
app.common import domain modules.
"""
from app.common.audit import models as audit_models  # noqa: F401
from app.common.auth import models as auth_models  # noqa: F401
from app.diagnosis.models import hypothesis  # noqa: F401
from app.execution.models import action  # noqa: F401
from app.incidents.models import incident, incident_event  # noqa: F401
from app.learning.models import engineer_review, incident_pattern  # noqa: F401
from app.people.models import engineer, notification, on_call_schedule  # noqa: F401
from app.reporting.models import postmortem  # noqa: F401
