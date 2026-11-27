"""Baseline schema: every table, the pgvector extension, and the HNSW index.

Revision ID: 0001_baseline
Revises:
Create Date: 2026-11-19

This repository's original migration files (001-010) were never committed, so
this single baseline replaces them. It builds the schema from the current
SQLAlchemy models. A database made by the old migrations is already at this
schema; stamp it instead of running this file:

    alembic stamp 0001_baseline

Future schema changes: add a normal migration after this one
(`alembic revision --autogenerate -m "..."`).
"""
from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0001_baseline"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _load_all_models():
    """Import every model so that Base.metadata knows all tables."""
    from app.common.audit.models import AgentAuditLog  # noqa: F401
    from app.common.auth.models import User  # noqa: F401
    from app.common.db_base import Base
    from app.diagnosis.models.hypothesis import Hypothesis  # noqa: F401
    from app.execution.models.action import Action  # noqa: F401
    from app.incidents.models.incident import Incident  # noqa: F401
    from app.incidents.models.incident_event import IncidentEvent  # noqa: F401
    from app.learning.models.engineer_review import EngineerReview  # noqa: F401
    from app.learning.models.incident_pattern import IncidentPattern  # noqa: F401
    from app.people.models.engineer import Engineer  # noqa: F401
    from app.people.models.notification import Notification  # noqa: F401
    from app.people.models.on_call_schedule import OnCallSchedule  # noqa: F401
    from app.reporting.models.postmortem import Postmortem  # noqa: F401

    return Base


def upgrade() -> None:
    """Create the schema."""
    # The incidents table has a vector(384) column, so the extension comes first.
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    base = _load_all_models()
    # checkfirst=True: safe to run on a database that init_db() already filled.
    base.metadata.create_all(bind=op.get_bind(), checkfirst=True)

    # Approximate nearest-neighbour index for the semantic incident search
    # (cosine distance, matching the `<=>` operator used by the analysis task).
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_incident_embedding_hnsw "
        "ON incidents USING hnsw (embedding vector_cosine_ops)"
    )


def downgrade() -> None:
    """Drop the schema. Leaves the vector extension in place (others may use it)."""
    op.execute("DROP INDEX IF EXISTS idx_incident_embedding_hnsw")
    base = _load_all_models()
    base.metadata.drop_all(bind=op.get_bind(), checkfirst=True)
