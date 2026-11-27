"""AutoSRE backend: a modular monolith.

Layout (see plan/REARCHITECTURE_PLAN.md, section 3):
- app/common/   shared infrastructure; must not import any domain module
- app/<domain>/ incidents, ingestion, detection, diagnosis, decision, execution,
                verification, learning, people, reporting, simulation, scheduler
- app/main.py   API composition root; app/model_registry.py loads every model
"""
from app import model_registry  # noqa: F401  (complete the SQLAlchemy registry)
